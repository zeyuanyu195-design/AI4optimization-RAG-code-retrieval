"""Unit tests for the four targeted R3-Fusion v3 upgrades:
1. Anchor-grounded 3+k task decomposition (r3_split.sanitize_anchor_hint + anchor_split)
2. Mechanism-level whole-case coverage gate (r3_coverage.mechanism_coverage + local_rag='targeted')
3. Post-solve infeasibility-feedback 5-element completion & verified branch recovery
4. Pitfall-aware & mixed-status (optimal vs infeasible) blind neuro-symbolic arbitration (policy='fusion')
"""
from __future__ import annotations

import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest

from v4_2 import no_rag, r3_fusion
from v4_2.data import RUNS, dump, read
from v4_2.planner import complete_plan_from_solver_feedback, make_plan
from v4_2.r3_anchors import load as load_anchors
from v4_2.r3_branches import run_branch
from v4_2.r3_coverage import coverage, mechanism_coverage
from v4_2.r3_front import SEARCH_FIELDS
from v4_2.r3_fusion import FusionReferences, FusionSettings, prepare_fusion_front, run
from v4_2.r3_pair import FUSION_PAIR_AUDIT_SYSTEM, PAIR_AUDIT_SYSTEM, STRICT_SYSTEM, choose
from v4_2.r3_split import sanitize_anchor_hint, split_question
from v4_2.retrieval import Index


MODEL_INFEASIBLE = """def build_model():
    return {
        "variables": [{"name": "x", "type": "continuous", "lb": 0, "ub": 2}],
        "objective": {"sense": "min", "coefficients": {"x": 2}, "constant": 0},
        "constraints": [{"name": "demand", "coefficients": {"x": 1}, "sense": ">=", "rhs": 4}],
    }
"""

MODEL_FIXED_VALID = """def build_model():
    return {
        "variables": [{"name": "x", "type": "continuous", "lb": 0, "ub": 10}],
        "objective": {"sense": "min", "coefficients": {"x": 2}, "constant": 0},
        "constraints": [{"name": "demand", "coefficients": {"x": 1}, "sense": ">=", "rhs": 4}],
    }
"""

MODEL_FAKE_RELAXED = """def build_model():
    return {
        "variables": [{"name": "x", "type": "continuous", "lb": 0, "ub": 2}],
        "objective": {"sense": "min", "coefficients": {"x": 2}, "constant": 0},
        "constraints": [{"name": "demand", "coefficients": {"x": 1}, "sense": ">=", "rhs": 1}],
    }
"""


class R3V3UpgradeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = Index(fields=SEARCH_FIELDS)
        _ = cls.index.tokenizer

    def test_1_sanitize_anchor_hint_and_anchor_grounded_split(self):
        long_constraint = "sum_{i in I} flow_{i,j} <= 4500.5 * open_j from routes.csv " + ("+ x_i " * 220)
        self.assertGreater(len(long_constraint), 1250)
        record = {
            "case_id": "synthetic_case",
            "five_elements": {
                "variables": ["flow_{i,j} >= 0: continuous flow on pipes.csv", "open_j in {0, 1}: binary valve"],
                "objective": ["Minimize sum_j 125.0 * open_j + sum_{i,j} 3.5 * flow_{i,j}"],
                "constraints": [long_constraint],
            },
        }
        pits = ["Discrete vehicle/valve deployment counts in pipes.csv must be integer/binary, never continuous."]
        hint = sanitize_anchor_hint(record, pitfalls=pits)
        self.assertIsNotNone(hint)
        # >1200-char constraint and .csv reference are preserved in sanitized form instead of dropped
        self.assertEqual(len(hint["constraints"]), 1)
        self.assertIn("<source-file>", hint["constraints"][0])
        self.assertIn("<source-number>", hint["constraints"][0])
        self.assertNotIn("4500.5", hint["constraints"][0])
        self.assertNotIn("routes.csv", hint["constraints"][0])
        # Binary {0, 1} tokens remain readable
        self.assertIn("{0, 1}", hint["variables"][1])
        self.assertIn("<source-file>", hint["modeling_pitfalls"][0])

        seen_payloads = {}

        def fake_ask(stage, system, user):
            seen_payloads[stage] = json.loads(user)
            if stage == "split_outline":
                return {
                    "variables": "nonnegative pipe flow and binary valve indicator",
                    "objective": "minimize valve opening plus flow cost",
                    "constraints": ["valve capacity envelope"],
                }
            if stage == "split_variables":
                return {"sets": ["I: nodes"], "parameters": ["cap_j: capacity"], "variables": ["flow_i >= 0", "open_j in {0,1}"]}
            if stage == "split_objective":
                return {"objective": ["Minimize sum_j open_j"]}
            if stage == "split_constraint_1":
                return {"constraints": ["flow_i <= cap_i * open_i"]}
            raise AssertionError(stage)

        out = split_question("Minimize valve opening cost subject to pipe capacity.", fake_ask, lambda *_: [], anchor_hint=hint)
        self.assertEqual(out["objective"], ["Minimize sum_j open_j"])
        for st in ("split_outline", "split_variables", "split_objective", "split_constraint_1"):
            self.assertIn("closest_whole_case_structure", seen_payloads[st])
            self.assertIn("modeling_pitfalls", seen_payloads[st]["closest_whole_case_structure"])

    def test_2_mechanism_coverage_skips_redundant_and_supplements_missing_mechanism(self):
        anchors = load_anchors(RUNS["miplib"], "bppc8-02", None, self.index, "frozen")
        # Paraphrased assignment/capacity task fails strict regex coverage() but is covered at mechanism level
        paraphrased = "Ensure total assigned item weight on every bin stays within bin capacity."
        self.assertFalse(coverage("constraints", paraphrased, anchors.examples, self.index.parents)["covered"])
        mc = mechanism_coverage("constraints", paraphrased, anchors.examples, self.index.parents)
        self.assertTrue(mc["covered"])

        refs = FusionReferences(self.index, "bppc8-02", anchors.manifest["accepted_ids"], anchors.examples, "targeted")
        refs.fetch("V1", "variables", "binary assignment variables x_{i,j} for items and bins")
        self.assertEqual(refs.rows[-1]["reason"], "covered_by_whole")
        refs.fetch("C1", "constraints", paraphrased)
        self.assertEqual(refs.rows[-1]["reason"], "covered_by_whole")
        self.assertEqual(len(refs.local_used), 0)

        # Genuinely absent specialized mechanism (piecewise breakpoint interpolation) triggers targeted local search
        uncovered_task = "Piecewise linear convex cost approximation across breakpoints with SOS2 lambda weights"
        mc_miss = mechanism_coverage("constraints", uncovered_task, anchors.examples, self.index.parents)
        self.assertFalse(mc_miss["covered"])
        self.assertIn("uncovered_mechanism_", mc_miss["reason"])
        refs.fetch("C2", "constraints", uncovered_task)
        self.assertNotEqual(refs.rows[-1].get("reason"), "covered_by_whole")
        self.assertEqual(len(refs.local_used), 1)

    def test_3_post_solve_infeasible_feedback_accepts_verified_and_rejects_false_relaxation(self):
        query = {
            "sets": [],
            "parameters": [],
            "variables": ["x in [0, 2]: continuous production"],
            "objective": ["Minimize 2 * x"],
            "constraints": ["x >= 4"],
        }
        plan = make_plan(query, "Minimize 2 x subject to x >= 4 and 0 <= x <= 10.", split=True)

        def fake_fb_ask(system, user):
            self.assertNotIn("gold", user)
            return {
                "diagnosis": "x upper bound was mistakenly written as 2 instead of 10",
                "edits": [{
                    "op": "revise",
                    "target_id": "V1",
                    "text": "x in [0, 10]: continuous production",
                    "evidence": "0 <= x <= 10",
                    "reason": "target specifies 0 <= x <= 10 rather than ub=2",
                }],
            }

        updated, edited = complete_plan_from_solver_feedback(
            plan,
            "Minimize 2 x subject to x >= 4 and 0 <= x <= 10.",
            MODEL_INFEASIBLE,
            {"status": "infeasible", "gold": 999.0, "model": {"num_variables": 1, "num_constraints": 1}},
            fake_fb_ask,
        )
        self.assertTrue(edited)
        self.assertIn("10", updated["symbols"][0]["text"])

        # Branch execution test A: verified repair is accepted
        class BranchStub:
            def __init__(self, repair_code, verified):
                self.repair_code = repair_code
                self.verified = verified
                self.stage = None

            def copy(self):
                return self

            def request(self, req):
                if self.stage == "generation":
                    return {"code": MODEL_INFEASIBLE}
                if self.stage == "infeasible_repair":
                    return {"code": self.repair_code}
                if self.stage == "audit":
                    issues = [] if self.verified else [{"category": "constraint", "rule": "x >= 4", "counterexample": "x=1 < 4"}]
                    return {"code": f"def audit_model():\n    return {{'verified': {self.verified}, 'issues': {issues!r}}}"}
                raise AssertionError(f"Unexpected stage {self.stage}")

        req = {
            "messages": [
                {"role": "system", "content": "Return JSON code."},
                {"role": "user", "content": "TARGET QUESTION:\nMinimize 2 x subject to x >= 4, 0 <= x <= 10."},
            ]
        }
        with TemporaryDirectory() as tmp:
            out_ok = Path(tmp) / "ns_ok"
            res_ok = run_branch(
                RUNS["miplib"], "bppc8-02", branch="NS", request=req,
                client=BranchStub(MODEL_FIXED_VALID, verified=True),
                out=out_ok, solver_limit=30, build_limit=20,
                infeasible_repair_fn=lambda code, diag: req,
            )
            self.assertEqual(res_ok["branch_state"], "infeasible_repaired_verified")
            self.assertEqual(res_ok["status"], "optimal")
            self.assertAlmostEqual(res_ok["solver"]["objective"], 8.0)

            # Branch execution test B: unverified relaxation (x >= 1) is REJECTED, preserving original infeasible
            out_bad = Path(tmp) / "ns_bad"
            res_bad = run_branch(
                RUNS["miplib"], "bppc8-02", branch="NS", request=req,
                client=BranchStub(MODEL_FAKE_RELAXED, verified=False),
                out=out_bad, solver_limit=30, build_limit=20,
                infeasible_repair_fn=lambda code, diag: req,
            )
            self.assertEqual(res_bad["branch_state"], "no_valid_optimum")
            self.assertEqual(res_bad["status"], "infeasible")

    def test_4_fusion_pair_arbiter_injects_pitfalls_handles_exceptions_and_audits_mixed_status(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "case"
            (folder / "NS").mkdir(parents=True)
            (folder / "R2").mkdir(parents=True)
            (folder / "NS/generation.py").write_text(MODEL_INFEASIBLE, encoding="utf-8")
            (folder / "R2/generation.py").write_text(MODEL_FAKE_RELAXED, encoding="utf-8")
            dump(folder / "anchors.json", {"accepted_ids": ["mip_agg2"]})

            # Mixed status: NS is infeasible (solver_status=2), R2 is optimal (via fake relaxation x=1 < 4)
            records = {
                "NS": {"status": "infeasible", "solver": {"optimal": False, "solver_status": 2, "elapsed_seconds": 0.1}},
                "R2": {
                    "status": "optimal",
                    "solver": {
                        "optimal": True,
                        "solver_status": 0,
                        "vector_valid": True,
                        "elapsed_seconds": 0.1,
                        "objective": 2.0,
                        "solution": {"x": 1.0},
                    },
                },
            }

            # Legacy policy="original" blindly picks R2 via mixed_status_keep_original
            class FailIfCalled:
                def __call__(self, *a, **kw):
                    raise AssertionError("original policy must not call LLM on mixed status")

            sel_orig, reason_orig = choose(
                RUNS["miplib"], "bppc8-02", records, folder, None, FailIfCalled(), policy="original"
            )
            self.assertEqual((sel_orig, reason_orig), ("R2", "mixed_status_keep_original"))

            # Upgraded policy="fusion" audits mixed status, injects pitfalls, allows try/except ValueError,
            # and rejects R2's violated optimal solution in favor of NS's infeasible verdict!
            calls = []

            class FusionPairStub:
                def __call__(self, system, user):
                    calls.append(user)
                    if len(calls) == 1:
                        # First attempt purposefully triggers a runtime error to test 3-attempt recovery
                        return {"code": "def audit_pair():\n    return 1 / 0"}
                    return {
                        "code": (
                            "def helper_parse(v):\n"
                            "    try:\n"
                            "        return float(v)\n"
                            "    except (ValueError, TypeError):\n"
                            "        return 0.0\n\n"
                            "def audit_pair():\n"
                            "    if STATUS_A == 'infeasible' and STATUS_B == 'optimal':\n"
                            "        if helper_parse(SOL_B.get('x', 0)) < 4.0 - 1e-6:\n"
                            "            return {'verdict': 'A', 'reason': 'Model B relaxed x>=4 to x=1', "
                            "'issues': [{'target': 'B', 'counterexample': 'SOL_B[x]=1 < 4'}]}\n"
                            "    return {'verdict': 'B', 'reason': 'B ok', 'issues': []}\n"
                        )
                    }

            sel_fus, reason_fus = choose(
                RUNS["miplib"], "bppc8-02", records, folder, None, FusionPairStub(), policy="fusion"
            )
            self.assertEqual((sel_fus, reason_fus), ("NS", "accepted_fusion"))
            self.assertEqual(len(calls), 2)
            self.assertIn("STATUS_A = 'infeasible'", calls[0])
            self.assertIn("STATUS_B = 'optimal'", calls[0])
            self.assertIn("declared_var_types_in_code", calls[0])
            self.assertIn("Previous script:", calls[1])

    def test_5_fusion_settings_v3_preset_validation(self):
        cfg = FusionSettings(
            planning="anchor_split",
            local_rag="targeted",
            completion="feedback",
            branch_mode="complementary",
            selection="fusion",
        )
        cfg.validate()

    def test_6_no_rag_runner_and_preset_cli_equals_override(self):
        from contextlib import redirect_stdout
        import io
        from unittest.mock import patch

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            key = root / "k.txt"
            key.write_text("dummy", encoding="utf-8")

            # Verify --preset v3 defaults completion to 'gated' and honors --flag=value overrides
            with patch.object(r3_fusion, "run", return_value={"complete": True}) as fake, \
                    redirect_stdout(io.StringIO()):
                r3_fusion.main(["--out", str(root / "o1"), "--key-file", str(key), "--preset", "v3"])
                cfg_default = fake.call_args.args[3]
                self.assertEqual(cfg_default.planning, "anchor_split")
                self.assertEqual(cfg_default.completion, "gated")

                r3_fusion.main(["--out", str(root / "o2"), "--key-file", str(key), "--preset", "v3", "--completion=feedback"])
                cfg_override = fake.call_args.args[3]
                self.assertEqual(cfg_override.completion, "feedback")
                self.assertTrue(cfg_override.verify)

                # Verify CLI ablation flags (--no-verify for Full - M7, --selection no_arbitration for Full - M9, vLLM provider)
                r3_fusion.main([
                    "--out", str(root / "o3"),
                    "--provider", "vllm",
                    "--base-url", "http://127.0.0.1:8000/v1",
                    "--model", "Qwen/Qwen3-8B",
                    "--preset", "v3",
                    "--no-verify",
                    "--selection", "no_arbitration",
                ])
                cfg_abl = fake.call_args.args[3]
                self.assertFalse(cfg_abl.verify)
                self.assertEqual(cfg_abl.selection, "no_arbitration")
                meta_vllm = fake.call_args.kwargs["metadata"]
                self.assertEqual(meta_vllm["model"], "Qwen/Qwen3-8B")
                self.assertEqual(meta_vllm["provider"], "http://127.0.0.1:8000/v1/chat/completions")

            # Verify blind No-RAG runner freezes case and scores post-freeze on industryor_pure_81
            class NoRagStub:
                def __init__(self, folder):
                    self.work = folder
                    self.stage = None
                    self.case_id = None

                def request(self, req):
                    if self.stage == "generation":
                        return {"code": "def build_model():\n    return 'bad_schema'\n"}
                    return {
                        "code": (
                            "def build_model():\n"
                            "    return {\n"
                            "        'variables': [{'name': 'x', 'type': 'continuous', 'lb': 0, 'ub': 10}],\n"
                            "        'objective': {'sense': 'max', 'coefficients': {'x': 1}, 'constant': 0},\n"
                            "        'constraints': [],\n"
                            "    }\n"
                        )
                    }

            out_nr = root / "nr_run"
            rep = no_rag.run(
                RUNS["industryor_pure_81"],
                ["industryor_11"],
                out_nr,
                no_rag.NoRagSettings(solver_limit=20, build_limit=15),
                NoRagStub,
                metadata={"model": "stub"},
            )
            self.assertTrue(rep["complete"])
            self.assertEqual(rep["build_repaired_cases"], 1)
            self.assertTrue((out_nr / "cases/industryor_11/frozen.json").is_file())

    def test_7_split_error_falls_back_to_joint_without_aborting_case(self):
        from unittest.mock import patch
        from v4_2.r3_split import SplitError
        from v4_2.r3_front import SEARCH_FIELDS
        from v4_2.retrieval import Index

        idx = Index(fields=SEARCH_FIELDS)

        class JointFallbackStub:
            def __init__(self):
                self.case_id = None
                self.stage = None

            def __call__(self, system, user):
                if self.stage == "joint":
                    return {
                        "sets": ["I: items"],
                        "parameters": ["c_i: cost"],
                        "variables": ["x_i: continuous nonnegative quantity"],
                        "objective": ["minimize sum_i c_i * x_i"],
                        "constraints": ["sum_i x_i >= 1"],
                    }
                return {"edits": []}

        with TemporaryDirectory() as tmp, patch.object(
            r3_fusion, "split_question", side_effect=SplitError("split_constraint_2 duplicated")
        ):
            case = Path(tmp) / "case"
            case.mkdir()
            cfg = FusionSettings(
                whole_rag="off",
                planning="anchor_split",
                local_rag="only",
                completion="gated",
                branch_mode="symmetric",
                selection="fusion",
            )
            stub = JointFallbackStub()
            fused, _, _ = r3_fusion.prepare_fusion_front(
                RUNS["industryor_pure_81"], "industryor_11", case, cfg, idx, lambda _s: stub, None, {}
            )
            self.assertIn("TARGET PLAN", fused["NS"]["messages"][1]["content"])
            steps = read(case / "steps.json")
            self.assertEqual(steps[0]["stage"], "split_fallback_joint")
            self.assertEqual(steps[1]["stage"], "joint")


# A quoted example row such as `["id_7", "12.5"]`.
_EXAMPLE_ROW = re.compile(r'\[\s*"[^"\[\]]*"(?:\s*,\s*"[^"\[\]]*")+\s*\]')


class ArbiterPromptHygieneTests(unittest.TestCase):
    def test_arbiter_prompts_quote_no_benchmark_data_row(self):
        """Example rows in an arbiter prompt must be made up.

        Every question embeds the first rows of its CSV files, so a row copied from one of them
        tells the arbiter which benchmark instance it is judging.
        """
        prompts = (STRICT_SYSTEM, PAIR_AUDIT_SYSTEM, FUSION_PAIR_AUDIT_SYSTEM)
        rows = {"".join(row.split()) for text in prompts for row in _EXAMPLE_ROW.findall(text)}
        questions = 0
        for name, work in RUNS.items():
            for path in sorted((work / "inputs/prompts_no_rag").glob("*.json")):
                question = "".join(read(path)["messages"][-1]["content"].split())
                for row in rows:
                    self.assertNotIn(row, question, f"{row} is an input row of {name}/{path.stem}")
                questions += 1
        self.assertGreaterEqual(questions, 194)
