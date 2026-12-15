"""Unit and end-to-end integration tests for True Additive R3-Fusion (v4_2.r3_fusion)."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from v4_2 import r3_fusion
from v4_2.data import CORPUS, RUNS, dump, read
from v4_2.r3_anchors import files, load
from v4_2.r3_branches import _branch_prompt
from v4_2.r3_compare import compare, _changes
from v4_2.r3_split import _examples
from v4_2.r3_diagnose import diagnose
from v4_2.r3_front import SEARCH_FIELDS
from v4_2.r3_fusion import FusionReferences, FusionSettings, prepare_fusion_front, run
from v4_2.r3_plus import _sha
from v4_2.retrieval import Index

QUESTION = """TARGET QUESTION:
Minimize 2 x + 3 y.
x >= 4.
x in [0, 10]. y is binary.
If y = 1 then x <= 5."""

MODEL_OK = """def build_model():
    return {
        "variables":[{"name":"x","type":"continuous","lb":0,"ub":10},
                     {"name":"y","type":"binary","lb":0,"ub":1}],
        "objective":{"sense":"min","coefficients":{"x":2,"y":3},"constant":0},
        "constraints":[{"name":"demand","coefficients":{"x":1},"sense":">=","rhs":4},
                       {"name":"cap","coefficients":{"x":1,"y":5},"sense":"<=","rhs":10}]}
"""

MODEL_BAD = MODEL_OK.replace('"rhs":4', '"rhs":3')
MODEL_INFEASIBLE = MODEL_OK.replace('"lb":0,"ub":10', '"lb":0,"ub":2')  # x <= 2 contradicts x >= 4


class ScriptedFusion:
    def __init__(self, folder, log):
        self.work = folder
        self.log = log
        self.prompts = {}

    def request(self, req):
        return self(*(m["content"] for m in req["messages"]))

    def __call__(self, system, user):
        s = self.stage
        self.log.append((self.case_id, s))
        self.prompts[(self.case_id, self.work.name, s)] = user
        if s == "rerank":
            payload = json.loads(user)
            cid = payload["candidates"][0]["case_id"]
            return {"selected": [{"case_id": cid, "reason": "structural match"}], "selection_note": "top anchor"}
        if s == "split_outline":
            return dict(
                variables="continuous production x and binary indicator y",
                objective="minimize production plus setup cost",
                constraints=["minimum demand requirement", "indicator big-M upper bound if y=1 then x<=5"],
            )
        if s == "split_variables":
            return dict(sets=[], parameters=[], variables=["x in [0, 10]", "y: binary"])
        if s == "split_objective":
            return dict(objective=["Minimize 2 x + 3 y"])
        if s in ("split_constraint_1", "split_constraint_2"):
            return dict(constraints=["x >= 4" if s.endswith("1") else "y = 1 => x <= 5"])
        if s == "joint":
            return dict(sets=[], parameters=[], variables=["x in [0, 10]", "y: binary"],
                        objective=["Minimize 2 x + 3 y"], constraints=["x >= 4", "y = 1 => x <= 5"])
        if s == "completion":
            assert "M_C2" in user
            return {"edits": []}
        if s == "generation":
            # Verify whole-case Python code AND TARGET PLAN with derived M_C2 both arrive when enabled
            return {"code": MODEL_OK if (self.case_id == "bppc8-02" and self.work.name == "NS") else MODEL_BAD}
        if s in ("audit", "recheck"):
            return {"code": "def audit_model():\n    return {'verified': True, 'issues': []}"}
        if s == "pair_audit":
            return {"code": (
                "def audit_pair():\n"
                "    if SOL_A['x'] >= 4 and SOL_B['x'] < 4:\n"
                "        return {'verdict': 'A', 'reason': 'B violates x>=4', 'issues': [{'target':'B','counterexample':'x=3'}]}\n"
                "    return {'verdict': 'B', 'reason': 'ok', 'issues': []}\n"
            )}
        if s == "diagnosis_blind":
            return {"hypotheses": [{"stage": "E5", "evidence": "rhs 3 vs 4"}]}
        if s.startswith("diagnosis_trial_"):
            return {"action": "patch", "stage": "E5", "location": "demand", "reason": "fix rhs",
                    "evidence": "x >= 4", "expected": "obj=8", "counterexample": "x=3",
                    "before": '"rhs":3', "after": '"rhs":4'}
        raise AssertionError(f"Unexpected stage: {s}")


FEEDBACK_ROW = "x <= 10"


class ScriptedFeedback(ScriptedFusion):
    """NS first returns an infeasible model, so the solver-feedback repair hook has to fire.

    The feedback then adds one plan row, which must reach both the repair prompt and its audit.
    """

    def __call__(self, system, user):
        s = self.stage
        if s not in ("generation", "solver_feedback_completion", "infeasible_repair"):
            return super().__call__(system, user)
        self.log.append((self.case_id, s))
        if s == "generation":
            return {"code": MODEL_INFEASIBLE if Path(self.work).name == "NS" else MODEL_OK}
        if s == "solver_feedback_completion":
            return {"edits": [{"op": "add", "field": "constraints", "text": FEEDBACK_ROW,
                               "evidence": "x in [0, 10]", "reason": "upper bound stated by the target domain"}]}
        return {"code": MODEL_OK}


def _stage_fixture(root: Path, benchmark: str = "miplib", ids=("bppc8-02", "decomp1")) -> Path:
    real = RUNS[benchmark]
    work = root / "work"
    inp = work / "inputs"
    for fn in ("documents.json", "tokenizer.json"):
        dst = inp / fn
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes((real / "inputs" / fn).read_bytes())
    for q in ids:
        for sub in ("rankings", "query_elements"):
            p = inp / sub / f"{q}.json"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes((real / "inputs" / sub / f"{q}.json").read_bytes())
        dump(inp / f"prompts_no_rag/{q}.json", {
            "messages": [{"role": "system", "content": "Return JSON code."},
                         {"role": "user", "content": QUESTION}]
        })
    dump(inp / "test_set.json", [{"id": q, "gold": 8.0, "reference_kind": "finite_objective"} for q in ids])
    return work


class R3FusionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = Index(fields=SEARCH_FIELDS)
        _ = cls.index.tokenizer

    def _references(self, q):
        anchors = load(RUNS["miplib"], q, None, self.index, "frozen")
        return FusionReferences(self.index, q, anchors.manifest["accepted_ids"], anchors.examples, "supplement")

    def test_second_anchor_is_actually_shown_to_the_split_model(self):
        refs = self._references("ab51-40-100")
        cid = refs.accepted_ids[1]
        obj = self.index.parents[cid]["five_elements"]["objective"]
        given = refs.fetch("O1", "objective", obj if isinstance(obj, str) else obj[0])
        self.assertEqual(refs.rows[-1]["coverage"]["case_id"], cid)
        self.assertEqual(_examples(given, "objective")[0]["case_id"], cid)
        self.assertFalse(refs.local_used)

    def test_uncovered_mechanism_supplement_skips_covered_and_adds_uncovered(self):
        refs = self._references("bppc8-02")
        task = "assign each order to exactly one machine"
        covered = refs.fetch("C1", "constraints", task)
        self.assertTrue(refs.rows[-1]["coverage"]["covered"])
        self.assertEqual(_examples(covered, "constraints")[0]["case_id"], refs.rows[-1]["coverage"]["case_id"])
        self.assertFalse(refs.local_used)
        given = refs.fetch("C2", "constraints", task + " unless delayed")
        self.assertFalse(refs.rows[-1]["coverage"]["covered"])
        self.assertEqual(len(refs.local_used), 1)
        self.assertNotIn(refs.local_used[0]["case_id"], refs.accepted_ids)
        self.assertEqual(_examples(given, "constraints")[-1]["source"], "local")

    def test_historical_baseline_prompts_match_both_archives_for_all_194(self):
        work = RUNS["miplib"]
        cfg = FusionSettings(planning="off", local_rag="off", completion="off", anchors="frozen")
        self.assertEqual(cfg.budget, "per_solve")
        ids = sorted(p.stem for p in (work / "inputs/prompts_no_rag").glob("*.json"))
        self.assertEqual(len(ids), 194)
        with TemporaryDirectory() as tmp:
            for q in ids:
                with self.subTest(case=q):
                    actual, _, synthesis = prepare_fusion_front(
                        work, q, Path(tmp) / q, cfg, self.index, self.fail, None, {})
                    _, _, ns, r2 = files(work, q, "frozen")
                    for branch, reference in (("NS", ns), ("R2", r2)):
                        messages = _branch_prompt(actual[branch], branch)["messages"]
                        self.assertEqual(messages, read(reference)["messages"])
                    self.assertEqual(synthesis["messages"], read(r2)["messages"])

    def test_invalid_empty_baseline_fails_before_setup(self):
        with self.assertRaisesRegex(ValueError, "whole_rag"):
            FusionSettings(whole_rag="off", planning="off", local_rag="off", completion="off").validate()

    def test_net_zero_does_not_hide_different_answers(self):
        self.assertEqual(_changes({"one", "same"}, {"two", "same"}),
                         {"gained": ["two"], "lost": ["one"], "net": 0})

    def test_exact_reduction_to_original_r3_when_planning_off(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = _stage_fixture(root)
            events = []
            from v4_2.orig_r3 import _load_v3_rerank
            v3_rerank, docs = _load_v3_rerank(work)
            cfg = FusionSettings(whole_rag="on", planning="off", local_rag="off", completion="off")
            fused, pure, pair_req = prepare_fusion_front(
                work, "bppc8-02", root / "case", cfg, self.index,
                lambda stage: ScriptedFusion(root / stage, events), v3_rerank, docs
            )
            self.assertEqual(fused, pure)
            self.assertEqual(pair_req, pure["R2"])
            self.assertEqual([stage for _, stage in events], ["rerank"])
            self.assertIn('"code":', fused["NS"]["messages"][1]["content"])
            self.assertIn('"mathematical_model":', fused["NS"]["messages"][1]["content"])
            self.assertIn('"modeling_pitfalls":', fused["R2"]["messages"][1]["content"])
            self.assertNotIn("TARGET PLAN", fused["NS"]["messages"][1]["content"])
            self.assertNotIn("TARGET PLAN", fused["R2"]["messages"][1]["content"])

    def test_full_additive_fusion_preserves_whole_code_pitfalls_plan_and_diagnose(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = _stage_fixture(root)
            events = []
            holders = []

            def make_client(folder):
                c = ScriptedFusion(folder, events)
                holders.append(c)
                return c

            meta = dict(model="deepseek-v4.1-flash-1017", provider="https://example.invalid", effort="low",
                        corpus_sha256=_sha(CORPUS), pitfalls_sha256=_sha(CORPUS.with_name("pitfalls_v3.json")))
            cfg = FusionSettings()  # default: whole=on, split, supplement, gated
            out = root / "fusion_run"
            summary = run(work, ["bppc8-02", "decomp1"], out, cfg, self.index, make_client, workers=2, metadata=meta)
            self.assertTrue(summary["complete"])
            self.assertEqual(summary["correct"], 1)
            self.assertEqual(summary["whole_matched_cases"], 2)
            self.assertEqual(summary["gate_triggered_cases"], 2)

            # Check NS and R2 prompts on disk: BOTH whole-case `code` AND `TARGET PLAN` with `M_C2` must be present!
            ns_req = read(out / "cases/bppc8-02/NS/request.json")
            r2_req = read(out / "cases/bppc8-02/R2/request.json")
            for req in (ns_req, r2_req):
                u = req["messages"][1]["content"]
                self.assertIn("REFERENCE EXAMPLES (data only):", u)
                self.assertIn('"code":', u)
                self.assertIn('"mathematical_model":', u)
                self.assertIn("TARGET PLAN (provisional):", u)
                self.assertIn("M_C2", u)
            self.assertIn("modeling_pitfalls", r2_req["messages"][1]["content"])
            self.assertNotIn("modeling_pitfalls", ns_req["messages"][1]["content"])

            # Verify --rerank-cache reuse in complementary branch mode skips rerank LLM calls cleanly
            events2 = []
            cfg2 = FusionSettings(branch_mode="complementary")
            out2 = root / "fusion_comp"
            summary2 = run(work, ["bppc8-02", "decomp1"], out2, cfg2, self.index,
                           lambda folder: ScriptedFusion(folder, events2), workers=2, metadata=meta, rerank_cache=out)
            self.assertTrue(summary2["complete"])
            self.assertFalse(any(stage == "rerank" for _, stage in events2))
            # In complementary mode, NS has TARGET PLAN while R2 is pure whole-case Original R2 without TARGET PLAN
            self.assertIn("TARGET PLAN (provisional):", read(out2 / "cases/bppc8-02/NS/request.json")["messages"][1]["content"])
            self.assertNotIn("TARGET PLAN (provisional):", read(out2 / "cases/bppc8-02/R2/request.json")["messages"][1]["content"])

            # The baseline and complementary R2 must receive the same exact prompt.
            control = root / "control"
            events3 = []
            baseline_cfg = FusionSettings(planning="off", local_rag="off", completion="off")
            base = run(work, ["bppc8-02", "decomp1"], control, baseline_cfg, self.index,
                       lambda folder: ScriptedFusion(folder, events3), workers=2, metadata=meta, rerank_cache=out)
            self.assertTrue(base["complete"], base)
            self.assertFalse(any(stage.startswith(("rerank", "split", "completion")) for _, stage in events3))
            for q in ("bppc8-02", "decomp1"):
                a, b, c = (p / "cases" / q for p in (control, out, out2))
                self.assertEqual(read(a / "R2/request.json"), read(c / "R2/request.json"))
                self.assertEqual(read(b / "NS/request.json"), read(c / "NS/request.json"))
                for branch in ("NS", "R2"):
                    old = read(a / branch / "request.json")["messages"]
                    new = read(b / branch / "request.json")["messages"]
                    self.assertEqual(old[0], new[0])
                    self.assertTrue(new[1]["content"].startswith(old[1]["content"]))
                    for folder in (a, b, c):
                        self.assertEqual(read(folder / branch / "result.json")["budget_mode"], "per_solve")

            paired = compare(control, out, out2)
            self.assertEqual(paired["correct"], {"A": 1, "B": 1, "C": 1})
            self.assertEqual(paired["different_ns_prompts_B_C"], [])
            self.assertEqual(paired["C_vs_A"]["lost"], [])
            with self.assertRaises(ValueError):
                compare(control, out2, out)

            # Verify post-run offline error diagnosis works natively on fusion_run
            diag = diagnose(out, root / "fusion_diag", work=work,
                            client_factory=lambda folder: ScriptedFusion(folder, events), trials=1, solver_limit=30)
            self.assertEqual(diag["outcomes"], {"reference_match_needs_review": 1})

            def reject_cache(meta_override):
                return run(work, ["bppc8-02", "decomp1"], root / "reject", cfg2, self.index,
                           self.fail, metadata=meta_override, rerank_cache=out)

            with self.assertRaisesRegex(ValueError, "model mismatch"):
                reject_cache(dict(meta, provider="another provider"))
            dump(out / "cases/decomp1/reranked.json", {})
            with self.assertRaisesRegex(ValueError, "modified rerank"):
                reject_cache(meta)
            self.assertFalse((root / "reject").exists())

    def _run_with_infeasible_ns(self, root, cfg, name):
        """Run one scripted case whose NS model is infeasible first, then repaired after solver feedback."""
        work = _stage_fixture(root)
        events, clients = [], []

        def make_client(folder):
            clients.append(ScriptedFeedback(folder, events))
            return clients[-1]

        meta = dict(model="deepseek-v4.1-flash-1017", provider="https://example.invalid", effort="low",
                    corpus_sha256=_sha(CORPUS), pitfalls_sha256=_sha(CORPUS.with_name("pitfalls_v3.json")))
        out = (root / name).resolve()
        summary = run(work, ["bppc8-02"], out, cfg, self.index, make_client, metadata=meta)
        self.assertTrue(summary["complete"], summary)
        self.assertEqual(summary["correct"], 1)
        case = out / "cases/bppc8-02"
        self.assertIn(("bppc8-02", "solver_feedback_completion"), events)
        self.assertEqual(read(case / "NS/result.json")["branch_state"], "infeasible_repaired_verified")
        self.assertTrue(read(case / "NS/plan_post_feedback.json")["edited"])
        prompts = {}
        for c in clients:
            prompts.update(c.prompts)
        return case, [Path(c.work).resolve() for c in clients], prompts

    def test_v3_preset_solver_feedback_repair_end_to_end(self):
        with TemporaryDirectory() as tmp:
            cfg = FusionSettings(planning="anchor_split", local_rag="targeted", completion="feedback",
                                 branch_mode="complementary", selection="fusion")
            case, folders, prompts = self._run_with_infeasible_ns(Path(tmp), cfg, "v3_run")

            # The hook once received `make_client` and wrote its cache to <cwd>/NS_feedback.
            # Every model client, including the solver-feedback one, must live under this case folder.
            self.assertIn(case / "NS_feedback", folders)
            self.assertEqual([str(f) for f in folders if case not in f.parents], [])

            # The repair prompt and the audit of the repaired code must both see the revised plan.
            repair = read(case / "NS/infeasible_repair_request.json")
            self.assertEqual(set(repair), {"messages"})
            self.assertIn(f'"text":"{FEEDBACK_ROW}"', repair["messages"][1]["content"])
            self.assertNotIn(FEEDBACK_ROW, read(case / "NS/request.json")["messages"][1]["content"])
            self.assertIn(FEEDBACK_ROW, prompts[("bppc8-02", "NS", "audit")])

            # The revised plan and the prompt built from it are frozen with the other candidate files.
            frozen = read(case / "frozen.json")
            self.assertIn("NS/plan_post_feedback.json", frozen)
            self.assertIn("NS/infeasible_repair_request.json", frozen)

    def test_feedback_repair_keeps_the_question_when_whole_rag_is_off(self):
        """Without whole cases the question follows the plan, and replacing the plan once dropped it."""
        with TemporaryDirectory() as tmp:
            cfg = FusionSettings(whole_rag="off", planning="split", local_rag="only", completion="feedback")
            case, _, _ = self._run_with_infeasible_ns(Path(tmp), cfg, "whole_off")
            original = read(case / "NS/request.json")["messages"][1]["content"]
            repair = read(case / "NS/infeasible_repair_request.json")["messages"][1]["content"]
            self.assertTrue(original.endswith(QUESTION))
            self.assertIn(f'"text":"{FEEDBACK_ROW}"', repair)
            self.assertIn(QUESTION, repair)

    def test_v3_preset_runs_on_another_benchmark(self):
        """Ranking files outside MIPLIB-NL carry no channel weights, which once stopped every case."""
        q = "logior-prob_002"
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = _stage_fixture(root, "logior", (q,))
            cfg = FusionSettings(planning="anchor_split", local_rag="targeted", completion="feedback",
                                 branch_mode="complementary", selection="fusion")
            meta = dict(model="deepseek-v4.1-flash-1017", provider="https://example.invalid", effort="low",
                        corpus_sha256=_sha(CORPUS), pitfalls_sha256=_sha(CORPUS.with_name("pitfalls_v3.json")))
            summary = run(work, [q], root / "run", cfg, self.index,
                          lambda folder: ScriptedFusion(folder, []), metadata=meta)
            self.assertTrue(summary["complete"], summary)
            self.assertEqual(summary["whole_matched_cases"], 1)

    def test_command_line_runs_the_named_benchmark(self):
        """The runner once always used MIPLIB-NL, whatever the caller wanted to evaluate."""
        with TemporaryDirectory() as tmp:
            key = Path(tmp) / "key.txt"
            key.write_text("unused", encoding="utf-8")
            argv = ["--out", str(Path(tmp) / "run"), "--key-file", str(key), "--preset", "v3"]
            for flag, name in (([], "miplib"), (["--benchmark", "logior"], "logior")):
                with patch.object(r3_fusion, "run", return_value={"complete": True}) as fake, \
                        redirect_stdout(io.StringIO()):
                    self.assertEqual(r3_fusion.main(argv + flag), 0)
                work, ids = fake.call_args.args[:2]
                self.assertEqual(work, RUNS[name])
                self.assertEqual(ids, sorted(p.stem for p in (work / "inputs/prompts_no_rag").glob("*.json")))
            # Frozen anchors replay selections that were archived for MIPLIB-NL only.
            with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
                r3_fusion.main(argv + ["--benchmark", "logior", "--anchors", "frozen"])


if __name__ == "__main__":
    unittest.main()
