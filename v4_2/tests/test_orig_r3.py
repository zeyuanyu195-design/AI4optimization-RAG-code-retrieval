"""End-to-end test for unmodified Original R3 baseline runner (v4_2.orig_r3) + r3_diagnose compatibility."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from v4_2.data import RUNS, dump, read
from v4_2.orig_r3 import run as run_orig_r3
from v4_2.r3_diagnose import diagnose


MODEL_OK = """def build_model():
    return {
        "variables":[{"name":"x","type":"continuous","lb":0,"ub":10}],
        "objective":{"sense":"min","coefficients":{"x":2},"constant":0},
        "constraints":[{"name":"c1","coefficients":{"x":1},"sense":">=","rhs":4}]}
"""

MODEL_BAD = """def build_model():
    return {
        "variables":[{"name":"x","type":"continuous","lb":0,"ub":10}],
        "objective":{"sense":"min","coefficients":{"x":2},"constant":0},
        "constraints":[{"name":"c1","coefficients":{"x":1},"sense":">=","rhs":3}]}
"""


class ScriptedOrigR3:
    def __init__(self, folder):
        self.work = folder

    def request(self, req):
        return self(*(m["content"] for m in req["messages"]))

    def __call__(self, system, user):
        s = self.stage
        if s == "rerank":
            import json
            payload = json.loads(user)
            cid = payload["candidates"][0]["case_id"]
            return {"selected": [{"case_id": cid, "reason": "matching structure"}], "selection_note": "picked top 1"}
        if s == "generation":
            return {"code": MODEL_OK if (self.case_id == "bppc8-02" and self.work.name == "NS") else MODEL_BAD}
        if s in ("audit", "recheck"):
            return {"code": "def audit_model():\n    return {'verified': True, 'issues': []}"}
        if s == "pair_audit":
            return {"code": "def audit_pair():\n    return {'verdict': 'A', 'reason': 'A meets >=4', 'issues': [{'target':'B','counterexample':'x=3'}]}"}
        if s == "diagnosis_blind":
            return {"hypotheses": [{"stage": "E5", "evidence": "rhs 3 vs 4"}]}
        if s.startswith("diagnosis_trial_"):
            return {"action": "patch", "stage": "E5", "location": "c1", "reason": "fix rhs",
                    "evidence": "x >= 4", "expected": "obj=8", "counterexample": "x=3",
                    "before": '"rhs":3', "after": '"rhs":4'}
        raise AssertionError(s)


class OrigR3Tests(unittest.TestCase):
    def test_orig_r3_end_to_end_and_diagnose(self):
        real = RUNS["miplib"]
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / "work"
            inp = work / "inputs"
            for fn in ("documents.json", "tokenizer.json"):
                dst = inp / fn
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes((real / "inputs" / fn).read_bytes())
            for q in ("bppc8-02", "decomp1"):
                for sub in ("rankings", "query_elements"):
                    p = inp / sub / f"{q}.json"
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes((real / "inputs" / sub / f"{q}.json").read_bytes())
                dump(inp / f"prompts_no_rag/{q}.json", {
                    "messages": [{"role": "system", "content": "Return JSON code."},
                                 {"role": "user", "content": "Minimize 2 x subject to x >= 4."}]
                })
            dump(inp / "test_set.json", [
                {"id": "bppc8-02", "gold": 8.0, "reference_kind": "finite_objective"},
                {"id": "decomp1", "gold": 8.0, "reference_kind": "finite_objective"},
            ])
            out = root / "orig_r3_out"
            summary = run_orig_r3(work, ["bppc8-02", "decomp1"], out, ScriptedOrigR3, solver_limit=30, workers=2)
            self.assertTrue(summary["complete"])
            self.assertEqual(summary["v3_rag_correct"], 1)
            self.assertEqual(summary["pitfalls_correct"], 0)
            self.assertEqual(summary["ns_correct"], 1)
            self.assertEqual(summary["r2_correct"], 0)
            self.assertEqual(summary["correct"], 1)
            # Resume must verify frozen.json with 0 model calls
            self.assertEqual(run_orig_r3(work, ["bppc8-02", "decomp1"], out, lambda _: (_ for _ in ()).throw(AssertionError()), solver_limit=30), summary)
            diag = diagnose(out, root / "diag", work=work, client_factory=ScriptedOrigR3, trials=1, solver_limit=30)
            self.assertEqual(diag["outcomes"], {"reference_match_needs_review": 1})


if __name__ == "__main__":
    unittest.main()
