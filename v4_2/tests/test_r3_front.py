import unittest
from unittest.mock import Mock

from v4_2.planner import make_plan, complete_plan
from v4_2.r3_front import References, SEARCH_FIELDS
from v4_2.retrieval import Index


class FrontChecks(unittest.TestCase):
    def test_short_variable_query_needs_domain_and_role(self):
        def row(cid, variables):
            return {"case_id": cid, "group_id": cid, "source_dataset": "test", "description": "sample",
                    "five_elements": {"sets": "", "parameters": "", "variables": variables,
                                      "objective": "", "constraints": ""}}
        index = Index(items=[
            row("binary", "x_ij binary: assignment to machine"),
            row("wrong", "x_ij continuous: assignment to machine"),
            row("other", "x_ij binary: setup of machine"),
        ], fields=SEARCH_FIELDS)
        refs = References(index, "case", "question", "local")
        hits = refs.fetch("V1", "variables", "binary assignment to machine")
        self.assertEqual([r["case_id"] for r in hits], ["binary"])
        self.assertFalse(References(index, "binary", "question", "local").fetch(
            "V1", "variables", "binary assignment to machine"))
        self.assertNotIn("objective", refs.report()["items"][0])

    def test_derived_big_m_cannot_survive_stale_bound(self):
        prompt = "x bounded by 10. If y is 1 then x cannot exceed 5."
        plan = make_plan({"variables": ["x in [0, 10]", "y: binary"],
                          "objective": ["Minimize x"], "constraints": ["y = 1 => x <= 5"]}, prompt)
        reply = Mock(return_value={"edits": [dict(op="revise", target_id="V1", text="x in [0, 5]",
                      evidence="x bounded by 10", reason="tighten the bounds")]})
        result = complete_plan(plan, prompt, reply, gated=False)
        self.assertEqual(result["symbols"][0]["text"], "x in [0, 10]")
        self.assertIn("M_C1 = 5.0", result["symbols"][-1]["text"])
        self.assertEqual(result["history"][-1]["stage"], "rejected")
