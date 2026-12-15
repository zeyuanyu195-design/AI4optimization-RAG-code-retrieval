"""Comprehensive unit tests for V4.2."""
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from v4_2.consistency import Conflict, validate_edits
from v4_2.data import RUNS, load_query, problems, read
from v4_2.matrix_runner import ARMS, PHASES, snake_shard
from v4_2.pipeline import SANDBOX_RULES, Settings, generate_and_score, prepare
from v4_2.planner import _name, complete_plan, make_plan, needs_completion
from v4_2.report import build_report, exact_sign_p
from v4_2.retrieval import Index, text_key
from v4_2.solve_review import public_trigger


class TestPlannerFixes(unittest.TestCase):
    def test_ex9_no_prose_symbol_extraction(self):
        # Ensure plain English nouns like 'a', 'ports', 'modules', 'exposure', 'positions' are NOT extracted as symbols.
        self.assertEqual(_name("Port sides/directions of a square module: Top, Right, Bottom, Left."), "")
        self.assertEqual(_name("Allowed orientation rotations for a module in a slot, without flipping/reflection."), "")
        self.assertEqual(_name("Slot positions in the n by n wafer-scale array grid."), "")
        self.assertEqual(_name("Slot categories by boundary exposure: corner slots, interior slots."), "")
        self.assertEqual(_name("Number of corner modules with two exhaust ports: 4."), "")
        self.assertEqual(_name("Localized voltage requirement reduction for 7nm modules: 0.05V."), "")
        self.assertEqual(_name("Positive integer protocol/bus channel IDs appearing on module ports."), "")
        # Real math symbols MUST still be extracted.
        self.assertEqual(_name("Sites N: regional network locations."), "N")
        self.assertEqual(_name("Array dimension n=9 slots per side."), "n")
        self.assertEqual(_name("Protocol ID e_{p,d} on port direction d of module p."), "e_{p,d}")
        self.assertEqual(_name("Binary decision x_{o,c}=1 if order o is paired with chassis c."), "x_{o,c}")
        self.assertEqual(_name("C: congestion indicator equal to max lane volume."), "C")
        self.assertEqual(_name("M, number of available chassis."), "M")

    def test_index_alias_and_revise_completion(self):
        query = {
            "sets": ["Orders O.", "Chassis C.", "Group G.", "Rules S."],
            "parameters": ["q_s: weight for rule s.", "L_t: lower bound."],
            "variables": [
                "Binary x_{o,c}: 1 if order o paired with chassis c.",
                "Continuous tau_t >= 0: event timestamp.",
            ],
            "objective": ["Minimize sum_{o in O} sum_{c in C} x_{o,c}."],
            "constraints": [
                "Each order assigned once: sum_{c in C} x_{o,c} = 1.",
                "Ambiguous rule for s=(k,t,q) in S relating q_s sum_{o in G} x_{o,k} and tau_t.",
            ],
        }
        question = (
            "Each order is paired with one chassis. "
            "For every rule s=(k,t,q) in S, impose tau_t <= q_s * sum_{o in G} x_{o,k}. "
            "Timestamp tau_1 starts at 0."
        )
        plan = make_plan(query, question, split=True)
        triggered, alarms = needs_completion(plan)
        self.assertTrue(triggered)
        self.assertIn("assumptions", alarms)

        def fake_ask(_sys, _usr):
            return {
                "edits": [
                    {
                        "op": "revise",
                        "target_id": "C2",
                        "text": "For all s=(k,t,q) in S: tau_t <= q_s * sum_{o in G} x_{o,k}.",
                        "evidence": "For every rule s=(k,t,q) in S, impose tau_t <= q_s * sum_{o in G} x_{o,k}.",
                        "reason": "Clarify exact inequality direction from target text.",
                    },
                    {
                        "op": "add",
                        "field": "constraints",
                        "text": "tau_1 = 0",
                        "evidence": "Timestamp tau_1 starts at 0.",
                        "reason": "Explicit initial timestamp condition from target.",
                    },
                ]
            }

        out = complete_plan(plan, question, fake_ask, max_rounds=1, gated=True)
        self.assertEqual(out["history"][-1]["stage"], "edited")
        self.assertIn("C2", out["history"][-1]["revised"])
        self.assertIn("C3", out["history"][-1]["added"])
        c2 = [t for t in out["tasks"] if t["id"] == "C2"][0]
        self.assertEqual(c2["source"], "revised")
        self.assertIn("original_text", c2)
        self.assertIn("V1", c2["dependencies"])

    def test_gate_skips_clean_plan(self):
        query = {
            "sets": ["Items I."],
            "parameters": ["c_i: cost.", "a_i: weight.", "B: budget."],
            "variables": ["Binary x_i: choose item i."],
            "objective": ["Minimize sum_{i in I} c_i x_i."],
            "constraints": ["sum_{i in I} a_i x_i <= B."],
        }
        plan = make_plan(query, "Minimize sum of costs subject to budget.", split=True)
        called = {"n": 0}

        def should_not_run(_s, _u):
            called["n"] += 1
            return {"edits": []}

        out = complete_plan(plan, "Minimize sum of costs subject to budget.", should_not_run, max_rounds=1, gated=True)
        self.assertEqual(called["n"], 0)
        self.assertFalse(out["gate"]["triggered"])

    def test_generic_consistency_rejects_contradiction_without_csv_hardcoding(self):
        patch = {
            "symbols": [{"id": "V1", "field": "variables", "text": "x in [0, 1]", "source": "extracted", "name": "x"}],
            "tasks": [{"id": "C1", "field": "constraints", "text": "x >= 2", "source": "proposed", "evidence": "unrelated"}],
        }
        with self.assertRaises(Conflict):
            validate_edits(patch, ["C1"])
        # Confirm no benchmark-specific CSV strings exist in consistency.py
        src = Path(__file__).resolve().parents[1].joinpath("consistency.py").read_text(encoding="utf8")
        self.assertNotIn("chassis_time_rules.csv", src)
        self.assertNotIn("order_groups.csv", src)


class TestRetrievalAndPipeline(unittest.TestCase):
    def test_additive_semantic_fallback_and_hybrid_dedup(self):
        items = [
            {
                "case_id": "anchor_case",
                "group_id": "g1",
                "source_dataset": "MIPLIB-NL",
                "five_elements": {
                    "variables": "x_i >= 0",
                    "parameters": "c_i",
                    "objective": "Minimize sum c_i x_i",
                    "constraints": "sum x_i <= 10",
                },
            },
            {
                "case_id": "other_case",
                "group_id": "g2",
                "source_dataset": "GAMSLIB",
                "five_elements": {
                    "variables": "y_j >= 0",
                    "parameters": "d_j",
                    "objective": "Minimize sum d_j y_j",
                    "constraints": "Unique unlabeled proportional constraint y_j <= 5",
                },
            },
        ]

        class FakeDense:
            def vectors(self, texts):
                out = []
                for t in texts:
                    if "Unlabeled" in t or "unlabeled" in t or "proportional" in t:
                        out.append(np.array([0.0, 1.0], dtype=np.float32))
                    else:
                        out.append(np.array([1.0, 0.0], dtype=np.float32))
                return np.stack(out)

        idx = Index(items=items, dense=FakeDense())
        tasks = [{"id": "C1", "field": "constraints", "text": "Target unlabeled proportional bound z_j <= 8", "source": "extracted"}]
        choice = {
            "accepted_ids": ["anchor_case"],
            "candidate_ids": ["anchor_case", "other_case"],
            "context": json.dumps([{"case_id": "anchor_case", "problem": "p", "mathematical_model": "m", "code": "def build_model(): pass"}]),
        }
        matches = idx.search(tasks, choice, per_task=1, semantic_threshold=0.68)
        self.assertEqual(len(matches[0]["hits"]), 1)
        self.assertEqual(matches[0]["hits"][0]["match"], "semantic_fallback")
        self.assertEqual(matches[0]["hits"][0]["case_id"], "other_case")

        packed = idx.pack(matches, choice, style="hybrid", budget=12288, max_local=6)
        self.assertEqual(packed["anchor_cases"], ["anchor_case"])
        self.assertEqual(packed["anchor_sources"], ["MIPLIB-NL"])
        self.assertEqual(packed["local_packed"], 1)

    def test_symmetric_sandbox_rules_across_all_arms(self):
        work = RUNS["miplib"]
        qid = "bienst2"
        idx = Index()
        for arm in ("A", "B", "S0", "S1", "S2", "S3"):
            _, refs, req = prepare(work, qid, ARMS[arm], idx, client=None)
            self.assertIn(SANDBOX_RULES, req["messages"][0]["content"])
            if arm == "A":
                self.assertEqual(refs["context"], "")
            elif arm == "B":
                self.assertTrue(len(refs["anchor_cases"]) >= 1)
            elif arm in ("S0", "S1"):
                self.assertEqual(len(refs["anchor_cases"]), 1)
                self.assertEqual(refs["local_packed"], 0)
            elif arm in ("S2", "S3"):
                self.assertEqual(len(refs["anchor_cases"]), 1)


class TestSolveReviewAndRunner(unittest.TestCase):
    def test_no_objective_mismatch_trigger(self):
        # Grader-feedback objective_mismatch MUST NEVER trigger online review.
        self.assertIsNone(public_trigger({"status": "objective_mismatch", "correct": False, "solver": {"solver_status": 0}}))
        self.assertEqual(public_trigger({"status": "solver_not_optimal", "correct": False, "solver": {"solver_status": 1, "solver_message": "Time limit reached"}}), "time_limit")
        self.assertEqual(public_trigger({"status": "correct_infeasible", "correct": True, "solver": {"solver_status": 2}}), "infeasible_or_unbounded")

    def test_snake_sharding_complete_and_disjoint(self):
        ids = [f"q{i:03d}" for i in range(194)]
        durs = {q: float(i * 10) for i, q in enumerate(ids)}
        s0 = snake_shard(ids, durs, 0, 2)
        s1 = snake_shard(ids, durs, 1, 2)
        self.assertEqual(len(s0), 97)
        self.assertEqual(len(s1), 97)
        self.assertEqual(set(s0) & set(s1), set())
        self.assertEqual(set(s0) | set(s1), set(ids))
        # Balanced total solver duration across both 40-core servers
        self.assertLess(abs(sum(durs[q] for q in s0) - sum(durs[q] for q in s1)), 100.0)

    def test_report_tables_and_cross_family(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ids = ["q1", "q2", "q3"]
            for arm, res_map in {
                "A": {"q1": ("invalid_code", "correct", True), "q2": ("objective_mismatch", "objective_mismatch", False), "q3": ("correct", "correct", False)},
                "B": {"q1": ("correct", "correct", False), "q2": ("correct", "correct", False), "q3": ("objective_mismatch", "objective_mismatch", False)},
                "S3": {"q1": ("correct", "correct", False), "q2": ("correct", "correct", False), "q3": ("correct", "correct", False)},
                "D": {"q1": ("correct", "correct", False), "q2": ("correct", "correct", False), "q3": ("correct", "correct", False)},
            }.items():
                for q, (fs, bs, rep) in res_map.items():
                    cdir = root / "low" / arm / "cases" / q
                    cdir.mkdir(parents=True, exist_ok=True)
                    (cdir / "result.json").write_text(json.dumps({
                        "case_id": q, "first_status": fs, "status": bs,
                        "correct": bs == "correct", "repaired": rep,
                    }), encoding="utf8")
                    (cdir / "references.json").write_text(json.dumps({
                        "anchor_sources": ["MIPLIB-NL"] if q == "q1" else ["GAMSLIB"],
                    }), encoding="utf8")
            s = build_report(root, "low", ids, ("A", "B", "S3", "D"))
            self.assertEqual(s["core4"]["arms"]["A"]["first_correct"], 1)
            self.assertEqual(s["core4"]["arms"]["A"]["blind_correct"], 2)
            self.assertEqual(s["core4"]["arms"]["S3"]["blind_correct"], 3)
            self.assertEqual(s["core4_cross_family"]["n"], 2)  # q1 excluded as MIPLIB-NL anchor
            self.assertAlmostEqual(exact_sign_p(3, 0), 0.25)


if __name__ == "__main__":
    unittest.main()
