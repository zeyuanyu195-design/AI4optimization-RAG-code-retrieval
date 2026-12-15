"""Conservative task coverage with synthetic and archived whole-case structures."""
from copy import deepcopy
import unittest

from v4_2.r3_coverage import coverage


def example(*, variable=None, objective=None, constraint=None, cid="source"):
    rows = {
        "variables": variable or "y_{i,r} in {0, 1}: 1 if job i is assigned to machine r, for all i in I, r in R",
        "objective": objective or "minimize project makespan",
        "constraints": constraint or "unique assignment: sum_{r in R} y_{i,r} = 1 for all i in I",
    }
    model = "\n".join(rows.values())
    return ({"case_id": cid, "problem": "Scheduling", "mathematical_model": model, "code": "opaque"},
            {"case_id": cid, "mathematical_model": model, "five_elements": rows})


class CoverageTests(unittest.TestCase):
    def check_task(self, field, text, expected, **source):
        anchor, parent = example(**source)
        result = coverage(field, text, [anchor], {anchor["case_id"]: parent})
        self.assertIs(result["covered"], expected, (result, text, source))
        self.assertTrue(result["reason"])
        if expected:
            self.assertEqual(result["case_id"], anchor["case_id"])
        return result

    def test_variable_role_and_domain(self):
        self.check_task("variables", "binary order machine assignment", True)
        for task in ("binary variables", "continuous order machine assignment",
                     "binary order machine assignment, continuous bound for peak usage",
                     "binary order machine assignment and startup costs"):
            self.check_task("variables", task, False)
        for text in ("y_ir continuous: job i assigned to machine r",
                     "y_{i,r,t} binary: job i assigned to machine r on day t",
                     "y_{j,k} binary: job i assigned to machine r",
                     "y_{i,r} binary: truck i travels to city r"):
            self.check_task("variables", "binary order machine assignment", False, variable=text)

    def test_assignment_relation_index_and_domain(self):
        task = "Assign each order to exactly one machine."
        self.check_task("constraints", task, True)
        self.check_task("constraints", task, True,
                        variable="x_{k,i} in {0,1}: binary indicator equal to 1 if task i is assigned to station k",
                        constraint="station assignment: sum_{k=E_i}^{L_i} x_{k,i} = 1 for all i in I")
        for row in ("sum_{r in R} y_{i,r} <= 1 for all i in I",
                    "sum_{r in R} y_{i,r} >= 1 for all i in I",
                    "sum_{i in I} y_{i,r} = 1 for all r in R",
                    "sum_{r in R} y_{i,r} = 1 for all r in R",
                    "sum_{r in R} z_{i,r} = 1 for all i in I",
                    "sum_{r in R} w_r * y_{i,r} = 1 for all i in I",
                    "sum_{r in R} y_{i,r} = 1 or >= 2 for all i in I",
                    "sum_{r in R} y_{i,r} = 1 if job i is chosen",
                    "sum_{r in R} y_{i,r} = 1 for all active jobs",
                    "sum_{r in R} y_{i,r} = 1 - z_i for all i in I"):
            self.check_task("constraints", task, False, constraint=row)
        for text in ("assign each job to at most one station", "assign each job to at least one station"):
            self.check_task("constraints", text, False)
        self.check_task("constraints", "assign each job to at most one station", True,
                        constraint="sum_{r in R} y_{i,r} ≤ 1 for all i in I")
        self.check_task("constraints", task, False, variable="y_ir continuous: job i assigned to machine r")

    def test_compound_and_topic_matches_do_not_suppress_retrieval(self):
        for task in ("assignment", "capacity limit", "unique assignment",
                     "assign each job to exactly one machine unless it is delayed",
                     "assign each job to exactly one machine and track the active slots"):
            self.check_task("constraints", task, False)
        for task in ("capacity", "big-M activation", "demand coverage"):
            self.check_task("constraints", task, False, constraint=task)

    def test_objective_sense_and_terms(self):
        self.check_task("objective", "Minimize the maximum completion time.", True)
        self.check_task("objective", "maximize makespan", False)
        self.check_task("objective", "minimize makespan plus slack penalties", False)
        self.check_task("objective", "minimize makespan", False, objective="minimize makespan + delay")
        self.check_task("objective", "minimize makespan", False,
                        objective="minimize project makespan\nsecondary priority: minimize tardiness")
        self.check_task("objective", "minimize total cost", False, objective="minimize total cost")

    def test_same_field_formula_only(self):
        self.check_task("constraints", "x_i ≤ U_i y_i.", True, constraint="x_i <= U_i y_i")
        self.check_task("constraints", "x_i ≤ U_i y_i.", False, constraint="x_i >= U_i y_i")
        self.check_task("variables", "x_i ≤ U_i y_i.", False, constraint="x_i <= U_i y_i")
        self.check_task("objective", "minimize sum_i c_i x_i", True, objective="minimize sum_i c_i x_i")
        self.check_task("objective", "minimize sum_i c_i x_i", False, objective="minimize sum_i d_i x_i")

    def test_only_intact_present_anchors_count_and_inputs_are_unchanged(self):
        a, p = example()
        b, q = example(cid="other")
        anchors, parents = [a, b], {"source": p, "other": q}
        a["mathematical_model"] = a["mathematical_model"][:12]
        original = deepcopy((anchors, parents))
        task = "assign each task to exactly one station"
        self.assertEqual(coverage("constraints", task, anchors, parents)["case_id"], "other")
        self.assertEqual((anchors, parents), original)
        for missing in ([], [a], [{}], [{"case_id": "absent"}]):
            self.assertFalse(coverage("constraints", task, missing, parents)["covered"])
        self.assertFalse(coverage("sets", task, anchors, parents)["covered"])
        self.assertFalse(coverage("constraints", "", anchors, parents)["covered"])

    def test_filtered_field_cannot_cover_a_task(self):
        row = "sum_{r in R} y_{i,r} = 1 for all i in I"
        for additional in ("limits from source.csv", "extra constraints " * 100):
            self.check_task("constraints", "assign each job to exactly one machine", False,
                            constraint=row + "\n" + additional)


if __name__ == "__main__":
    unittest.main()
