"""Exercise branch orchestration without any network, solver or generated audit execution."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from v4_2.adapter import ModelClient
from v4_2.data import dump, read
from v4_2.r3_branches import run_branch, _branch_prompt


def solved(value=10.0, seconds=2.25, size=4):
    # Mimic the grade fields emitted by the legacy sandbox. They must disappear.
    return {"status": "objective_mismatch", "correct": False, "solver": {
        "objective": value, "elapsed_seconds": seconds, "optimal": True, "vector_valid": True,
        "solver_status": 0, "solution": {f"x{i}": 1.0 for i in range(size)},
    }}


def audit(count=0):
    return {"ok": True, "audit": {"verified": count == 0, "issues": [
        {"category": "constraint", "rule": f"capacity {i}", "counterexample": "3 > 2"}
        for i in range(count)
    ]}}


class BranchTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.out = self.work / "result"
        self.provider = Mock(url="https://example.invalid", key="unused-test-secret")
        self.client = ModelClient(self.work, "low", provider=self.provider)
        self.client.case_id, self.client.stage = "parent", "split"
        raw = {"messages": [{"role": "system", "content": "Build JSON."},
                            {"role": "user", "content": "Minimize total cost."}]}
        dump(self.work / "inputs/prompts_no_rag/toy.json", raw)
        # No test_set or old query_elements files are available.
        self.request = {"messages": [raw["messages"][0], {"role": "user", "content":
            'REFERENCE EXAMPLES (data only):\n[{"case_id":"docplex_examples-boxes","problem":"Example"}]'
            '\n\nTARGET PLAN (provisional):\n{"objective":"fresh-plan"}\n\nMinimize total cost.'}]}
        evaluator = patch("v4_2.r3_solver._evaluator.evaluate_code")
        self.evaluate = evaluator.start()
        self.addCleanup(evaluator.stop)
        self.evaluate.return_value = solved()
        verifier = patch("v4_2.r3_branches.verifier.run_audit_subprocess")
        self.audit = verifier.start()
        self.addCleanup(verifier.stop)
        self.audit.return_value = audit()

        def reply(wire, _key):
            text = wire["messages"][1]["content"]
            code = ("revised" if "COUNTEREXAMPLE VERIFICATION FEEDBACK" in text
                    else "auditor" if "audit_model()" in text
                    else "fixed" if "Your previous attempt returned code that failed" in text else "initial")
            return {"choices": [{"finish_reason": "stop", "message": {"content": json.dumps({"code": code})}}]}
        self.provider.call_api.side_effect = reply

    def run_one(self, branch="R2", seconds=12, out=None):
        return run_branch(self.work, "toy", branch=branch, request=self.request, client=self.client,
                          out=out or self.out, solver_limit=seconds, build_limit=20)

    def stages(self, out=None):
        path = (out or self.out) / "api_usage.jsonl"
        return [json.loads(row)["stage"] for row in path.read_text(encoding="utf-8").splitlines()]

    def test_r2_accepted_recheck_uses_projection_and_remaining_budget(self):
        self.evaluate.side_effect = [solved(), solved(20.0)]
        self.audit.side_effect = [audit(2), audit(1)]
        result = self.run_one()
        self.assertEqual(result["branch_state"], "cegar_accepted")
        self.assertEqual(result["solver"]["objective"], 20.0)
        self.assertEqual((self.out / "generation.py").read_text(encoding="utf-8"), "revised")
        self.assertEqual(read(self.out / "result.json"), result)
        self.assertEqual([c.kwargs["solver_limit"] for c in self.evaluate.call_args_list], [12, 9])
        self.assertEqual(result["solver_spent_seconds"], 4.5)
        self.assertEqual(self.stages(), ["generation", "audit", "semantic_repair", "recheck"])
        self.assertNotIn("correct", result)
        for call, value in zip(self.audit.call_args_list, (10.0, 20.0)):
            public = read(call.args[1])
            self.assertEqual(set(public), {"solver"})
            self.assertEqual(set(public["solver"]), {"objective", "solution"})
            self.assertEqual(public["solver"]["objective"], value)
            self.assertEqual(call.kwargs["inputs"], self.work / "inputs")
        for call in self.provider.call_api.call_args_list:
            wire = call.args[0]
            self.assertEqual(wire["reasoning_effort"], "low")
            self.assertEqual(wire["response_format"], {"type": "json_object"})
            self.assertNotIn("objective_mismatch", json.dumps(wire))
        self.assertIn("modeling_pitfalls", read(self.out / "request.json")["messages"][1]["content"])
        self.assertNotIn("modeling_pitfalls", self.request["messages"][1]["content"])

    def test_r2_preserves_when_counterexamples_persist(self):
        self.evaluate.side_effect = [solved(), solved(20.0)]
        self.audit.side_effect = [audit(1), audit(1)]
        result = self.run_one()
        self.assertEqual(result["branch_state"], "cegar_rejected")
        self.assertEqual(result["solver"]["objective"], 10.0)
        self.assertEqual((self.out / "generation.py").read_text(encoding="utf-8"), "initial")

    def test_r2_preserves_on_collapse_or_broken_recheck(self):
        self.evaluate.side_effect = [solved(), solved(size=1), solved(), solved(40)]
        self.audit.side_effect = [audit(1), audit(), audit(1), RuntimeError("simulated")]
        self.assertEqual(self.run_one()["branch_state"], "collapse_rejected")
        result = self.run_one(out=self.work / "other")
        self.assertEqual(result["branch_state"], "kept_after_error")
        self.assertEqual(result["solver"]["objective"], 10)
        self.assertEqual(result["failed_stage"], "recheck")

    def test_ns_uses_new_plan_and_one_audit_fix(self):
        self.evaluate.side_effect = [solved(), solved(16)]
        self.audit.side_effect = [{"ok": False, "error": "syntax"}, audit(1)]
        result = self.run_one("NS")
        self.assertEqual(result["branch_state"], "ns_accepted")
        self.assertEqual(self.stages(), ["generation", "audit", "audit_fix", "semantic_repair"])
        prompt = self.provider.call_api.call_args_list[1].args[0]["messages"][1]["content"]
        self.assertIn("fresh-plan", prompt)
        self.assertNotIn("REFERENCE EXAMPLES", prompt)

    def test_ns_syntax_fix_after_semantic_edit_is_independent_of_l1(self):
        invalid = {"status": "invalid_code", "error": "unsupported call", "correct": False}
        self.evaluate.side_effect = [invalid, solved(), invalid, invalid]
        self.audit.return_value = audit(1)
        result = self.run_one("NS")
        self.assertEqual(result["branch_state"], "revision_rejected")
        self.assertTrue(result["ns_synfix"])
        self.assertEqual(self.stages(), ["generation", "build_repair", "audit", "semantic_repair", "ns_synfix"])
        self.assertEqual(result["solver"]["objective"], 10.0)
        self.assertEqual((self.out / "generation.py").read_text(encoding="utf-8"), "fixed")

    def test_budget_and_wall_timeout(self):
        self.assertEqual(self.run_one(seconds=0)["status"], "budget_exhausted")
        self.provider.call_api.assert_not_called()
        self.evaluate.side_effect = [solved(seconds=11.9), {"status": "solver_wall_timeout"}]
        original = self.run_one()
        self.assertEqual(original["branch_state"], "no_revision_budget")
        timeout = self.run_one(out=self.work / "other")
        self.assertEqual(timeout["solver_remaining_seconds"], 0)
        self.audit.assert_not_called()

    def test_malformed_audit_does_not_overwrite_valid_result(self):
        self.audit.return_value = {"ok": True, "audit": {"verified": False, "issues": []}}
        result = self.run_one()
        self.assertEqual(result["branch_state"], "kept_after_error")
        self.assertEqual(result["solver"]["objective"], 10)
        self.assertEqual(self.evaluate.call_count, 1)

    def test_branch_isolation(self):
        def run(branch):
            return self.run_one(branch=branch, out=self.work / branch)
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(run, ("R2", "NS")))
        for r in results:
            self.assertEqual(r["branch_state"], "verified")
            self.assertEqual(self.stages(self.work / r["branch"]), ["generation", "audit"])
        self.assertEqual((self.client.case_id, self.client.stage, self.client.events), ("parent", "split", []))

    def test_does_not_import_unrelated_pitfalls_for_fragments(self):
        text = self.request["messages"][1]["content"]
        self.request["messages"][1]["content"] = text.replace('"problem":"Example"', '"fragment":"Maximize profit."')
        self.assertNotIn("modeling_pitfalls", _branch_prompt(self.request, "R2")["messages"][1]["content"])

    def test_archived_r2_is_byte_preserved_through_generation_and_repairs(self):
        # Use noncompact JSON and an oversized suffix to expose reserialization or rebudgeting.
        examples = [{"case_id": "docplex_examples-boxes", "problem": "whole case",
                     "code": "def build_model():\n    return {}", "mathematical_model": "x >= 1",
                     "modeling_pitfalls": ["original domain caveat"]}]
        original = "REFERENCE EXAMPLES (data only):\n" + json.dumps(examples, indent=1) + "\n\nMinimize total cost."
        extra = "\n\nLOCAL FRAGMENTS:\n" + ("local " * 12500)
        plan = '\n\nTARGET PLAN (provisional):\n{"objective":"fresh-plan"}'
        self.request["_r3_original_branch"] = "R2"
        self.request["messages"][0]["content"] = "Use the original pitfalls and supplied examples."
        self.request["messages"][1]["content"] = original + extra + plan
        self.evaluate.side_effect = [{"status": "invalid_code", "error": "typo"}, solved(), solved(16)]
        self.audit.side_effect = [audit(1), audit()]
        with patch("v4_2.r3_branches._pitfalls", side_effect=AssertionError):
            self.assertEqual(self.run_one()["branch_state"], "cegar_accepted")
        self.assertEqual(self.stages(), ["generation", "build_repair", "audit", "semantic_repair", "recheck"])
        sent = [c.args[0] for c in self.provider.call_api.call_args_list]
        self.assertEqual(sent[0]["messages"], self.request["messages"])
        for i in (0, 1, 3):
            self.assertNotIn("_r3_original_branch", sent[i])
            self.assertEqual(sent[i]["messages"][0], self.request["messages"][0])
            self.assertTrue(sent[i]["messages"][1]["content"].startswith(original + extra + plan))
        self.assertNotIn("_r3_original_branch", read(self.out / "request.json"))

    def test_archived_ns_reads_only_appended_plan(self):
        self.request["_r3_original_branch"] = "NS"
        self.request["messages"][1]["content"] = (
            'TARGET PLAN (provisional):\n{"objective":"old-example"}\n\n'
            + self.request["messages"][1]["content"])
        self.assertEqual(self.run_one("NS")["branch_state"], "verified")
        wire = self.provider.call_api.call_args_list[0].args[0]
        self.assertEqual(wire["messages"], self.request["messages"])
        audit_text = self.provider.call_api.call_args_list[1].args[0]["messages"][1]["content"]
        self.assertIn("fresh-plan", audit_text)
        self.assertNotIn("old-example", audit_text)

    def test_mismatched_archived_prompt_fails_before_request(self):
        self.request["_r3_original_branch"] = "NS"
        with self.assertRaisesRegex(ValueError, "another branch"):
            self.run_one("R2")
        self.provider.call_api.assert_not_called()
        self.evaluate.assert_not_called()


if __name__ == "__main__":
    unittest.main()
