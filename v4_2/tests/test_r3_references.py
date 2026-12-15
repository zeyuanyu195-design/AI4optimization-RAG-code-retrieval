"""Offline checks of the shared R3 reference selection and revision boundaries."""
from types import SimpleNamespace
import unittest

from v4_2.planner import make_plan
from v4_2.r3_front import References
from v4_2.r3_split import _examples
from v4_2.retrieval import compact


class MemoryIndex:
    """Prescribe hit order so each filter and replacement is independently testable."""
    def __init__(self, rows, ranking):
        self.parents, self.ranking, self.queries = {}, ranking, []
        for cid, group, fragment in rows:
            self.parents[cid] = dict(case_id=cid, group_id=group, source_dataset="fixture",
                                     mathematical_model=fragment, five_elements={"constraints": fragment})

    def anchors(self, *ids):
        return SimpleNamespace(manifest={"accepted_ids": list(ids)}, examples=[
            dict(case_id=cid, mathematical_model=self.parents[cid]["mathematical_model"]) for cid in ids
        ])

    def search(self, tasks, choice, scope, per_task):
        spec, = tasks
        self.queries.append(spec["text"])
        hits = [dict(case_id=cid) for cid in self.ranking.get(spec["text"], [])[:per_task]]
        return [dict(task_id=spec["id"], field=spec["field"], text=spec["text"], hits=hits)]

    def pack(self, rows, choice, style, budget, max_local):
        row, = rows
        hit, = row["hits"]
        cid = hit["case_id"]
        item = dict(case_id=cid, field=row["field"], fragment=self.parents[cid]["mathematical_model"], check=[])
        return {"context": compact([item])}

    @staticmethod
    def tokens(text):
        return len(text)


class ReferenceChecks(unittest.TestCase):
    def test_second_witness_visible_and_only_proven_coverage_skips(self):
        idx = MemoryIndex([("first", "first", "x_i >= U_i y_i"), ("witness", "witness", "x_i <= U_i y_i"),
                           ("local", "local", "sum x <= capacity")], {"capacity": ["first", "local"]})
        refs = References(idx, "target", "", "hybrid", load_whole=lambda: idx.anchors("first", "witness"))
        hits = refs.fetch("C1", "constraints", "x_i ≤ U_i y_i")
        self.assertEqual(_examples(hits, "constraints")[0]["case_id"], "witness")
        self.assertEqual(refs.rows[0]["coverage"]["case_id"], "witness")
        self.assertFalse(idx.queries)
        refs.fetch("C2", "constraints", "capacity")
        self.assertEqual(idx.queries, ["capacity"])
        self.assertEqual(refs.used[0]["case_id"], "local")
        self.assertEqual(refs.rows[-1]["hits"][0]["skipped_reason"], "duplicate_group")
        self.assertEqual([a["case_id"] for a in refs.anchor], ["first", "witness"])

    def test_scoped_or_missing_assignment_quantifier_never_suppresses(self):
        for suffix in ["", " for all i in I with urgent priority", " for selected jobs"]:
            idx = MemoryIndex([("a", "a", "sum_{r in R} y_{i,r} = 1" + suffix)], {})
            idx.parents["a"]["five_elements"]["variables"] = "y_{i,r} in {0,1}: job i assigned to machine r"
            refs = References(idx, "q", "", "hybrid", load_whole=lambda: idx.anchors("a"))
            task = "Assign each job to exactly one machine"
            refs.fetch("C1", "constraints", task)
            self.assertEqual(idx.queries, [task])
            self.assertFalse(refs.rows[0]["coverage"]["covered"])

    def test_filter_then_fill_before_sending_to_model(self):
        idx = MemoryIndex([
            ("anchor", "a", "y <= b"), ("sibling", "a", "u >= v"), ("x", "x", "sum x >= demand"),
            ("twin", "x", "q = c"), ("dup", "d", " SUM    x >= demand "),
            ("file", "f", "see data.csv"), ("long", "l", "oversized " * 40), ("ok", "ok", "w <= z"),
        ], {"first": ["x"], "next": ["sibling", "twin", "dup", "file", "long", "ok"]})
        refs = References(idx, "q", "", "hybrid", 330, load_whole=lambda: idx.anchors("anchor"))
        refs.fetch("C1", "constraints", "first")
        hits = refs.fetch("C2", "constraints", "next")
        self.assertEqual([r["case_id"] for r in hits], ["anchor", "ok"])
        self.assertEqual([r["case_id"] for r in refs.used], ["x", "ok"])
        self.assertEqual([h["skipped_reason"] for h in refs.rows[-1]["hits"][:-1]],
                         ["duplicate_group", "duplicate_group", "duplicate_fragment",
                          "fragment_filtered", "reference_budget"])
        self.assertLessEqual(refs.report()["tokens_bge"], refs.budget)

    def test_revise_replaces_old_and_releases_budget_and_group(self):
        idx = MemoryIndex([("x", "same", "x <= demand"), ("y", "same", "x >= demand")],
                          {"old": ["x"], "new": ["y"]})
        refs = References(idx, "q", "", "local", 150)
        plan = make_plan({"constraints": ["old"]})
        refs.bind(plan, [])
        refs.fetch("C1", "constraints", "old")
        plan["tasks"][0].update(text="new", source="revised", round=1)
        active = refs.refresh(plan)
        self.assertEqual([r["case_id"] for r in active], ["y"])
        self.assertFalse(refs.rows[0]["active"])
        self.assertEqual(refs.rows[0]["superseded_by"], ["C1"])
        self.assertEqual(refs.refresh(plan), active)
        self.assertEqual(idx.queries, ["old", "new"])
        plan["tasks"][0].update(text="old", round=2)
        self.assertEqual([r["case_id"] for r in refs.refresh(plan)], ["x"])

    def test_split_task_rebinds_all_children_and_preserves_other_families(self):
        idx = MemoryIndex([(c, c, "row " + c) for c in "ABXY"],
                          {"family": ["A"], "outside": ["B"], "first": ["X"], "changed": ["Y"]})
        refs = References(idx, "q", "", "local")
        refs.fetch("C1", "constraints", "family")
        refs.fetch("C2", "constraints", "outside")
        trace = [dict(field="constraints", task_id="C1", output={"constraints": ["first", "second"]}),
                 dict(field="constraints", task_id="C2", output={"constraints": ["third"]})]
        plan = make_plan({"constraints": ["first", "second", "third"]})
        refs.bind(plan, trace)
        self.assertEqual(trace[0]["plan_ids"], ["C1", "C2"])
        self.assertEqual(refs.rows[1]["plan_ids"], ["C3"])
        self.assertEqual([item["plan_ids"] for item in refs.used], [["C1", "C2"], ["C3"]])
        self.assertFalse(any("task" in item for item in refs.used))
        plan["tasks"][1].update(text="changed", source="revised", round=1)
        active = refs.refresh(plan)
        self.assertEqual([r["case_id"] for r in active], ["B", "Y", "X"])
        self.assertEqual([r["plan_ids"] for r in active], [["C3"], ["C2"], ["C1"]])
        self.assertEqual(active, refs.report()["items"])
        self.assertFalse(any("edit_" in compact(r) for r in active))
        self.assertNotIn("A", [r["case_id"] for r in refs.used])
        self.assertTrue(refs.rows[1]["active"])
        self.assertEqual(refs.rows[2]["plan_ids"], ["C2"])
        self.assertEqual(idx.queries, ["family", "outside", "changed", "first"])

    def test_binding_expanded_ids_repacks_with_the_next_hit_inside_budget(self):
        idx = MemoryIndex([("A", "a", "extended fragment"), ("B", "b", "short")],
                          {"family": ["A", "B"]})
        refs = References(idx, "q", "", "local")
        refs.fetch("C1", "constraints", "family")
        self.assertEqual(refs.used[0]["case_id"], "A")
        refs.budget = refs.report()["tokens_bge"]
        trace = [dict(field="constraints", task_id="C1", output={"constraints": ["first", "second"]})]
        refs.bind(make_plan(trace[0]["output"]), trace)
        self.assertEqual(idx.queries, ["family"])
        self.assertEqual(refs.used[0]["case_id"], "B")
        self.assertEqual(refs.used[0]["plan_ids"], ["C1", "C2"])
        self.assertEqual(refs.rows[0]["hits"][0]["skipped_reason"], "reference_budget")
        self.assertLessEqual(refs.report()["tokens_bge"], refs.budget)

    def test_no_match_after_edit_keeps_whole_without_stale_fragment(self):
        idx = MemoryIndex([("a", "a", "unrelated"), ("b", "b", "obsolete")], {"old": ["b"]})
        refs = References(idx, "q", "", "hybrid", load_whole=lambda: idx.anchors("a"))
        plan = make_plan({"constraints": ["old"]})
        refs.bind(plan, [])
        refs.fetch("C1", "constraints", "old")
        plan["tasks"][0].update(text="no reference", source="revised", round=1)
        self.assertEqual(refs.refresh(plan), refs.anchor)
        self.assertEqual(refs.used, [])
        self.assertEqual(refs.report()["tokens_bge"], 0)


if __name__ == "__main__":
    unittest.main()
