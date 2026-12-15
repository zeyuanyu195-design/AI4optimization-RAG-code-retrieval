"""Local integration fixtures. Scripted model replies, real RAG, audit workers and HiGHS."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from v4_2.data import dump, read
from v4_2.r3_diagnose import diagnose
from v4_2.r3_front import SEARCH_FIELDS
from v4_2.r3_plus import run, Settings
from v4_2.retrieval import Index


QUESTION = """TARGET QUESTION:
Minimize 2 x + 3 y.
x >= 4.
x in [0, 10]. y is binary.
If y = 1 then x <= 5."""
MODEL = """def build_model():
    return {
        "variables":[{"name":"x","type":"continuous","lb":0,"ub":10},
                     {"name":"y","type":"binary","lb":0,"ub":1}],
        "objective":{"sense":"min","coefficients":{"x":2,"y":3},"constant":0},
        "constraints":[{"name":"demand","coefficients":{"x":1},"sense":">=","rhs":LOW},
                       {"name":"cap","coefficients":{"x":1,"y":5},"sense":"<=","rhs":10}]}
"""
PAIR = """def audit_pair():
    if SOL_A['x'] >= 4 and SOL_B['x'] < 4:
        return {"verdict":"A","reason":"B violates the minimum demand",
                "issues":[{"target":"B","counterexample":"x < 4"}]}
    return {"verdict":"B","reason":"no counterexample","issues":[]}
"""


class Scripted:
    """Deliberate fault injection. No credentials, network, query_elements or reranking."""
    def __init__(self, work, events):
        self.work, self.trace = work, events

    def request(self, request):
        return self(*(m["content"] for m in request["messages"]))

    def __call__(self, system, user):
        q, s = self.case_id, self.stage
        self.trace.append((q, s))
        if s == "split_outline":
            return dict(variables="production quantity and binary setup decision",
                        objective="minimize total production cost and fixed cost",
                        constraints=["production must meet minimum demand", "indicator upper bound big M"])
        if s == "split_variables":
            return dict(sets=[], parameters=[], variables=["x in [0, 10]", "y: binary"])
        if s == "split_objective":
            return dict(objective=["Minimize 2 x + 3 y"])
        if s in ("split_constraint_1", "split_constraint_2"):
            return dict(constraints=["x >= 4" if s.endswith("1") else "y = 1 => x <= 5"])
        if s == "completion":
            assert "M_C2" in user
            return {"edits": []}
        if s == "generation":
            assert "M_C2" in user
            ok = q == "disagree" and self.work.name == "NS"
            return {"code": MODEL.replace("LOW", "4" if ok else "3")}
        if s == "audit":
            return {"code": "def audit_model():\n    return {'verified': True, 'issues': []}"}
        if s == "pair_audit":
            return {"code": PAIR}
        if s == "counterexample":
            return {"witness_id": 0}
        if s == "diagnosis_blind":
            assert "gold" not in json.loads(user)
            return {"hypotheses": [{"stage": "E7", "evidence": "demand bound"}]}
        if s.startswith("diagnosis_trial_"):
            return dict(action="patch", stage="E7", location="demand", reason="Wrong lower bound",
                        evidence="x >= 4", expected="Satisfy demand", counterexample="x=3 is not enough",
                        before='"rhs":3', after='"rhs":4' if s.endswith("2") else '"rhs":5')
        raise AssertionError(s)


def exercise(root):
    work, out = root / "public_fixture", root / "run"
    cases = ["disagree", "omission"]
    for q in cases:
        dump(work / f"inputs/prompts_no_rag/{q}.json", {"messages": [
            {"role": "system", "content": "Return JSON with the code for build_model."},
            {"role": "user", "content": QUESTION}]})
    dump(work / "inputs/test_set.json", [{"id": q, "gold": 8.0, "reference_kind": "finite_objective"} for q in cases])
    index = Index(fields=SEARCH_FIELDS)
    events = []
    def client(folder):
        return Scripted(folder, events)
    cfg = Settings(selection="strict", solver_limit=60, retrieval="local", completion="always")
    info = run(work, cases, out, cfg, index, client, workers=2, metadata={"fixture": "scripted"})
    if not info["complete"]:
        raise AssertionError(info)
    diag = diagnose(out, root / "diagnosis", work=work, client_factory=client, trials=2, solver_limit=60)
    count = len(events)
    assert run(work, cases, out, cfg, index, client, workers=2, metadata={"fixture": "scripted"}) == info
    assert count == len(events)
    return info, diag, events


class R3EndToEnd(unittest.TestCase):
    def test_stage_order_real_solve_and_post_run_diagnosis(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            info, diag, events = exercise(root)
            self.assertEqual(info["gained_over_r2"], ["disagree"])
            self.assertEqual(info["correct"], 1)
            self.assertEqual(diag["outcomes"], {"reference_match_needs_review": 1})
            self.assertEqual(len(diag["cases"][0]["trials"]), 2)
            for q in ("omission", "disagree"):
                steps = [s for case, s in events if case == q]
                self.assertEqual(steps[:7], ["split_outline", "split_variables", "split_objective",
                                              "split_constraint_1", "split_constraint_2", "completion", "generation"])
                folder = root / "run/cases" / q
                self.assertEqual(read(folder / "plan.json")["symbols"][-1]["name"], "M_C2")
                self.assertEqual(read(folder / "selected/result.json")["correct"], q == "disagree")
                self.assertNotIn("correct", read(folder / "selected/public.json"))
                self.assertTrue(all(read(folder / b / "result.json")["branch_state"] == "verified" for b in ("NS", "R2")))
            self.assertEqual([e[1] for e in events[-3:]], ["diagnosis_blind", "diagnosis_trial_1", "diagnosis_trial_2"])


if __name__ == "__main__":
    unittest.main()
