"""Exercise both High audit entry points without a model, solver, or generated code."""
import contextlib
import io
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

with patch.object(sys, "path", [str(pathlib.Path(__file__).resolve().parent), *sys.path]):
    import run_ablation_a_ns_only as ns
    import run_round2_cegar as r2
    import verifier


VALID = dict(optimal=True, vector_valid=True, objective=0.0, solution={"x": 0.0})


class BlindInputs(unittest.TestCase):
    def test_public_projection(self):
        for wrong in ({"optimal": False}, {"vector_valid": False}, {"objective": None},
                      {"objective": float("inf")}, {"objective": float("nan")}, {"solution": None}):
            self.assertIsNone(verifier.audit_projection({"solver": {**VALID, **wrong}}))
        self.assertIsNone(verifier.audit_projection({"solver": {"solver_status": 2}}))
        public = verifier.audit_projection({"solver": {**VALID, "gold": 9}, "correct": False})
        self.assertEqual(public, {"solver": {"objective": 0.0, "solution": {"x": 0.0}}})

    def test_outputs_are_isolated(self):
        root = pathlib.Path(__file__).resolve().parent / "blind_v1"
        self.assertEqual(ns.WORK, root / "ablation_a_ns")
        self.assertEqual(r2.WORK, root / "round2_cegar_refined")

    def test_both_audit_gates_ignore_grading(self):
        for runner in (ns, r2):
            for kind in ("finite_objective", "infeasible"):
                with self.subTest(runner=runner.__name__, reference_kind=kind):
                    self.run_fixture(runner, kind)

    def run_fixture(self, runner, kind):
        with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
            root = pathlib.Path(tmp)
            seen = {}
            def audit(qid, code_path, sol_path, *_):
                seen[qid] = (code_path.parent.name, runner.rt.read(sol_path))
                return {"ok": True, "audit": {"verified": True}}

            items = []
            for qid, valid in (("example", True), ("bad_vector", False)):
                infeasible = kind == "infeasible"
                items.append(dict(id=qid, reference_kind=kind, gold=None if infeasible else 0.0))
                rec = dict(case_id=qid, correct=valid and not infeasible,
                           status="infeasibility_status_mismatch" if infeasible else "correct",
                           solver={**VALID, "vector_valid": valid}, repaired=True, repaired_L1=True)
                for arm in ("rag", "no_rag", "pitfalls"):
                    runner.rt.save(root / "results" / arm / (qid + ".json"), rec)

            stack.enter_context(patch.object(runner, "V3_HIGH", root))
            stack.enter_context(patch.object(runner, "WORK", root / "blind"))
            stack.enter_context(patch.object(runner.rt, "get_key", return_value=None))
            stack.enter_context(patch.object(runner.drv, "load_items", return_value=items))
            api = stack.enter_context(patch.object(runner.drv, "call_api_cached", side_effect=AssertionError))
            solve = stack.enter_context(patch.object(runner.drv.code_eval, "evaluate_code", side_effect=AssertionError))
            if runner is ns:
                stack.enter_context(patch.object(verifier, "verify_solved_model", side_effect=audit))
            else:
                stack.enter_context(patch.object(runner, "PF_BASE", root / "results/pitfalls"))
                stack.enter_context(patch.object(runner, "WB_OLD", root))
                stack.enter_context(patch.object(runner, "strict_verify_one", side_effect=audit))
            with contextlib.redirect_stdout(io.StringIO()):
                runner.main()
            api.assert_not_called()
            solve.assert_not_called()
            expected_code = "rag_repair" if runner is ns else "generated_code_L1"
            self.assertEqual(seen, {"example": (expected_code, {"solver": {"objective": 0.0, "solution": {"x": 0.0}}})})


if __name__ == "__main__":
    unittest.main()
