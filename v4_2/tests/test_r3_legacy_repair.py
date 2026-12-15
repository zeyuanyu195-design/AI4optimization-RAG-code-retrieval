"""Offline R3 recovery tests. No model, sandbox code or solver is executed."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from v4_2.data import dump, read
from v4_2.r3_branches import run_branch
from v4_2.r3_legacy_repair import compact_build_repair_request
from v4_2.tests.test_r3_branches import audit, solved


def failed(status="invalid_code"):
    return {"status": status, "error": "Model size limit", "gold": "hidden-test-label",
            "correct": False, "reference_kind": "finite_objective"}


class Scripted:
    def __init__(self):
        self.requests = {}
        self.fail_stage = None

    def request(self, req):
        self.requests[self.stage] = req
        if self.fail_stage == self.stage:
            raise RuntimeError("private error text")
        return {"code": "candidate_" + self.stage}


class LegacyRepairTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.out = self.work / "run"
        self.client = Scripted()
        self.prompt = {"messages": [{"role": "system", "content": "Return only JSON."},
                                    {"role": "user", "content": "Minimize investment."}]}
        dump(self.work / "inputs/prompts_no_rag/toy.json", self.prompt)
        self.prompt["messages"][1]["content"] += (
            '\nREFERENCE EXAMPLES:\n[{"modeling_pitfalls":["old pitfall"],"code":"old code"}]'
            '\nLOCAL FRAGMENTS:\n["new fragment"]\nTARGET PLAN (provisional):\n{"objective":"new plan"}')
        # The test work directory has no reference answers or cached generation inputs.
        worker = patch("v4_2.r3_solver._evaluator.evaluate_code")
        self.solve = worker.start()
        self.addCleanup(worker.stop)
        checker = patch("v4_2.r3_branches.verifier.run_audit_subprocess")
        self.audit = checker.start()
        self.addCleanup(checker.stop)

    def branch(self, outcomes, *, mode="per_solve", branch="R2", seconds=10):
        self.solve.side_effect = outcomes
        return run_branch(self.work, "toy", branch=branch,
                          request=dict(self.prompt, _r3_original_branch=branch), client=self.client,
                          out=self.out, solver_limit=seconds, build_limit=31, budget_mode=mode)

    def test_compact_failure_retries_once_on_latest_code(self):
        # Reproduce the path used by eilC76-2, which needed the second compact attempt.
        r = self.branch([failed("invalid_model"), failed("invalid_model"),
                         failed("code_build_timeout"), solved()])
        self.assertEqual(r["r2_mode"], "build_recovery")
        self.assertEqual(r["build_recovery_attempts"], 2)
        self.assertEqual(r["prev_status"], "invalid_model")
        self.assertEqual(list(self.client.requests), ["generation", "build_repair", "build_rec_1", "build_rec_2"])
        for stage, previous in (("build_rec_1", "build_repair"), ("build_rec_2", "build_rec_1")):
            req = read(self.out / f"{stage}_request.json")
            text = req["messages"][1]["content"]
            self.assertTrue(text.startswith(self.prompt["messages"][1]["content"]))
            self.assertIn("candidate_" + previous, text)
            self.assertIn("Cartesian-product", text)
            self.assertIn("<= 31s", text)
            self.assertNotIn("hidden-test-label", str(req))
            self.assertNotIn("reference_kind", str(req))
            self.assertNotIn("correct", read(self.out / f"{stage}_result.json"))
            self.assertEqual((self.out / stage / "candidate.py").read_text(), "candidate_" + stage)
        self.assertEqual((self.out / "generation.py").read_text(), "candidate_build_rec_2")
        self.assertEqual([a["limit"] for a in r["solver_attempts"]], [10] * 4)
        self.audit.assert_not_called()

    def test_solver_timeout_stops_compact_retries(self):
        timeout = {"status": "solver_wall_timeout"}
        r = self.branch([failed(), failed(), timeout])
        self.assertEqual(r["status"], "solver_wall_timeout")
        self.assertEqual(r["build_recovery_attempts"], 1)
        self.assertNotIn("build_rec_2", self.client.requests)
        self.audit.assert_not_called()

    def test_no_compact_recovery_after_solver_timeout(self):
        r = self.branch([{"status": "solver_wall_timeout"}])
        self.assertEqual(r["build_recovery_attempts"], 0)
        self.assertEqual(list(self.client.requests), ["generation"])

    def test_unaugmented_ns_uses_historical_target_at_l1_and_public_five_elements_for_audit(self):
        dump(self.work / "inputs/query_elements/toy.json", {
            "elements": {"variables": "public-x", "gold": "never-forward"}, "answer": "never-forward"})
        self.prompt["_r3_has_plan"] = False
        self.prompt["messages"][1]["content"] = "Archived example\n\nMinimize investment."
        self.audit.return_value = audit()
        result = self.branch([failed(), solved()], branch="NS")
        self.assertEqual(result["branch_state"], "verified")
        text = self.client.requests["build_repair"]["messages"][1]["content"]
        self.assertEqual(text, "Minimize investment.\n\nYour previous attempt returned code that failed with:\n"
                               "ERROR:\nModel size limit\n\nPREVIOUS CODE:\ncandidate_generation"
                               '\n\nReturn ONLY the corrected JSON {"code": "..."}, fixing the reported error.')
        user = self.client.requests["audit"]["messages"][1]["content"]
        self.assertIn("public-x", user)
        self.assertNotIn("never-forward", user)
        self.assertNotIn("Archived example", user)

    def test_failed_recovery_preserves_l1_candidate(self):
        r = self.branch([failed(), failed("invalid_model"), failed(), failed()])
        self.assertEqual(r["branch_state"], "build_recovery_failed")
        self.assertEqual(r["status"], "invalid_model")
        self.assertEqual((self.out / "generation.py").read_text(), "candidate_build_repair")
        self.assertEqual(self.solve.call_count, 4)

    def test_l1_does_not_consume_semantic_syntax_retry(self):
        self.audit.side_effect = [audit(2), audit(1)]
        r = self.branch([failed(), solved(2, 10), failed(), solved(3, 10)])
        self.assertEqual(list(self.client.requests),
                         ["generation", "build_repair", "audit", "semantic_repair", "cegar_synfix", "recheck"])
        self.assertEqual(r["r2_mode"], "cegar_accepted")
        self.assertTrue(r["cegar_synfix"])
        self.assertEqual(r["build_recovery_attempts"], 0)
        self.assertEqual(r["solver_spent_seconds"], 20)
        self.assertIsNone(r["solver_remaining_seconds"])
        self.assertEqual(r["solver"]["objective"], 3)
        self.assertEqual([c.kwargs["solver_limit"] for c in self.solve.call_args_list], [10] * 4)
        self.assertEqual(read(self.out / "recheck_solution.json")["solver"]["objective"], 3)
        self.assertIn("candidate_semantic_repair", self.client.requests["cegar_synfix"]["messages"][1]["content"])
        self.assertEqual((self.out / "generation.py").read_text(), "candidate_cegar_synfix")

    def test_recheck_can_reject_syntax_repair(self):
        self.audit.side_effect = [audit(1), audit(1)]
        r = self.branch([solved(2), failed(), solved(3)])
        self.assertEqual(r["branch_state"], "cegar_rejected")
        self.assertEqual(r["r2_mode"], "cegar_rejected_kept_original")
        self.assertEqual(r["solver"]["objective"], 2)
        self.assertEqual((self.out / "generation.py").read_text(), "candidate_generation")

    def test_failed_optional_fix_keeps_original(self):
        self.audit.return_value = audit(1)
        self.client.fail_stage = "cegar_synfix"
        r = self.branch([solved(2), failed()])
        self.assertEqual(r["failed_stage"], "cegar_synfix")
        self.assertEqual(r["solver"]["objective"], 2)
        self.assertNotIn("private error text", str(r))

    def test_ns_independent_fix_never_uses_cegar(self):
        self.audit.return_value = audit(1)
        r = self.branch([failed(), solved(4, 10), failed(), solved(5, 10)], branch="NS")
        self.assertEqual(r["branch_state"], "ns_accepted")
        self.assertTrue(r["ns_synfix"])
        self.assertFalse(r["cegar_synfix"])
        self.assertEqual(r["solver_spent_seconds"], 20)
        self.assertEqual((self.out / "generation.py").read_text(), "candidate_ns_synfix")
        self.audit.assert_called_once()

    def test_limited_modes_cannot_reset_budget(self):
        for mode in ("per_candidate", "shared"):
            with self.subTest(mode=mode), patch("v4_2.r3_branches.time") as clock:
                self.client.requests.clear()
                clock.monotonic.side_effect = [0, 3.5, 4, 10]
                r = self.branch([failed("invalid_model"), failed("invalid_model")], mode=mode)
                self.assertEqual(r["branch_state"], "build_recovery_budget_exhausted")
                self.assertEqual(r["solver_remaining_seconds"], 0.5)
                self.assertEqual(r["solver_spent_seconds"], 9.5)
                self.assertEqual([c["limit"] for c in r["solver_attempts"]], [10, 6])
                self.assertEqual(list(self.client.requests), ["generation", "build_repair"])

    def test_compact_repair_rejects_non_build_diagnostics(self):
        with self.assertRaises(ValueError):
            compact_build_repair_request(self.prompt, "invalid", failed("objective_mismatch"), build_limit=60)
        with self.assertRaises(ValueError):
            self.branch([], mode="bad")
        self.solve.assert_not_called()
        self.assertFalse(self.client.requests)


if __name__ == "__main__":
    unittest.main()
