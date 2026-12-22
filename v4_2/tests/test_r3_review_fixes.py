"""Regression tests for the 4 code-review findings plus bidirectional arbitration evidence consistency."""
from __future__ import annotations

import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from v4_2 import r3_fusion
from v4_2.data import CORPUS, RUNS, dump
from v4_2.planner import audit_plan, make_plan, needs_completion
from v4_2.r3_front import SEARCH_FIELDS
from v4_2.r3_fusion import FusionSettings, run
from v4_2.r3_pair import choose
from v4_2.r3_plus import _sha
from v4_2.r3_split import SplitError, split_question
from v4_2.retrieval import Index
from v4_2.tests.test_r3_fusion import MODEL_BAD, MODEL_OK, QUESTION, ScriptedFusion, _stage_fixture


class ReviewFixesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = Index(fields=SEARCH_FIELDS)
        _ = cls.index.tokenizer

    def test_1_relaxed_split_never_drops_failed_constraint_family_and_preserves_m6_alarm(self):
        """Simulates second constraint family (y = 1 => x <= 5) failing under relaxed mode:
        must raise SplitError -> trigger JOINT fallback -> retain indicator_bounds alarm in M6."""
        with patch.dict(os.environ, {"AI4OPT_RELAXED_SANDBOX": "1"}):
            # Direct split_question check: failing C2 must raise SplitError, never drop C2
            def broken_ask(stage, _sys, _usr):
                if stage == "split_outline":
                    return {
                        "variables": "x and binary y",
                        "objective": "minimize 2x + 3y",
                        "constraints": ["minimum demand", "indicator cap if y=1 then x<=5"],
                    }
                if stage == "split_variables":
                    return {"sets": [], "parameters": [], "variables": ["x in [0, 10]", "y: binary"]}
                if stage == "split_objective":
                    return {"objective": ["Minimize 2 x + 3 y"]}
                if stage == "split_constraint_1":
                    return {"constraints": ["x >= 4"]}
                # C2 fails both initial attempt and retry (or duplicates C1)
                return {"constraints": ["x >= 4"]}

            with self.assertRaises(SplitError):
                split_question(QUESTION, broken_ask, lambda *_: [], retry_invalid=True)

            # End-to-end prepare_fusion_front check: falls back to JOINT, recovers y = 1 => x <= 5, and triggers M6
            with TemporaryDirectory() as tmp:
                root = Path(tmp)
                work = _stage_fixture(root, ids=("bppc8-02",))
                events = []

                class BrokenC2Fusion(ScriptedFusion):
                    def __call__(self, system, user):
                        if self.stage in ("split_constraint_2", "split_constraint_2_fix"):
                            self.log.append((self.case_id, self.stage))
                            return {"constraints": []}
                        return super().__call__(system, user)

                from v4_2.orig_r3 import _load_v3_rerank
                v3_rerank, docs = _load_v3_rerank(work)
                cfg = FusionSettings(
                    planning="anchor_split", local_rag="targeted", completion="gated",
                    branch_mode="complementary", selection="fusion",
                )
                case_dir = root / "case"
                fused, _, _ = r3_fusion.prepare_fusion_front(
                    work, "bppc8-02", case_dir, cfg, self.index,
                    lambda stage: BrokenC2Fusion(root / stage, events), v3_rerank, docs,
                )
                stages = [st for _, st in events]
                self.assertIn("joint", stages)
                self.assertIn("completion", stages)
                self.assertIn("M_C2", fused["NS"]["messages"][1]["content"])

    def test_2_sandbox_env_recorded_in_configuration_blocks_mixed_resume(self):
        """Switching AI4OPT_RELAXED_SANDBOX on the same output directory must raise ValueError."""
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = _stage_fixture(root, ids=("bppc8-02",))
            out = root / "shared_out"
            meta = dict(
                model="stub", provider="https://example.invalid", effort="low",
                corpus_sha256=_sha(CORPUS), pitfalls_sha256=_sha(CORPUS.with_name("pitfalls_v3.json")),
            )
            cfg = FusionSettings(
                planning="anchor_split", local_rag="targeted", completion="gated",
                branch_mode="complementary", selection="fusion",
            )
            events1 = []
            with patch.dict(os.environ, {}, clear=False):
                os.environ.pop("AI4OPT_RELAXED_SANDBOX", None)
                run(work, ["bppc8-02"], out, cfg, self.index, lambda f: ScriptedFusion(f, events1), metadata=meta)

            events2 = []
            with patch.dict(os.environ, {"AI4OPT_RELAXED_SANDBOX": "1"}):
                with self.assertRaisesRegex(ValueError, "Configuration changed"):
                    run(work, ["bppc8-02"], out, cfg, self.index, lambda f: ScriptedFusion(f, events2), metadata=meta)

    def test_3_fixed_cost_question_alarm_triggers_needs_completion(self):
        """A target question mentioning fixed charge/cost omitted from parameters and objective must trigger M6."""
        q = "Open facilities to serve demand; opening a facility incurs a fixed setup cost of 500 plus 2 per unit."
        plan = make_plan(
            {
                "sets": ["I: facilities"],
                "parameters": ["c_i: unit shipping cost"],
                "variables": ["x_i >= 0: shipped units", "y_i: binary open decision"],
                "objective": ["Minimize sum_{i in I} c_i * x_i"],
                "constraints": ["x_i <= 100 * y_i for all i in I"],
            },
            q,
            split=True,
        )
        kinds = {c["kind"] for c in audit_plan(plan, q)}
        self.assertIn("fixed_cost_question", kinds)
        triggered, alarms = needs_completion(plan)
        self.assertTrue(triggered)
        self.assertIn("fixed_cost_question", alarms)

    def test_4_bidirectional_arbitration_evidence_consistency(self):
        """Under relaxed fusion arbitration, self-contradictory or unsubstantiated A/B verdicts are rejected."""
        with TemporaryDirectory() as tmp, patch.dict(os.environ, {"AI4OPT_RELAXED_SANDBOX": "1"}):
            folder = Path(tmp) / "case"
            (folder / "NS").mkdir(parents=True)
            (folder / "R2").mkdir(parents=True)
            (folder / "NS/generation.py").write_text(MODEL_BAD, encoding="utf-8")
            (folder / "R2/generation.py").write_text(MODEL_OK, encoding="utf-8")

            opt_records = {
                "NS": {"status": "optimal", "solver": {"optimal": True, "solver_status": 0, "vector_valid": True,
                                                       "elapsed_seconds": 0.1, "objective": 6.0, "solution": {"x": 3.0, "y": 0.0}}},
                "R2": {"status": "optimal", "solver": {"optimal": True, "solver_status": 0, "vector_valid": True,
                                                       "elapsed_seconds": 0.1, "objective": 8.0, "solution": {"x": 4.0, "y": 0.0}}},
            }

            # Contradictory verdict='A' whose only counterexample actually faults 'A' -> must keep optimal R2
            class ContradictoryAStub:
                stage = None
                case_id = None
                def __call__(self, _sys, _usr):
                    return {"code": (
                        "def audit_pair():\n"
                        "    return {'verdict': 'A', 'reason': 'A violated x>=4', "
                        "'issues': [{'target': 'A', 'counterexample': 'SOL_A[x]=3 < 4'}]}\n"
                    )}

            sel1, reason1 = choose(RUNS["miplib"], "bppc8-02", opt_records, folder, None, ContradictoryAStub(), policy="fusion")
            self.assertEqual((sel1, reason1), ("R2", "contradictory_a_verdict_keep_r2"))

            # Mixed status: infeasible NS ('A') vs optimal R2 ('B'), verdict='A' with empty issues -> must keep optimal R2
            mixed_records = {
                "NS": {"status": "infeasible", "solver": {"optimal": False, "solver_status": 2, "elapsed_seconds": 0.1}},
                "R2": opt_records["R2"],
            }

            class EmptyInfeasibleAStub:
                stage = None
                case_id = None
                def __call__(self, _sys, _usr):
                    return {"code": "def audit_pair():\n    return {'verdict': 'A', 'reason': 'guess', 'issues': []}\n"}

            sel2, reason2 = choose(RUNS["miplib"], "bppc8-02", mixed_records, folder, None, EmptyInfeasibleAStub(), policy="fusion")
            self.assertEqual((sel2, reason2), ("R2", "unsubstantiated_infeasible_a_keep_r2"))


if __name__ == "__main__":
    unittest.main()
