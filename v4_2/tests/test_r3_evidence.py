"""Offline checks for the evidence gate. No model calls, solver runs or file access."""
import json
import unittest

from v4_2.r3_evidence import collect_evidence, verify_evidence


def candidate(obj, **values):
    return {"gold": 7123, "correct": False, "status": "objective_mismatch",
            "solver": {"optimal": True, "vector_valid": True, "solver_status": 0,
                       "objective": obj, "solution": values, "solver": "SciPy/HiGHS"}}


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.old = candidate(17, x=5.5, y=-1)
        self.new = candidate(18, x=3, y=1)

    def test_linear_violation_and_replay(self):
        problem = "Minimize resource use. Subject to: 2*x - 3*y <= 12."
        result = collect_evidence(None, problem, self.old, self.new)
        self.assertTrue(result["verified"])
        self.assertEqual(result["incumbent"]["lhs"], 14.0)
        self.assertEqual(result["challenger"]["lhs"], 3.0)
        self.assertEqual(result["incumbent"]["violation"], 2.0)
        self.assertEqual(result, verify_evidence(problem, self.old, self.new, result["witness"]))
        self.assertFalse(verify_evidence(problem, self.old, self.new, {"quote": "x <= 3."})["verified"])
        self.assertFalse(verify_evidence(problem, self.new, self.old, result["witness"])["verified"])

    def test_explicit_domain_direction_and_equality(self):
        for text in ("x must be an integer.", "y is binary.", "y must be at least 1.",
                     "x cannot exceed 3.", "x + y = 4", "y ≥ 0.", "-x + y >= -2.5"):
            with self.subTest(text=text):
                self.assertTrue(collect_evidence(None, text, self.old, self.new)["verified"])
        self.assertFalse(collect_evidence(None, "x >= 4", self.old, self.new)["verified"])
        self.assertFalse(collect_evidence(None, "x + y <= 5.", self.old, self.new)["verified"])

    def test_recompute_objective_with_sign(self):
        ok = collect_evidence(None, "Maximize 5*x+3*y.", self.old, self.new)
        self.assertTrue(ok["verified"])
        self.assertEqual(ok["incumbent"]["lhs"], 24.5)
        self.assertFalse(collect_evidence(None, "Maximize -5*x-3*y.", self.old, self.new)["verified"])

    def test_reject_unverified_claims_and_missing_vectors(self):
        for quote in ("If deployed, x <= 3.", "We no longer require x <= 3.",
                      "x <= 3 or y = 0.", "x*y <= 4.", "x <= 3.5 * z.",
                      "x_0 <= 4.", "__import__('os')", "x <= 5.49999999"):
            with self.subTest(quote=quote):
                self.assertFalse(collect_evidence(None, quote, self.old, self.new)["verified"])
        for override in ({"solution": {}}, {"optimal": False}, {"solver_status": 2},
                         {"vector_valid": False}, {"objective": float("inf")},
                         {"solution": {"x": float("nan")}}):
            old = self.old["solver"] | override
            self.assertFalse(collect_evidence(None, "x <= 3", old, self.new)["verified"])
        # One row contradicts old, but another contradicts new.
        res = collect_evidence(None, "x <= 4. y <= 0.", self.old, self.new)
        self.assertEqual(res["reason"], "challenger_violates_requirement")

    def test_objective_agreement_is_separate_from_evidence(self):
        self.old["solver"]["objective"] = 18.0001
        result = collect_evidence(None, "x <= 3", self.old, self.new)
        self.assertFalse(result["verified"])
        self.assertEqual(result["reason"], "objective_agreement_only")

    def test_matching_variable_names_only(self):
        a, b = candidate(5, **{"x[1,2]": 5}), candidate(3, **{"x[1,2]": 3})
        self.assertTrue(collect_evidence(None, "x[1,2] <= 4.", a, b)["verified"])
        self.assertFalse(collect_evidence(None, "x[1,2] <= 4.", a, candidate(3, x_1_2=3))["verified"])

    def test_public_bounds_use_declared_columns(self):
        files = {"D": {"path": "data/limits.csv", "description": "Variable lower bound and upper bound."}}
        problem = "Available input files (paths relative to working directory):\n" + json.dumps(files)
        reads = []

        def read_csv(path):
            reads.append(path)
            return [{"Variable_ID": "x", "LowerBound": "2", "UpperBound": "5"}]

        result = collect_evidence(None, problem, self.old, self.new, read_csv=read_csv)
        self.assertTrue(result["verified"])
        self.assertEqual(result["witness"]["column"], "UpperBound")
        blocked = collect_evidence(None, problem.replace("data/", "../"), self.old, self.new, read_csv=read_csv)
        self.assertFalse(blocked["verified"])
        self.assertEqual(reads, ["data/limits.csv"])
        self.assertFalse(verify_evidence(problem, self.old, self.new, result["witness"])["verified"])

    def test_review_sees_no_grading_fields_and_can_only_veto(self):
        prompts = []

        def ask(_system, prompt):
            prompts.append(prompt)
            return {"witness_id": 0}

        self.assertFalse(collect_evidence(ask, "Just choose x.", self.old, self.new)["verified"])
        self.assertEqual(prompts, [])
        self.assertTrue(collect_evidence(ask, "x <= 3", self.old, self.new)["verified"])
        self.assertNotIn("correct", prompts[0])
        self.assertNotIn("gold", prompts[0])
        self.assertNotIn("objective_mismatch", prompts[0])
        for reply in ({"witness_id": False}, {"witness_id": None}, {"witness_id": -1},
                      {"witness_id": 0, "code": "bad"}, {"verified": True}):
            self.assertFalse(collect_evidence(lambda _s, _u: reply, "x <= 3", self.old, self.new)["verified"])

        def offline(*args):
            raise ConnectionError("offline")

        self.assertFalse(collect_evidence(offline, "x <= 3", self.old, self.new)["verified"])


if __name__ == "__main__":
    unittest.main()
