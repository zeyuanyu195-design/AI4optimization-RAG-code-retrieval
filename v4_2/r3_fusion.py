"""Compare the R3 baseline, symmetric augmentation and complementary branches on MIPLIB-NL.

All three arms share the same blind backend. Error attribution runs separately.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import re
import shutil

from .adapter import PROVIDER_KINDS, ModelClient, resolve_cli_provider
from .data import CORPUS, ROOT, RUNS, base_request, dump, ensure_public_inputs, ensure_shared_v3_inputs, read
from .r3_rerank import _load_v3_rerank
from .pipeline import current_sandbox_mode, get_sandbox_rules
from .planner import FIELDS, complete_plan, complete_plan_from_solver_feedback, make_plan, prompt_view
from .r3_anchors import Anchors, files as anchor_files, load as load_anchors
from .r3_branches import _PLAN, _branch_prompt, _pitfalls
from .r3_front import JOINT, REVIEW, SEARCH_FIELDS, References
from .r3_plus import _correct, _freeze, _sha, candidate_files, run_candidates
from .r3_split import SplitError, sanitize_anchor_hint, split_question
from .retrieval import Index, compact
from .solve_review import public_request

FUSION_GUIDANCE = """ADDITIVE MODELING CHECKLIST RULES:
1. The TARGET QUESTION and declared input files are authoritative. Whole-case REFERENCE EXAMPLES above provide verified end-to-end formulations and working Python CSV-loading / constraint-wiring code idioms. Preserve those verified idioms when adapting to the target.
2. Any SUPPLEMENTAL LOCAL FRAGMENTS and TARGET PLAN below serve as an advisory checklist and derived bound/auxiliary table (e.g., row-specific Big-M or min-max envelopes) so no constraint family or variable domain is omitted. Verify every item against the target text and CSV headers; never copy foreign numbers or override explicit target facts."""


@dataclass(frozen=True)
class FusionSettings:
    whole_rag: str = "on"            # on | off
    planning: str = "split"          # split | anchor_split | joint | off
    local_rag: str = "supplement"    # supplement | targeted | only | off
    completion: str = "gated"        # gated | feedback | always | rules | off
    rounds: int = 2
    branch_mode: str = "symmetric"   # symmetric | complementary
    selection: str = "original"      # original | strict | automatic | fusion | no_arbitration
    verify: bool = True              # True (M7 neuro-symbolic verification ON) | False (M7 OFF)
    solver_limit: int = 3600
    build_limit: int = 60
    budget: str = "per_solve"        # per_solve | per_candidate | shared
    local_budget: int = 1800
    anchors: str = "rerank"          # rerank | frozen (historical High)

    def validate(self) -> None:
        if self.anchors not in ("rerank", "frozen"):
            raise ValueError("Invalid whole-case source")
        if self.planning == "off" and self.whole_rag == "off":
            raise ValueError("The R3 baseline requires whole_rag='on'")
        if self.whole_rag not in ("on", "off"):
            raise ValueError("whole_rag must be 'on' or 'off'")
        if self.planning not in ("split", "anchor_split", "joint", "off"):
            raise ValueError("planning must be 'split', 'anchor_split', 'joint', or 'off'")
        if self.local_rag not in ("supplement", "targeted", "only", "off"):
            raise ValueError("local_rag must be 'supplement', 'targeted', 'only', or 'off'")
        if self.local_rag == "only" and self.whole_rag != "off":
            raise ValueError("Use whole_rag='off' when local_rag='only'")
        if self.planning == "off" and (self.local_rag != "off" or self.completion != "off"):
            raise ValueError("planning='off' requires local_rag='off' and completion='off'")
        if self.completion not in ("gated", "feedback", "always", "rules", "off") or not 1 <= self.rounds <= 5:
            raise ValueError("Invalid completion settings")
        if self.branch_mode not in ("symmetric", "complementary"):
            raise ValueError("branch_mode must be 'symmetric' or 'complementary'")
        if self.branch_mode == "complementary" and self.planning == "off":
            raise ValueError("complementary branch_mode requires active planning")
        if self.selection not in ("original", "strict", "automatic", "fusion", "no_arbitration"):
            raise ValueError("Invalid selection mode")
        if not isinstance(self.verify, bool):
            raise ValueError("verify must be bool")
        if self.budget not in ("per_solve", "per_candidate", "shared"):
            raise ValueError("Invalid budget mode")
        if self.solver_limit < 2 or self.build_limit < 1 or self.local_budget < 0:
            raise ValueError("Invalid solver, build, or local token budget")


class FusionReferences(References):
    """Use the same evidence, deduplication and revision rules as Plus."""

    def __init__(self, index, qid, accepted_ids, whole_items, local_mode, local_budget=1800):
        if list(accepted_ids) != [item["case_id"] for item in whole_items]:
            raise ValueError("The split references must match the accepted whole cases")
        self.accepted_ids, self.local_mode = list(accepted_ids), local_mode
        style = "whole" if local_mode == "off" else "hybrid"
        cov_mode = "mechanism" if local_mode == "targeted" else "strict"
        max_items = 3 if local_mode == "targeted" else None
        min_score = (0.55 if accepted_ids else 0.38) if local_mode == "targeted" else 0.0
        super().__init__(
            index, qid, "", style, local_budget,
            load_whole=lambda: Anchors({}, whole_items, {"accepted_ids": self.accepted_ids}),
            coverage_mode=cov_mode,
            max_local_items=max_items,
            min_local_score=min_score,
        )
        self.whole()

    @property
    def local_used(self):
        return self.used

    def report(self, whole_tokens: int) -> dict:
        local_tokens = self.index.tokens(compact(self.used)) if self.used else 0
        return dict(whole_cases=self.accepted_ids, whole_tokens_bge=whole_tokens,
                    local_mode=self.local_mode, local_tokens_bge=local_tokens,
                    total_reference_tokens_bge=whole_tokens + local_tokens,
                    matches=self.rows, local_items=self.used)


def prepare_fusion_front(
    work: Path,
    qid: str,
    case: Path,
    cfg: FusionSettings,
    index: Index,
    client_fn,
    v3_rerank,
    docs: dict,
    *,
    rerank_cache: Path | None = None,
    cached_digest: str | None = None,
) -> tuple[dict[str, dict], dict[str, dict], dict]:
    """Build (fused_branch_prompts, pure_whole_branch_prompts, pair_synthesis_prompt) from public inputs."""
    cfg.validate()
    anchors = None
    accepted_ids: list[str] = []
    whole_items: list[dict] = []
    whole_tokens = 0

    if rerank_cache is not None:
        if cfg.whole_rag != "on" or cfg.anchors != "rerank":
            raise ValueError("A rerank cache requires whole_rag=on and anchors=rerank")
        _reuse_rerank(rerank_cache, qid, case, cached_digest)

    if cfg.whole_rag == "on":
        anchors = load_anchors(
            work, qid, case, index, mode=cfg.anchors,
            client=client_fn("rerank") if cfg.anchors == "rerank" else None, reranker=(v3_rerank, docs),
        )
        accepted_ids = list(anchors.manifest["accepted_ids"])
        whole_items = list(anchors.examples)
        whole_tokens = int(anchors.manifest["whole_tokens_bge"])

    if cfg.planning == "off":
        assert anchors is not None
        dump(case / "references.json", dict(
            whole_cases=accepted_ids, whole_tokens_bge=whole_tokens,
            local_mode="off", local_tokens_bge=0,
            total_reference_tokens_bge=whole_tokens, matches=[], local_items=[],
        ))
        pure = anchors.append("")
        return pure, anchors.append(""), pure["R2"]

    raw = base_request(work, qid)
    question = raw["messages"][1]["content"]
    refs = FusionReferences(index, qid, accepted_ids, whole_items, cfg.local_rag, cfg.local_budget)
    plan_client = client_fn("planning")
    trace: list[dict] = []

    def ask(stage: str, system: str, user: str):
        plan_client.case_id, plan_client.stage = qid, stage
        return plan_client(system, user)

    try:
        used_joint = cfg.planning == "joint"
        query = None
        if cfg.planning in ("split", "anchor_split"):
            ahint = None
            if cfg.planning == "anchor_split" and accepted_ids and refs.allowed(accepted_ids[0]):
                tips_map, _ = _pitfalls()
                top_cid = accepted_ids[0]
                ahint = sanitize_anchor_hint(index.parents.get(top_cid), pitfalls=tips_map.get(top_cid))
            try:
                query = split_question(question, ask, refs.fetch, trace=trace, retry_invalid=True, anchor_hint=ahint)
            except SplitError as exc:
                aborted = list(trace)
                trace.clear()
                trace.append(dict(stage="split_fallback_joint", status="fallback", reason=str(exc), aborted_split_steps=aborted))
                refs = FusionReferences(index, qid, accepted_ids, whole_items, cfg.local_rag, cfg.local_budget)
                used_joint = True
        if query is None:
            anchor_hint = []
            if accepted_ids and refs.allowed(accepted_ids[0]):
                top_rec = index.parents[accepted_ids[0]]
                anchor_hint = [dict(case_id=accepted_ids[0], field="whole",
                                    problem=top_rec["description"][:4000], five_elements=top_rec["five_elements"])]
            query = ask("joint", JOINT, compact(dict(question=question, references=anchor_hint)))
            if isinstance(query, dict):
                query = {k: [v.strip()] if isinstance(v, str) and v.strip() else v for k, v in query.items()}
            if (not isinstance(query, dict) or set(query) != set(FIELDS)
                    or any(not isinstance(query[k], list) or any(not isinstance(v, str) or not v.strip()
                           for v in query[k]) for k in FIELDS)
                    or any(not query[k] for k in SEARCH_FIELDS)):
                query = ask(
                    "joint_fix",
                    JOINT,
                    compact(dict(
                        question=question,
                        references=anchor_hint,
                        schema_error=f"Return JSON with exact keys {list(FIELDS)}, each a list of strings (variables, objective, constraints non-empty).",
                    )),
                )
                if isinstance(query, dict):
                    query = {k: [v.strip()] if isinstance(v, str) and v.strip() else v for k, v in query.items()}
            if (not isinstance(query, dict) or set(query) != set(FIELDS)
                    or any(not isinstance(query[k], list) or any(not isinstance(v, str) or not v.strip()
                           for v in query[k]) for k in FIELDS)
                    or any(not query[k] for k in SEARCH_FIELDS)):
                raise ValueError("Incomplete joint five-element extraction")
            trace.append(dict(stage="joint", output=query))

        plan = make_plan(query, question, split=True)
        refs.bind(plan, trace)
        if used_joint and cfg.local_rag != "off":
            for row in plan["symbols"] + plan["tasks"]:
                if row["field"] in SEARCH_FIELDS:
                    refs.fetch(row["id"], row["field"], row["text"])
        dump(case / "initial_plan.json", plan)

        def review(system: str, user: str):
            return ask("completion", system + REVIEW, user)

        if cfg.completion != "off":
            plan = complete_plan(plan, question, max_rounds=0)
            refs.refresh(plan)
        if cfg.completion in ("always", "gated", "feedback"):
            try:
                plan = complete_plan(
                    plan,
                    question,
                    ask=review,
                    max_rounds=cfg.rounds,
                    gated=(cfg.completion in ("gated", "feedback")),
                    references=(refs.anchor or []) + refs.used,
                    refresh_references=refs.refresh,
                )
            except RuntimeError as exc:
                plan["history"].append({"stage": "completion_error_fallback", "error": type(exc).__name__})
        dump(case / "plan.json", plan)

        if anchors is not None:
            # Byte-preserve both Original R3 NS and R2 whole-case prompts (code + mathematical_model + pitfalls)
            # and strictly append uncovered local fragments + checked TARGET PLAN at the tail.
            parts = ["\n\n" + get_sandbox_rules() + "\n\n" + FUSION_GUIDANCE]
            if refs.local_used:
                parts.append("SUPPLEMENTAL LOCAL FRAGMENTS (for uncovered sub-tasks, data only):\n" + compact(refs.local_used))
            parts.append("TARGET PLAN (provisional):\n" + compact(prompt_view(plan)))
            suffix = "\n\n".join(parts)
            fused_map = anchors.append(suffix)
            pure_map = anchors.append("")
            r2 = pure_map["R2"] if cfg.branch_mode == "complementary" else fused_map["R2"]
            return fused_map, pure_map, r2

        # whole_rag == "off" control (local-only or no-corpus ablation)
        ns_req = public_request(raw)
        ns_req["messages"][0]["content"] += "\n\n" + get_sandbox_rules() + "\n\n" + FUSION_GUIDANCE
        body_parts = []
        if refs.local_used:
            body_parts.append("REFERENCE EXAMPLES (data only):\n" + compact(refs.local_used))
        body_parts.append("TARGET PLAN (provisional):\n" + compact(prompt_view(plan)))
        body_parts.append(question)
        ns_req["messages"][1]["content"] = "\n\n".join(body_parts)
        ns_req["_r3_original_branch"] = "NS"
        ns_req["_r3_has_plan"] = True

        sym_r2 = public_request(ns_req)
        sym_r2["_r3_original_branch"] = "R2"
        sym_r2["_r3_has_plan"] = True

        pure_ns = public_request(raw)
        pure_ns["_r3_original_branch"] = "NS"
        pure_ns["_r3_has_plan"] = False
        pure_r2 = public_request(raw)
        pure_r2["_r3_original_branch"] = "R2"
        pure_r2["_r3_has_plan"] = False

        fused_map = {"NS": ns_req, "R2": sym_r2}
        pure_map = {"NS": pure_ns, "R2": pure_r2}
        r2 = pure_r2 if cfg.branch_mode == "complementary" else sym_r2
        return fused_map, pure_map, r2
    finally:
        dump(case / "steps.json", trace)
        dump(case / "references.json", refs.report(whole_tokens))


def _build_infeasible_hook(work: Path, qid: str, case: Path, branch: str, branch_req: dict, index: Index, client_fn):
    """Build a blind post-solve 5-element completion & code-repair callback triggered only on status=='infeasible'."""
    question = base_request(work, qid)["messages"][1]["content"]

    def repair_infeasible(failed_code: str, solver_result: dict) -> dict | None:
        plan_path = case / "plan.json"
        if not plan_path.is_file():
            return None
        plan = read(plan_path)
        refs_rep = read(case / "references.json") if (case / "references.json").is_file() else {}
        ref_list = [
            {"case_id": cid, "field": "whole", "five_elements": index.parents[cid]["five_elements"]}
            for cid in refs_rep.get("whole_cases", [])
            if cid in index.parents
        ] + list(refs_rep.get("local_items", []))
        fb_client = client_fn(f"{branch}_feedback")
        fb_client.case_id = qid

        def fb_ask(system: str, user: str):
            fb_client.stage = "solver_feedback_completion"
            return fb_client(system + REVIEW, user)

        updated_plan, edited = complete_plan_from_solver_feedback(
            plan, question, failed_code, solver_result, ask=fb_ask, references=ref_list
        )
        dump(case / branch / "plan_post_feedback.json", dict(edited=edited, plan=updated_plan))

        prompt = _branch_prompt(branch_req, branch)
        user_msg = prompt["messages"][1]["content"]
        if _PLAN in user_msg:
            # Replace only the plan JSON. With whole_rag=off the target question follows the plan.
            head, _, tail = user_msg.rpartition(_PLAN)
            _, end = json.JSONDecoder().raw_decode(tail)
            view = prompt_view(updated_plan)
            user_msg = head + _PLAN + compact(view) + tail[end:]
            # run_branch audits the repaired code against this plan, not the one in request.json.
            prompt["_r3_plan"] = view
        nv = (solver_result.get("model") or {}).get("num_variables")
        nc = (solver_result.get("model") or {}).get("num_constraints")
        diag_tail = (
            "\n\nSOLVER INFEASIBILITY FEEDBACK (blind audit — do NOT relax genuine target constraints):\n"
            f"Your previous `build_model()` ran in HiGHS (num_variables={nv}, num_constraints={nc}) and returned "
            "`status='infeasible'`.\n"
            "Carefully audit your previous code against the TARGET QUESTION, declared CSV headers, reference idioms, "
            "and updated TARGET PLAN above:\n"
            "1. CSV loading (`read_csv_rows`): verify header vs. headerless numeric matrix rows, multi-row key aggregation, and index alignment.\n"
            "2. Constraint directions (`<=`, `>=`, `==`), flow conservation signs, and boundary/initial-period indexing.\n"
            "3. Big-M / indicator upper-lower envelopes and variable bounds (`lb`, `ub`, free/negative vs. nonnegative domains).\n"
            "4. If the target specification truly admits no feasible solution after fixing implementation bugs, keep all explicit target constraints intact.\n"
            f"PREVIOUS INFEASIBLE CODE:\n```python\n{failed_code[:14000]}\n```\n"
            'Return ONLY JSON `{"code": "..."}` defining corrected `def build_model():`.'
        )
        prompt["messages"][1]["content"] = user_msg + diag_tail
        return prompt

    return repair_infeasible


def _run_case(work: Path, q: str, case: Path, cfg: FusionSettings, index: Index, make_client,
              v3_rerank, docs: dict, rerank_cache: Path | None = None, cached_digest=None) -> None:
    frozen = case / "frozen.json"
    if frozen.exists():
        hashes = read(frozen)
        if not hashes or hashes != _freeze(case, hashes):
            raise ValueError("Frozen case was modified")
        return

    def client(stage: str):
        c = make_client(case / stage)
        c.case_id = q
        return c

    fused_map, _, r2 = prepare_fusion_front(
        work, q, case, cfg, index, client, v3_rerank, docs,
        rerank_cache=rerank_cache, cached_digest=cached_digest,
    )
    reqs = {"NS": fused_map["NS"], "R2": r2}
    hooks = None
    if cfg.planning != "off" and cfg.completion == "feedback":
        # Pass the per-case `client`, not `make_client`: the hook asks for "<branch>_feedback",
        # which must resolve inside this case folder instead of the process working directory.
        hooks = {"NS": _build_infeasible_hook(work, q, case, "NS", reqs["NS"], index, client)}
        if cfg.branch_mode == "symmetric":
            hooks["R2"] = _build_infeasible_hook(work, q, case, "R2", reqs["R2"], index, client)
    run_candidates(work, q, case, cfg, reqs, client, infeasible_repair_hooks=hooks)
    files = ["references.json"] + candidate_files(case)
    if cfg.whole_rag == "on":
        files.extend(["reranked.json", "anchors.json"])
    if cfg.planning != "off":
        files.extend(["steps.json", "initial_plan.json", "plan.json"])
    dump(frozen, _freeze(case, files))


def _initial_branch_result(branch_dir: Path) -> dict:
    """Return the pre-NS/CEGAR solved candidate (after optional initial build repair) for ladder diagnostics."""
    from .solve_review import BUILD_ERRORS

    gen = read(branch_dir / "generation_result.json")
    rep = branch_dir / "build_repair_result.json"
    if gen.get("status") in BUILD_ERRORS and rep.is_file():
        return read(rep)
    return gen


def _score(work: Path, ids: list[str], out: Path, cfg: FusionSettings) -> dict:
    refs = {r["id"]: r for r in read(work / "inputs/test_set.json")}
    rows = []
    coverage = Counter()
    for q in ids:
        case = out / "cases" / q
        selected = read(case / "selected/public.json")
        correct = _correct(selected, refs[q])
        dump(case / "selected/result.json", dict(selected, correct=correct))
        refs_used = read(case / "references.json")
        branches = {k: read(case / k / "result.json") for k in ("NS", "R2")}
        ns_init = _initial_branch_result(case / "NS")
        r2_init = _initial_branch_result(case / "R2")

        derived = edits = rejected = gated_triggered = 0
        if cfg.planning != "off":
            plan = read(case / "plan.json")
            stages = [ev["stage"] for ev in plan["history"]]
            derived = stages.count("deterministic")
            edits = stages.count("edited")
            rejected = stages.count("rejected")
            gated_triggered = int(bool((plan.get("gate") or {}).get("triggered")))
            for step in read(case / "steps.json"):
                if step.get("task"):
                    coverage[step["field"] + "_tasks"] += 1
                    coverage[step["field"] + "_with_reference"] += int(bool(step["references"]))

        row = dict(
            case_id=q,
            selected_source=selected["selected_source"],
            reason=selected["selection_reason"],
            ns_init_correct=int(_correct(ns_init, refs[q])),
            r2_init_correct=int(_correct(r2_init, refs[q])),
            ns_correct=int(_correct(branches["NS"], refs[q])),
            r2_correct=int(_correct(branches["R2"], refs[q])),
            selected_correct=int(correct),
            whole_examples=len(refs_used.get("whole_cases", [])),
            whole_tokens=refs_used.get("whole_tokens_bge", 0),
            local_fragments=len(refs_used.get("local_items", [])),
            local_tokens=refs_used.get("local_tokens_bge", 0),
            covered_by_whole=sum(m.get("active", True) and m.get("reason") == "covered_by_whole"
                                 for m in refs_used["matches"]),
            ns_solver_seconds=branches["NS"]["solver_spent_seconds"],
            r2_solver_seconds=branches["R2"]["solver_spent_seconds"],
            r2_build_recovery_attempts=branches["R2"]["build_recovery_attempts"],
            ns_synfix=int(branches["NS"]["ns_synfix"]),
            cegar_synfix=int(branches["R2"]["cegar_synfix"]),
            gate_triggered=gated_triggered,
            derived=derived,
            edits=edits,
            rejected=rejected,
            ns_state=branches["NS"]["branch_state"],
            r2_state=branches["R2"]["branch_state"],
        )
        if cfg.planning == "off":
            row.update(v3_rag_correct=row["ns_init_correct"], pitfalls_correct=row["r2_init_correct"],
                       accepted_examples=row["whole_examples"])
        rows.append(row)
    with (out / "scores.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    result = dict(
        complete=True,
        n=len(ids),
        ns_init_correct=sum(r["ns_init_correct"] for r in rows),
        r2_init_correct=sum(r["r2_init_correct"] for r in rows),
        ns_correct=sum(r["ns_correct"] for r in rows),
        r2_correct=sum(r["r2_correct"] for r in rows),
        correct=sum(r["selected_correct"] for r in rows),
        gained_over_r2=[r["case_id"] for r in rows if r["selected_correct"] > r["r2_correct"]],
        lost_vs_r2=[r["case_id"] for r in rows if r["selected_correct"] < r["r2_correct"]],
        reasons=Counter(r["reason"] for r in rows),
        step_coverage=coverage,
        whole_matched_cases=sum(r["whole_examples"] > 0 for r in rows),
        local_supplemented_cases=sum(r["local_fragments"] > 0 for r in rows),
        r2_build_recovery_cases=sum(r["r2_build_recovery_attempts"] > 0 for r in rows),
        r2_build_recovery_gains=[r["case_id"] for r in rows if r["r2_build_recovery_attempts"]
                                 and r["r2_correct"] and not r["r2_init_correct"]],
        gate_triggered_cases=sum(r["gate_triggered"] > 0 for r in rows),
        edited_cases=sum(r["edits"] > 0 for r in rows),
        rejected_cases=sum(r["rejected"] > 0 for r in rows),
    )
    if cfg.planning == "off":
        result.update(v3_rag_correct=result["ns_init_correct"], pitfalls_correct=result["r2_init_correct"])
    return result


def _cached_digest(root, q):
    folder = root / "cases" / q
    digest = read(folder / "frozen.json").get("reranked.json")
    if not digest or _sha(folder / "reranked.json") != digest:
        raise ValueError(f"Missing or modified rerank cache entry for {q}")
    return digest


def _reuse_rerank(root, q, case, expected):
    expected = expected or _cached_digest(root, q)
    saved = case / "reranked.json"
    if not saved.exists():
        saved.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / "cases" / q / "reranked.json", saved)
    if _sha(saved) != expected:
        raise ValueError(f"Conflicting cached rerank for {q}")


def _validated_cache(root, config):
    """Check every requested selection before any model call. Never load source grades."""
    source = read(root / "configuration.json")
    for key in ("revision", "model", "v3_inputs"):
        if source.get(key) != config.get(key):
            raise ValueError(f"rerank-cache {key} mismatch")
    if source["settings"]["anchors"] != "rerank":
        raise ValueError("Use --anchors frozen to reproduce historical High selections")
    digests = {}
    for q, hashes in config["public_inputs"].items():
        if source["public_inputs"].get(q) != hashes:
            raise ValueError(f"rerank-cache input mismatch for {q}")
        digests[q] = _cached_digest(root, q)
    return digests


def run(work: Path, ids: list[str], out: Path, cfg: FusionSettings, index: Index, make_client, *,
        workers: int = 1, metadata: dict | None = None, rerank_cache: Path | None = None) -> dict:
    cfg.validate()
    work, out = Path(work).resolve(), Path(out).resolve()
    rc = Path(rerank_cache).resolve() if rerank_cache is not None else None
    reranking = cfg.whole_rag == "on" and cfg.anchors == "rerank"
    if rc is not None and (not reranking or rc == out):
        raise ValueError("Specify a separate rerank cache only with whole-rag on and anchors rerank")
    if not ids or len(ids) != len(set(ids)) or workers < 1:
        raise ValueError("Require positive workers and distinct nonempty IDs")
    ensure_shared_v3_inputs(work)
    ensure_public_inputs(work)
    inputs = {}
    for q in ids:
        if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", q):
            raise ValueError("Invalid problem ID")
        manifest = work / "inputs/public_input_manifests" / f"{q}.json"
        inputs[q] = [_sha(work / "inputs/prompts_no_rag" / f"{q}.json"),
                     _sha(manifest) if manifest.exists() else None]
        if cfg.whole_rag == "on":
            inputs[q].extend(_sha(path) for path in anchor_files(work, q, cfg.anchors))
            if cfg.anchors == "frozen":
                # The control NS audit consumes the public, historical five elements.
                inputs[q].append(_sha(work / "inputs/query_elements" / f"{q}.json"))
    config = dict(revision="r3_fusion_2", public_inputs=inputs, work=str(work),
                  settings=asdict(cfg), model=metadata, sandbox_mode=current_sandbox_mode())
    v3_rerank, docs = _load_v3_rerank(work) if reranking else (None, {})
    if reranking:
        config["v3_inputs"] = {f: _sha(work / "inputs" / f) for f in ("documents.json", "corpus.jsonl", "tokenizer.json")}
    if rc is not None:
        config["cached_selections"] = _validated_cache(rc, config)
    saved = out / "configuration.json"
    if saved.exists() and read(saved) != config:
        raise ValueError("Configuration changed. Use a new output directory.")
    if not saved.exists() and out.exists() and any(out.iterdir()):
        raise ValueError("Refusing to mix experiment outputs")
    dump(saved, config)

    def job(q: str):
        try:
            _run_case(work, q, out / "cases" / q, cfg, index, make_client, v3_rerank, docs, rerank_cache=rc,
                      cached_digest=config.get("cached_selections", {}).get(q))
        except Exception as exc:
            detail = str(exc).strip()
            return q, f"{type(exc).__name__}: {detail[:240]}" if detail else type(exc).__name__
        return q, None

    with ThreadPoolExecutor(max_workers=workers) as pool:
        errors = {q: err for q, err in pool.map(job, ids) if err}
    summary = dict(complete=False, n=len(ids), errors=errors) if errors else _score(work, ids, out, cfg)
    dump(out / "summary.json", summary)
    return summary


def main(argv=None, *, baseline=False) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--benchmark", choices=tuple(RUNS), default="miplib", help="Question set to run")
    p.add_argument("--cases", nargs="+", help="Default: every public prompt of the benchmark")
    p.add_argument("--workers", type=int, default=40)
    p.add_argument("--provider", choices=PROVIDER_KINDS, default="maas")
    p.add_argument("--base-url", help="Optional OpenAI/vLLM chat completions endpoint override")
    p.add_argument("--model")
    p.add_argument("--key-file", type=Path)
    p.add_argument("--effort", choices=("high", "low", "disabled"), default="low")
    p.add_argument("--anchors", choices=("rerank", "frozen"), default="rerank")
    p.add_argument("--whole-rag", choices=("on", "off"), default="on")
    p.add_argument("--planning", choices=("split", "anchor_split", "joint", "off"), default="split")
    p.add_argument("--local-rag", choices=("supplement", "targeted", "only", "off"), default="supplement")
    p.add_argument("--completion", choices=("gated", "feedback", "always", "rules", "off"), default="gated")
    p.add_argument("--rounds", type=int, default=2)
    p.add_argument("--branch-mode", choices=("symmetric", "complementary"), default="symmetric")
    p.add_argument("--selection", choices=("original", "strict", "automatic", "fusion", "no_arbitration"), default="original")
    p.add_argument("--verify", action=argparse.BooleanOptionalAction, default=True,
                   help="Enable or disable M7 single-branch neuro-symbolic verification (--verify / --no-verify)")
    p.add_argument("--sandbox", choices=("auto", "strict", "relaxed"), default="auto",
                   help="Code/audit sandbox mode ('auto' reads AI4OPT_RELAXED_SANDBOX; recorded in configuration.json)")
    p.add_argument("--preset", choices=("v3",), help="Convenience preset enabling anchor_split + targeted + gated + complementary + fusion")
    p.add_argument("--solver-limit", type=int, default=3600)
    p.add_argument("--build-limit", type=int, default=60)
    p.add_argument("--budget", choices=("per_solve", "per_candidate", "shared"), default="per_solve")
    p.add_argument("--local-budget", type=int, default=1800)
    p.add_argument("--rerank-cache", type=Path, help="Optional completed orig_r3/r3_fusion run dir to reuse verified same-model/effort reranked.json")
    if baseline:
        p.description = "Original R3 control. Same backend and settings as Fusion with planning off."
        p.set_defaults(planning="off", local_rag="off", completion="off")
    a = p.parse_args(argv)
    raw_args = list(os.sys.argv[1:] if argv is None else argv)

    def _has_opt(opt: str) -> bool:
        return any(tok == opt or tok.startswith(opt + "=") for tok in raw_args)

    if a.preset == "v3":
        if not _has_opt("--planning"):
            a.planning = "anchor_split"
        if not _has_opt("--local-rag"):
            a.local_rag = "targeted"
        if not _has_opt("--completion"):
            a.completion = "gated"
        if not _has_opt("--branch-mode"):
            a.branch_mode = "complementary"
        if not _has_opt("--selection"):
            a.selection = "fusion"
    if baseline and (a.planning != "off" or a.selection != "original"):
        p.error("Use v4_2.r3_fusion for augmented runs or alternative selection policies")

    cfg = FusionSettings(**{k: getattr(a, k) for k in FusionSettings.__dataclass_fields__})
    cfg.validate()
    if a.anchors == "frozen" and a.benchmark != "miplib":
        p.error("--anchors frozen replays archived MIPLIB-NL selections. Use --anchors rerank elsewhere")
    work = RUNS[a.benchmark]
    ids = a.cases or sorted(f.stem for f in (work / "inputs/prompts_no_rag").glob("*.json"))
    provider, model = resolve_cli_provider(a, ROOT)
    index = Index(fields=SEARCH_FIELDS)
    _ = index.tokenizer

    def factory(folder: Path):
        return ModelClient(folder, a.effort, model, api_workers=1, provider=provider)

    metadata = dict(
        model=model,
        provider=provider.url,
        effort=a.effort,
        corpus_sha256=_sha(CORPUS),
        pitfalls_sha256=_sha(CORPUS.with_name("pitfalls_v3.json")),
    )
    prev_env = os.environ.get("AI4OPT_RELAXED_SANDBOX")
    if a.sandbox == "relaxed":
        os.environ["AI4OPT_RELAXED_SANDBOX"] = "1"
    elif a.sandbox == "strict":
        os.environ.pop("AI4OPT_RELAXED_SANDBOX", None)
    try:
        report = run(work, ids, a.out, cfg, index, factory, workers=a.workers,
                     metadata=metadata, rerank_cache=a.rerank_cache)
    finally:
        if a.sandbox in ("strict", "relaxed"):
            if prev_env is None:
                os.environ.pop("AI4OPT_RELAXED_SANDBOX", None)
            else:
                os.environ["AI4OPT_RELAXED_SANDBOX"] = prev_env
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
