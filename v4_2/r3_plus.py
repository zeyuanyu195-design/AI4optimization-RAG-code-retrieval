"""MIPLIB-NL R3. Start with the raw target. Finish planning before either solve.

Run with python -m v4_2.r3_plus --help. Reference-assisted diagnosis is a separate command.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import shutil

from .adapter import ModelClient, make_provider
from .data import CORPUS, ROOT, RUNS, dump, read
from .pipeline import current_sandbox_mode
from .r3_anchors import files as anchor_files
from .r3_branches import _branch_prompt, run_branch
from .r3_front import SEARCH_FIELDS, prepare_front
from .r3_pair import choose
from .r3_policy import observe
from .retrieval import Index


@dataclass(frozen=True)
class Settings:
    planning: str = "split"
    retrieval: str = "hybrid"
    completion: str = "gated"
    rounds: int = 2
    selection: str = "original"
    solver_limit: int = 3600
    build_limit: int = 60
    budget: str = "per_solve"
    anchors: str = "frozen"
    local_budget: int = 1800

    def validate(self):
        if self.anchors not in ("frozen", "rerank") or self.local_budget < 0:
            raise ValueError("Invalid anchor source or fragment budget")
        if self.planning not in ("joint", "split") or self.retrieval not in ("none", "whole", "local", "hybrid"):
            raise ValueError("Invalid planning or retrieval mode")
        if self.selection not in ("original", "automatic", "strict") or self.budget not in ("shared", "per_candidate", "per_solve"):
            raise ValueError("Invalid selection or budget mode")
        if self.completion not in ("always", "gated", "off", "rules") or not 1 <= self.rounds <= 5:
            raise ValueError("Invalid completion settings")
        if self.solver_limit < 2 or self.build_limit < 1:
            raise ValueError("Need time for both branches")


def _sha(path):
    return sha256(path.read_bytes()).hexdigest()


def _freeze(case, files):
    return {name: _sha(case / name) for name in files}


def _run_case(work, q, case, cfg, index, make_client, reranker=None):
    # A frozen choice can be resumed without reading the grade or rerunning either branch.
    frozen = case / "frozen.json"
    if frozen.exists():
        hashes = read(frozen)
        if not hashes or hashes != _freeze(case, hashes):
            raise ValueError("Frozen case was modified")
        return

    def client(stage):
        c = make_client(case / stage)
        c.case_id = q
        return c

    requests = prepare_front(work, q, case, index, client("planning"), planning=cfg.planning,
                             retrieval=cfg.retrieval, completion=cfg.completion, rounds=cfg.rounds,
                             anchors=cfg.anchors, reranker=reranker, local_budget=cfg.local_budget)
    run_candidates(work, q, case, cfg, requests, client)
    files = ["steps.json", "initial_plan.json", "references.json", "plan.json"]
    if cfg.retrieval in ("whole", "hybrid"):
        files.extend(["reranked.json", "anchors.json"])
    dump(frozen, _freeze(case, files + candidate_files(case)))


def run_candidates(work, q, case, cfg, requests, client, *, infeasible_repair_hooks=None):
    """One blind backend for the baseline, both Fusion treatments and Plus."""
    records = {}
    left = cfg.solver_limit
    for branch in ("NS", "R2"):
        if cfg.budget != "shared":
            limit = cfg.solver_limit
        else:
            # Guarantee R2 a turn. Unused time from NS is available to R2 and synthesis.
            limit = cfg.solver_limit // 2 if branch == "NS" else math.floor(left)
        hook = (infeasible_repair_hooks or {}).get(branch)
        kw = {"infeasible_repair_fn": hook} if hook is not None else {}
        result = run_branch(work, q, branch=branch, request=requests[branch], client=client(branch),
                            out=case / branch, solver_limit=limit, build_limit=cfg.build_limit,
                            budget_mode=cfg.budget, verify=getattr(cfg, "verify", True), **kw)
        records[branch] = result
        if cfg.budget == "shared":
            left -= result["solver_spent_seconds"]

    # Historical synthesis starts with the actual R2 prompt, including its pitfalls.
    # Under AI4OPT_RELAXED_SANDBOX=1 with selection='fusion', synthesis inherits the primary NS prompt (with TARGET PLAN).
    if os.environ.get("AI4OPT_RELAXED_SANDBOX") == "1" and getattr(cfg, "selection", "") == "fusion":
        synth_prompt = _branch_prompt(requests["NS"], "NS")
    else:
        synth_prompt = _branch_prompt(requests["R2"], "R2")
    name, reason = choose(work, q, records, case, synth_prompt, client("pair"), policy=cfg.selection,
                          remaining=left, build_limit=cfg.build_limit)
    selected = case / "selected"
    selected.mkdir(exist_ok=True)
    shutil.copyfile(case / name / "generation.py", selected / "generation.py")
    public = {**records[name], "case_id": q, "selected_source": name, "selection_reason": reason}
    dump(selected / "public.json", public)


def candidate_files(case):
    files = ["pair/decision.json", "selected/public.json", "selected/generation.py"]
    for branch in ("NS", "R2"):
        files.extend(f"{branch}/{name}" for name in ("generation.py", "result.json", "request.json"))
        files.extend(f"{branch}/{path.name}" for path in sorted((case / branch).glob("*_result.json")))
        # A solver-feedback repair leaves a revised plan and the prompt built from it.
        files.extend(f"{branch}/{name}" for name in ("plan_post_feedback.json", "infeasible_repair_request.json")
                     if (case / branch / name).is_file())
    if read(case / "selected/public.json")["selected_source"] == "synthesis":
        files.extend(["synthesis/generation.py", "synthesis/result.json"])
    return files


def _correct(result, ref):
    obs = observe(result)
    if ref["reference_kind"] == "infeasible":
        return obs.kind == "infeasible"
    if ref["reference_kind"] != "finite_objective":
        raise ValueError("Unsupported reference type")
    gold = float(ref["gold"])
    return obs.kind == "optimal" and abs(obs.objective - gold) <= max(0.01, 1e-6 * abs(gold))


def _score(work, ids, out):
    # No execution path above this boundary needs test_set.json.
    refs = {r["id"]: r for r in read(work / "inputs/test_set.json")}
    rows = []
    coverage = Counter()
    for q in ids:
        case = out / "cases" / q
        selected = read(case / "selected/public.json")
        correct = _correct(selected, refs[q])
        dump(case / "selected/result.json", dict(selected, correct=correct))
        plan = read(case / "plan.json")
        refs_used = read(case / "references.json")
        for step in read(case / "steps.json"):
            if step.get("task"):
                coverage[step["field"] + "_tasks"] += 1
                coverage[step["field"] + "_with_reference"] += int(bool(step["references"]))
        branches = {k: read(case / k / "result.json") for k in ("NS", "R2")}
        steps = [event["stage"] for event in plan["history"]]
        rows.append(dict(
            whole_examples=len((refs_used.get("original") or {}).get("accepted_ids", [])),
            covered_by_whole=sum(m.get("active", True) and m.get("reason") == "covered_by_whole"
                                 for m in refs_used["matches"]),
            local_tokens=refs_used["tokens_bge"], completion_triggered=int(bool(plan.get("gate", {}).get("triggered"))),
            case_id=q, selected_source=selected["selected_source"], reason=selected["selection_reason"],
            selected_correct=int(correct), ns_correct=int(_correct(branches["NS"], refs[q])),
            r2_correct=int(_correct(branches["R2"], refs[q])),
            original_status=selected["status"], fragments=sum("fragment" in r for r in refs_used["items"]),
            derived=steps.count("deterministic"), edits=steps.count("edited"), rejected=steps.count("rejected"),
            ns_state=branches["NS"]["branch_state"], r2_state=branches["R2"]["branch_state"],
        ))
    with (out / "scores.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return dict(complete=True, n=len(ids), correct=sum(r["selected_correct"] for r in rows),
                ns_correct=sum(r["ns_correct"] for r in rows), r2_correct=sum(r["r2_correct"] for r in rows),
                gained_over_r2=[r["case_id"] for r in rows if r["selected_correct"] > r["r2_correct"]],
                lost_vs_r2=[r["case_id"] for r in rows if r["selected_correct"] < r["r2_correct"]],
                reasons=Counter(r["reason"] for r in rows), step_coverage=coverage,
                edited_cases=sum(r["edits"] > 0 for r in rows),
                rejected_cases=sum(r["rejected"] > 0 for r in rows))


def run(work, ids, out, cfg, index, make_client, *, workers=1, metadata=None):
    cfg.validate()
    work, out = Path(work).resolve(), Path(out).resolve()
    if not ids or len(ids) != len(set(ids)) or workers < 1:
        raise ValueError("Require a positive worker count and distinct nonempty IDs")
    inputs = {}
    for q in ids:
        if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", q):
            raise ValueError("Invalid problem ID")
        manifest = work / "inputs/public_input_manifests" / f"{q}.json"
        inputs[q] = [_sha(work / "inputs/prompts_no_rag" / f"{q}.json"),
                     _sha(manifest) if manifest.exists() else None]
        if cfg.retrieval in ("whole", "hybrid"):
            inputs[q].extend(_sha(path) for path in anchor_files(work, q, cfg.anchors))
    config = dict(revision="r3_front_3", public_inputs=inputs, work=str(work), settings=asdict(cfg),
                  model=metadata, sandbox_mode=current_sandbox_mode())
    reranker = None
    if cfg.retrieval in ("whole", "hybrid") and cfg.anchors == "rerank":
        from .r3_rerank import _load_v3_rerank
        reranker = _load_v3_rerank(work)
        config["v3_inputs"] = {f: _sha(work / "inputs" / f) for f in ("documents.json", "corpus.jsonl", "tokenizer.json")}
    saved = out / "configuration.json"
    if saved.exists() and read(saved) != config:
        raise ValueError("Configuration changed. Use a new output directory.")
    if not saved.exists() and out.exists() and any(out.iterdir()):
        raise ValueError("Refusing to mix experiment outputs")
    dump(saved, config)

    def job(q):
        try:
            _run_case(work, q, out / "cases" / q, cfg, index, make_client, reranker)
        except Exception as exc:
            # Never log raw API exceptions or mark a failed question as a completed evaluation.
            return q, type(exc).__name__
        return q, None

    with ThreadPoolExecutor(max_workers=workers) as pool:
        errors = {q: error for q, error in pool.map(job, ids) if error}
    summary = dict(complete=False, n=len(ids), errors=errors) if errors else _score(work, ids, out)
    dump(out / "summary.json", summary)
    return summary


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--cases", nargs="+", help="Default: all public MIPLIB prompts")
    p.add_argument("--workers", type=int, default=40)
    p.add_argument("--provider", choices=("deepseek", "maas"), default="deepseek")
    p.add_argument("--model")
    p.add_argument("--key-file", type=Path)
    p.add_argument("--effort", choices=("high", "low", "disabled"), default="high")
    p.add_argument("--planning", choices=("split", "joint"), default="split")
    p.add_argument("--retrieval", choices=("none", "whole", "local", "hybrid"), default="hybrid")
    p.add_argument("--anchors", choices=("frozen", "rerank"), default="frozen",
                   help="Use the original High requests or repeat the V3 rerank on its fused candidate pools.")
    p.add_argument("--local-budget", type=int, default=1800, help="Separate BGE token cap for local fragments")
    p.add_argument("--completion", choices=("always", "gated", "rules", "off"), default="gated")
    p.add_argument("--rounds", type=int, default=2)
    p.add_argument("--selection", choices=("original", "strict", "automatic"), default="original")
    p.add_argument("--solver-limit", type=int, default=3600)
    p.add_argument("--build-limit", type=int, default=60)
    p.add_argument("--budget", choices=("per_solve", "per_candidate", "shared"), default="per_solve")
    a = p.parse_args(argv)
    cfg = Settings(**{k: getattr(a, k) for k in Settings.__dataclass_fields__})
    cfg.validate()
    work = RUNS["miplib"]
    ids = a.cases or sorted(f.stem for f in (work / "inputs/prompts_no_rag").glob("*.json"))
    model = a.model or ("deepseek-flash" if a.provider == "deepseek" else "deepseek-v4.1-flash-1017")
    env, default = ("DEEPSEEK_API_KEY", "api_key.txt") if a.provider == "deepseek" else ("MAAS_API_KEY", "maas_key.txt")
    key = a.key_file.read_text(encoding="utf-8-sig") if a.key_file else (
        os.environ.get(env) or (ROOT / default).read_text(encoding="utf-8-sig"))
    provider = make_provider(a.provider, key)
    index = Index(fields=SEARCH_FIELDS)
    _ = index.tokenizer

    def factory(folder):
        return ModelClient(folder, a.effort, model, api_workers=1, provider=provider)

    metadata = dict(model=model, provider=provider.url, effort=a.effort, corpus_sha256=_sha(CORPUS),
                    pitfalls_sha256=_sha(CORPUS.with_name("pitfalls_v3.json")))
    report = run(work, ids, a.out, cfg, index, factory, workers=a.workers, metadata=metadata)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
