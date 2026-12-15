"""Offline historical R3 prompt, routing, isolated audit and blind synthesis tests."""
import ast
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from v4_2 import r3_pair
from v4_2.data import ROOT, dump, read


QUESTION = "Minimize 2 x subject to x >= demand in parameters.csv."
PRIVATE = "PRIVATE_GRADE_OR_CREDENTIAL"
REPAIR = {"verdict": "REPAIR", "reason": "两者均违反下界", "issues": [
    {"target": "BOTH", "counterexample": "x < 4"}]}
FIXED = """def build_model():
    demand = float(read_csv("parameters.csv")[0]["demand"])
    return {"variables":[{"name":"x","type":"continuous","lb":0,"ub":10}],
            "objective":{"sense":"min","coefficients":{"x":2},"constant":0},
            "constraints":[{"name":"c","coefficients":{"x":1},"sense":">=","rhs":demand}]}
"""


def audit(verdict):
    return "def audit_pair():\n    return " + repr(verdict)


class Scripted:
    def __init__(self, *answers):
        self.calls = []
        self.answers = iter(answers)

    def __call__(self, system, user):
        self.calls.append((self.stage, system, user))
        answer = next(self.answers)
        if isinstance(answer, Exception):
            raise answer
        return {"code": answer}

    def request(self, request):
        self.synthesis = deepcopy(request)
        return self(*(m["content"] for m in request["messages"]))


class LegacyPair(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.folder = self.work / "run"
        self.r2 = {"messages": [{"role": "system", "content": "R2 system", "private": PRIVATE},
                                {"role": "user", "content": "R2 pitfalls\n" + QUESTION}],
                   "gold": PRIVATE, "temperature": 0.1}
        dump(self.work / "inputs/prompts_no_rag/q.json", {"messages": [
            {"role": "system", "content": "base"}, {"role": "user", "content": QUESTION}]})
        csv = self.work / "parameters.csv"
        csv.write_bytes(b"demand,price\n4,2\n")
        dump(self.work / "inputs/public_input_manifests/q.json", {
            "public_root": str(self.work),
            "input_files": {csv.name: hashlib.sha256(csv.read_bytes()).hexdigest()}})
        self.records, self.codes = {}, {}
        for branch, x in (("NS", 2.5), ("R2", 3)):
            directory = self.folder / branch
            directory.mkdir(parents=True)
            source = FIXED if branch == "NS" else "def build_model():\n    return {}\n"
            self.codes[branch] = source + "#" + branch * 7000
            (directory / "generation.py").write_text(self.codes[branch], encoding="utf-8")
            self.records[branch] = {"gold": PRIVATE, "correct": PRIVATE, "solver": {
                "objective": 2 * x, "solution": {"x": x}, "solver_status": 0,
                "elapsed_seconds": 0.1, "vector_valid": True, "optimal": True, "private": PRIVATE}}

    def select(self, client, *, request=True, policy="original", remaining=30):
        return r3_pair.choose(self.work, "q", self.records, self.folder,
                              self.r2 if request else None, client, policy=policy,
                              remaining=remaining, build_limit=30)

    def test_verbatim_pair_prompt_with_two_real_public_summaries_and_helpers(self):
        code = """def below(sol):
    return sol["x"] < float(read_csv("parameters.csv")[0]["demand"])
def audit_pair():
    def check():
        return below(SOL_A) and below(SOL_B) and OBJ_A < OBJ_B
    return {"verdict":"B" if check() else "A", "reason":"checked", "issues":[]}
"""
        client = Scripted(code)
        self.assertEqual(self.select(client), ("R2", "confirmed"))
        self.assertEqual(len(client.calls), 1)
        stage, system, user = client.calls[0]
        self.assertEqual(stage, "pair_audit")
        # Inspect the legacy literal without importing or running its driver.
        driver = ROOT / "v3_neuro_symbolic/run_round3_comparative_ns.py"
        tree = ast.parse(driver.read_text(encoding="utf-8-sig"))
        literal = next(n.value for n in tree.body if isinstance(n, ast.Assign)
                       and getattr(n.targets[0], "id", "") == "PAIR_AUDIT_SYSTEM")
        self.assertEqual(system, ast.literal_eval(literal))
        a, b = self.codes["NS"], self.codes["R2"]
        sym_a, sym_b = [r3_pair.verifier.symbolic_static_audit(
            "q", self.codes[key], self.records[key], inputs=self.work / "inputs")
            for key in ("NS", "R2")]
        self.assertEqual(sym_a["num_fractional_vars"], 1)
        self.assertTrue(sym_a["full_parameter_tables"])
        self.assertIn("UNREAD_FILE", str(sym_b))
        self.assertEqual(user, (
            f"{QUESTION}\n\n"
            f"=== MODEL A (`OBJ_A = 5.0`) ===\n```python\n{a[:12000]}\n```\n"
            f"MODEL A SUMMARY:\n{json.dumps(sym_a, ensure_ascii=False)}\n\n"
            f"=== MODEL B (`OBJ_B = 6`) ===\n```python\n{b[:12000]}\n```\n"
            f"MODEL B SUMMARY:\n{json.dumps(sym_b, ensure_ascii=False)}\n\n"
            'Write `def audit_pair():` and return ONLY JSON `{"code": "..."}`.'))
        self.assertNotIn(PRIVATE, user)
        self.assertNotIn(PRIVATE, str(read(self.folder / "pair/solutions.json")))

    def test_one_correction_after_blocked_import_then_a(self):
        client = Scripted("def audit_pair():\n    import os",
                          audit({"verdict": "A", "reason": "choose A", "issues": []}))
        self.assertEqual(self.select(client), ("NS", "accepted_original"))
        first, retry = client.calls
        self.assertEqual(retry[:2], ("pair_audit_fix", first[1]))
        self.assertEqual(retry[2], first[2] + '\n\nPrevious audit_pair() error: Unsupported construct: Import'
                         '\nReturn valid JSON {"code": "..."}.')

    def test_fallback_after_provider_error_and_forbidden_helper(self):
        client = Scripted(RuntimeError(PRIVATE), "def open():\n    return 1\n" + audit(REPAIR))
        self.assertEqual(self.select(client), ("R2", "pair_error"))
        decision = read(self.folder / "pair/decision.json")
        self.assertEqual(decision["verdict"]["verdict"], "B")
        self.assertEqual(len(client.calls), 2)
        self.assertIn("RuntimeError", client.calls[1][2])
        self.assertNotIn(PRIVATE, str(client.calls) + str(decision))

    def test_synthesis_reuses_r2_public_prompt_and_solves_blind(self):
        before = deepcopy(self.r2)
        client = Scripted(audit(REPAIR), FIXED)
        self.assertEqual(self.select(client), ("synthesis", "accepted_original"))
        self.assertEqual(self.r2, before)
        stage, system, user = client.calls[1]
        self.assertEqual((stage, system), ("pair_synthesis", "R2 system"))
        self.assertEqual(client.synthesis["temperature"], 0.1)
        self.assertNotIn(PRIVATE, str(client.synthesis))
        self.assertEqual(user, (
            "R2 pitfalls\n" + QUESTION +
            "\n\n=== COMPARATIVE NEURO-SYMBOLIC SYNTHESIS ===\n"
            "Two previous formulations BOTH failed verification:\n"
            f"VERDICT: {json.dumps(REPAIR, ensure_ascii=False)}\n\n"
            f"MODEL A (`OBJ_A=5.0`):\n{self.codes['NS'][:8000]}\n\n"
            f"MODEL B (`OBJ_B=6`):\n{self.codes['R2'][:8000]}\n\n"
            'Synthesize a corrected `def build_model():` (<=20,000 vars, no `.sort()`/`set.add()`) resolving ALL counterexamples above. Return ONLY JSON `{"code": "..."}`.'))
        record = self.records["synthesis"]
        self.assertEqual(record["solver"]["objective"], 8)
        self.assertNotIn("correct", record)
        self.assertNotIn("gold", record)

    def test_missing_r2_prompt_uses_base_and_unverified_synthesis_keeps_b(self):
        client = Scripted(audit(REPAIR), FIXED)
        with patch.object(r3_pair, "_blind_score", return_value={"status": "solver_wall_timeout"}) as score:
            self.assertEqual(self.select(client, request=False, remaining=3600), ("R2", "unverified_synthesis"))
        self.assertEqual(score.call_args.kwargs, {"solver_limit": 3600, "build_limit": 30})
        self.assertEqual(client.calls[1][1], "base")
        self.assertTrue(client.calls[1][2].startswith(QUESTION))

    def test_no_budget_no_synthesis_and_no_disagreement_no_audit(self):
        client = Scripted(audit(REPAIR))
        self.assertEqual(self.select(client, remaining=0), ("R2", "no_synthesis_budget"))
        self.assertEqual(len(client.calls), 1)
        client = Scripted()
        self.assertEqual(self.select(client, policy="automatic"), ("R2", "arbitration_off"))
        self.records["NS"]["solver"]["objective"] = 6.01
        self.assertEqual(self.select(client), ("R2", "agreement"))
        self.records["R2"]["solver"]["vector_valid"] = False
        self.assertEqual(self.select(client), ("NS", "one_certificate"))
        self.assertEqual(client.calls, [])


if __name__ == "__main__":
    unittest.main()
