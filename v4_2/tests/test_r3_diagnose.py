"""No model calls, generated code execution or real solving."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from v4_2 import r3_diagnose as diag
from v4_2.data import dump, read


SOURCE = "def build_model():\n    n = 2\n    return {'variables': []}\n"


def proposal(after):
    return dict(action="patch", reason="Test a modelling requirement", stage="E5",
                location="variable domain", counterexample="count violates bound",
                evidence="stated bound", expected="feasible count", before="n = 2", after=after)


class DiagnosisTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.run_dir, self.work, self.out = root / "run", root / "dataset", root / "diag"
        dump(self.run_dir / "summary.json", {"complete": True, "n": 3})
        self.table = self.run_dir / "scores.csv"
        self.table.write_text("case_id,selected_correct\nx,0\ny,0\nz,1\n", encoding="utf-8")
        for q in "xyz":
            folder = self.run_dir / "cases" / q
            dump(folder / "selected/result.json", dict(case_id=q, correct=q == "z", gold=123,
                 selected_source="NS", status="correct" if q == "z" else "objective_mismatch",
                 solver=dict(optimal=True, objective=456.0, vector_valid=True)))
            (folder / "selected/generation.py").write_text(SOURCE, encoding="utf8")
            dump(folder / "plan.json", {"variables": ["n"]})
            dump(folder / "references.json", {"source": "sample"})
            dump(self.work / "inputs/prompts_no_rag" / f"{q}.json", {
                "messages": [{"role": "system", "content": "Build"}, {"role": "user", "content": "Question"}]})
        self.refs = self.work / "inputs/test_set.json"
        dump(self.refs, [{"id": q, "reference_kind": "finite_objective", "gold": 123} for q in "xyz"])
        self.mock_solve = patch.object(diag, "evaluate", side_effect=AssertionError("Unexpected solve"))
        self.solve = self.mock_solve.start()
        self.addCleanup(self.mock_solve.stop)

    def diagnose(self, **kwargs):
        return diag.diagnose(self.run_dir, self.out, work=self.work, **kwargs)

    def test_dry_mode_never_accesses_gold(self):
        self.refs.unlink()
        result = self.diagnose()
        self.assertEqual(result["n"], 2)
        self.assertFalse((self.out / "cases/z").exists())
        public = read(self.out / "cases/x/blind.json")
        for forbidden in ("gold", "correct", "reference_kind", "objective_mismatch", "123"):
            self.assertNotIn(forbidden, json.dumps(public))
        self.assertFalse((self.out / "api").exists())
        self.solve.assert_not_called()

    def test_requires_complete_and_consistent_freeze(self):
        factory = Mock()
        for complete, n in [(False, 3), (True, 10)]:
            dump(self.run_dir / "summary.json", {"complete": complete, "n": n})
            with self.assertRaises(ValueError):
                self.diagnose(client_factory=factory)
        dump(self.run_dir / "summary.json", {"complete": True, "n": 3})
        for rows in ("x,0\nx,0\nz,1\n", "x,0\ny,0\nz,0\n", "../escape,0\ny,0\nz,1\n"):
            self.table.write_text("case_id,selected_correct\n" + rows, encoding="utf-8")
            with self.assertRaises(ValueError):
                self.diagnose(cases=["x"], client_factory=factory)
        factory.assert_not_called()
        self.assertFalse(self.out.exists())

    def test_output_and_cache_isolation(self):
        for bad in (self.run_dir, self.run_dir / "diag", self.work / "diag"):
            with self.assertRaises(ValueError):
                diag.diagnose(self.run_dir, bad, work=self.work)
        with self.assertRaises(ValueError):
            self.diagnose(cases=["z"])
        self.diagnose()
        with self.assertRaises(FileExistsError):
            self.diagnose()

    def test_reject_numeric_answer_before_solver(self):
        for exp in ("123", "-123", "1.23e2", "120 + 3", "float('123')", "246/2"):
            with self.assertRaisesRegex(ValueError, "hardcoded"):
                diag.check_patch(SOURCE, SOURCE.replace("n = 2", f"n = {exp}"), 123.)
        diag.check_patch(SOURCE, SOURCE.replace("n = 2", "n = 3"), 123.)

    def test_frozen_multiturn_attribution_and_feedback(self):
        before = {p: p.read_bytes() for p in self.run_dir.rglob("*") if p.is_file()}
        calls = []
        clients = {}
        def factory(path):
            q = path.name

            def reply(prompt, body):
                calls.append((q, json.loads(body)))
                if "original_code" not in calls[-1][1]:
                    return {"hypotheses": [{"stage": "E2"}]}
                if q == "y":
                    return {"action": "abstain", "reason": "No isolatable change"}
                return proposal(("n = 120 + 3", "n = 4", "n = 5")[len(calls[-1][1]["prior_independent_trials"])])
            clients[path] = Mock(side_effect=reply)
            return clients[path]

        self.solve.side_effect = [
            {"correct": False, "status": "objective_mismatch", "solver": {"objective": 88, "elapsed_seconds": 3}},
            {"correct": True, "status": "correct", "solver": {"objective": 123, "elapsed_seconds": 4}},
        ]
        report = self.diagnose(client_factory=factory, solver_limit=30)
        self.assertEqual([q for q, _ in calls[:2]], ["x", "y"])
        self.assertTrue(all("evidence" not in req and "123" not in str(req) for _, req in calls[:2]))
        self.assertEqual(set(clients), {self.out / "api/x", self.out / "api/y"})
        self.assertEqual(calls[2][1]["evidence"]["gold"], 123)
        self.assertIn("plan", calls[2][1]["modelling_context"])
        self.assertEqual(calls[3][1]["prior_independent_trials"][0]["outcome"], "rejected")
        self.assertEqual(calls[4][1]["prior_independent_trials"][1]["solver"]["objective"], 88)
        self.assertEqual(self.solve.call_count, 2)
        for call, n in zip(self.solve.call_args_list, (4, 5)):
            self.assertEqual(call.args[2], SOURCE.replace("n = 2", f"n = {n}"))
            self.assertTrue(call.args[3].is_relative_to(self.out))
        self.assertEqual(self.solve.call_args_list[-1].kwargs["solver_limit"], 27)
        self.assertEqual(report["primary_stages"], {"E2": 2})
        self.assertEqual(report["reference_hypotheses"], {"E5": 1, "unclassified": 1})
        self.assertEqual(report["sandbox_tests_by_stage"], {"E5": 2})
        self.assertEqual(report["matched_stages_needing_review"], {"E5": 1})
        self.assertEqual(report["outcomes"], {"reference_match_needs_review": 1, "abstained": 1})
        self.assertEqual(before, {p: p.read_bytes() for p in self.run_dir.rglob("*") if p.is_file()})

    def test_modified_run_stops_before_reference(self):
        def mutate(*_):
            self.table.write_text("changed\n", encoding="utf8")
            return {}
        with self.assertRaisesRegex(ValueError, "changed"):
            self.diagnose(cases=["x"], client_factory=lambda _: Mock(side_effect=mutate))
        self.assertFalse((self.out / "cases/x/offline_evidence.json").exists())
        self.solve.assert_not_called()

    def test_infeasible_reference_and_model_failure_keep_partial_trials(self):
        dump(self.refs, [{"id": "x", "reference_kind": "infeasible", "gold": None}])
        client = Mock(side_effect=[{"hypotheses": []}, proposal("n = 4"), RuntimeError("untrusted")])
        self.solve.side_effect = [{"status": "solver_not_optimal", "correct": False}]
        report = self.diagnose(cases=["x"], client_factory=lambda _: client)
        self.assertEqual(report["outcomes"], {"trial_error": 1})
        self.assertEqual(report["cases"][0]["trials"][0]["outcome"], "trial_failed")
        self.assertIsNone(read(self.out / "cases/x/offline_evidence.json")["gold"])
        self.assertNotIn("untrusted", json.dumps(report))


if __name__ == "__main__":
    unittest.main()
