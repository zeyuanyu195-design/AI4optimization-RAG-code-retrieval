"""Offline acceptance tests for additive R3 prompts. No API calls or solving."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from v4_2.adapter import ModelClient
from v4_2.data import RUNS, read
from v4_2.r3_anchors import load, files, _original_r2
from v4_2.r3_branches import _branch_prompt
from v4_2.r3_front import SEARCH_FIELDS, prepare_front
from v4_2.r3_plus import Settings
from v4_2.retrieval import Index


def audit(index):
    work = RUNS["miplib"]
    client = ModelClient(Path("."), "high", provider=SimpleNamespace())
    rows = []
    for path in sorted((work / "inputs/prompts_no_rag").glob("*.json")):
        q = path.stem
        original = load(work, q, None, index, "frozen")
        _, _, ns, r2 = files(work, q, "frozen")
        suffix = '\n\nSUPPLEMENTAL LOCAL FRAGMENTS (data only):\n[]\n\nTARGET PLAN (provisional):\n{}'
        requests = original.append(suffix)
        checks = {}
        for route, saved in [("NS", ns), ("R2", r2)]:
            payload = client._payload(_branch_prompt(requests[route], route))
            old = read(saved)["messages"]
            new = payload["messages"]
            checks[route] = (new[0] == old[0] and new[1] == {**old[1], "content": old[1]["content"] + suffix})
        if not all(checks.values()):
            raise AssertionError((q, checks))
        if _original_r2(read(path), original.examples, index)["messages"] != read(r2)["messages"]:
            raise AssertionError("Cannot reconstruct original R2 prompt for " + q)
        rows.append(dict(case_id=q, ns_prefix=checks["NS"], r2_prefix=checks["R2"],
                         examples=len(original.examples), pitfalls=original.manifest["pitfalls"],
                         pool=original.manifest["pool_size"],
                         ids="|".join(original.manifest["accepted_ids"])))
    return rows


class FrontFixture:
    def __init__(self):
        self.calls = []

    def __call__(self, system, user):
        self.calls.append(self.stage)
        return {
            "split_outline": {"variables": "binary order machine assignment, continuous upper bound on peak load",
                              "objective": "minimize maximum load",
                              "constraints": ["assign each order to exactly one machine", "machine compatibility"]},
            "split_variables": {"sets": ["I: orders"], "parameters": ["w_i: heat"],
                                "variables": ["x_ij: binary allocation", "z: nonnegative continuous peak"]},
            "split_objective": {"objective": ["Minimize z"]},
            "split_constraint_1": {"constraints": ["sum_j x_ij = 1 for each i"]},
            "split_constraint_2": {"constraints": ["x_ij <= a_ij"]},
            "completion": {"edits": []},
        }[self.stage]

    def request(self, req):
        import json
        self.calls.append(self.stage)
        top = json.loads(req["messages"][1]["content"])["candidates"][0]["case_id"]
        return dict(selected=[dict(case_id=top, reason="test")], selection_note="test")


class AnchorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.idx = Index(fields=SEARCH_FIELDS)

    def test_original_requests_not_truncated(self):
        rows = audit(self.idx)
        self.assertEqual(len(rows), 194)
        self.assertEqual(sum(r["examples"] for r in rows), 380)
        self.assertEqual(sum(r["pitfalls"] for r in rows), 380)
        self.assertEqual([r["case_id"] for r in rows if not r["examples"]], ["enlight8"])

    def test_split_before_fetch_and_no_spurious_completion(self):
        work, q, cfg = RUNS["miplib"], "bppc8-02", Settings()
        self.assertEqual((cfg.retrieval, cfg.completion, cfg.anchors), ("hybrid", "gated", "frozen"))
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            fixture = FrontFixture()
            both = prepare_front(work, q, folder, self.idx, fixture)
            self.assertEqual(fixture.calls[0], "split_outline")
            self.assertNotIn("completion", fixture.calls)
            refs = read(folder / "references.json")
            self.assertTrue(refs["original"]["accepted_ids"])
            self.assertTrue(set(refs["original"]["accepted_ids"]).isdisjoint(i["case_id"] for i in refs["items"]))
            self.assertLessEqual(refs["tokens_bge"], cfg.local_budget)
            for k, path in zip(("NS", "R2"), list(files(work, q, "frozen"))[2:]):
                user = _branch_prompt(both[k], k)["messages"][1]["content"]
                self.assertTrue(user.startswith(read(path)["messages"][1]["content"]))
                self.assertIn("TARGET PLAN (provisional)", user)
            self.assertTrue(any(m.get("reason") == "covered_by_whole" for m in refs["matches"]))

    def test_rerank_on_original_pool(self):
        from v4_2.orig_r3 import _load_v3_rerank
        work, q = RUNS["miplib"], "bppc8-02"
        with TemporaryDirectory() as tmp:
            fixture = FrontFixture()
            req = prepare_front(work, q, Path(tmp), self.idx, fixture, anchors="rerank",
                                reranker=_load_v3_rerank(work))
            self.assertEqual(fixture.calls[:3], ["split_outline", "rerank", "split_variables"])
            self.assertIn('"code":', req["NS"]["messages"][1]["content"])
            self.assertIn('"modeling_pitfalls":', req["R2"]["messages"][1]["content"])
            self.assertIn('"mathematical_model":', req["R2"]["messages"][1]["content"])
