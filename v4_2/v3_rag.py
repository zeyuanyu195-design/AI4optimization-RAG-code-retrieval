"""Blind V3 whole-case 5-element RAG baseline sharing the exact reranker, solver worker,
optional 1-round build repair, SHA-256 case freezing, and post-freeze grading boundary
as No-RAG and R3-Fusion (recording both pure first-shot `init_correct` and 1-repair `correct`).
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from dataclasses import asdict, dataclass
import json
import math
import os
from pathlib import Path
import re
import shutil

from .adapter import ModelClient, make_provider
from .data import CORPUS, ROOT, RUNS, dump, read
from .r3_anchors import files as anchor_files, load as load_anchors
from .r3_branches import _code
from .r3_front import SEARCH_FIELDS
from .r3_legacy_repair import build_repair_request
from .r3_plus import _correct, _freeze, _sha
from .r3_policy import observe
from .r3_rerank import _load_v3_rerank
from .r3_solver import _blind_score
from .retrieval import Index
from .solve_review import BUILD_ERRORS, public_request


@dataclass(frozen=True)
class V3RagSettings:
    solver_limit: int = 3600
    build_limit: int = 60
    budget: str = "per_solve"  # per_solve | per_candidate | shared
    anchors: str = "rerank"    # rerank | frozen

    def validate(self) -> None:
        if self.budget not in ("per_solve", "per_candidate", "shared"):
            raise ValueError("Invalid budget mode")
        if self.anchors not in ("rerank", "frozen"):
            raise ValueError("Invalid anchors mode")
        if self.solver_limit < 2 or self.build_limit < 1:
            raise ValueError("Invalid solver or build limit")


def _run_case(work: Path, q: str, case: Path, cfg: V3RagSettings, index: Index,
              make_client, v3_rerank, docs: dict) -> None:
    frozen = case / "frozen.json"
    if frozen.exists():
        hashes = read(frozen)
        if not hashes or hashes != _freeze(case, hashes):
            raise ValueError("Frozen case was modified")
        return

    case.mkdir(parents=True, exist_ok=True)

    def stage_client(stage: str):
        c = make_client(case / stage)
        c.case_id = q
        return c

    anchors = load_anchors(
        work, q, case, index, cfg.anchors,
        stage_client("rerank") if cfg.anchors == "rerank" else None,
        (v3_rerank, docs) if cfg.anchors == "rerank" else None,
    )
    ns_prompt = public_request(anchors.prompts["NS"])
    dump(case / "request.json", ns_prompt)

    gen_client = stage_client("v3_rag")
    calls = []
    spent = 0.0

    def solve_stage(stage: str, req: dict):
        nonlocal spent
        rem = cfg.solver_limit if cfg.budget == "per_solve" else max(0.0, cfg.solver_limit - spent)
        limit = math.floor(rem)
        if limit < 1:
            return "", {"status": "budget_exhausted"}
        if stage != "generation":
            dump(case / f"{stage}_request.json", req)
        code = _code(gen_client, stage, req)
        res = _blind_score(work, q, code, case / stage, solver_limit=limit, build_limit=cfg.build_limit)
        obs = observe(res)
        if res.get("solver"):
            s = obs.seconds if (obs.seconds is not None and obs.seconds <= limit) else limit
        elif res["status"] in ("invalid_code", "code_build_timeout", "unsupported_model"):
            s = 0.0
        else:
            s = min(float(limit), 1.0)
        spent += float(s)
        calls.append({"stage": stage, "limit": limit, "charged": float(s), "status": res["status"]})
        dump(case / f"{stage}_result.json", res)
        return code, res

    code, result = solve_stage("generation", ns_prompt)
    init_res = result
    repaired = False
    rem_after = cfg.solver_limit if cfg.budget == "per_solve" else max(0.0, cfg.solver_limit - spent)
    if result["status"] in BUILD_ERRORS and rem_after >= 1:
        fix_req = build_repair_request(ns_prompt, code, result)
        code, result = solve_stage("build_repair", fix_req)
        repaired = True

    (case / "generation.py").write_text(code, encoding="utf-8")
    selected = case / "selected"
    selected.mkdir(exist_ok=True)
    (selected / "generation.py").write_text(code, encoding="utf-8")
    public = dict(
        result,
        case_id=q,
        selected_source="v3_rag",
        selection_reason="single_branch",
        init_status=init_res["status"],
        build_repaired=repaired,
        accepted_examples=len(anchors.examples),
        whole_tokens_bge=anchors.manifest.get("whole_tokens_bge", 0),
        budget_mode=cfg.budget,
        solver_spent_seconds=spent,
        solver_attempts=calls,
    )
    dump(selected / "public.json", public)

    files = [
        "reranked.json",
        "anchors.json",
        "request.json",
        "generation.py",
        "generation_result.json",
        "selected/generation.py",
        "selected/public.json",
    ]
    if repaired:
        files.extend(["build_repair_request.json", "build_repair_result.json"])
    dump(frozen, _freeze(case, files))


def _score(work: Path, ids: list[str], out: Path) -> dict:
    refs = {r["id"]: r for r in read(work / "inputs/test_set.json")}
    rows = []
    for q in ids:
        case = out / "cases" / q
        selected = read(case / "selected/public.json")
        gen_init = read(case / "generation_result.json")
        init_ok = _correct(gen_init, refs[q])
        ok = _correct(selected, refs[q])
        dump(case / "selected/result.json", dict(selected, correct=ok))
        rows.append(dict(
            case_id=q,
            init_status=selected["init_status"],
            final_status=selected["status"],
            build_repaired=int(bool(selected["build_repaired"])),
            accepted_examples=int(selected.get("accepted_examples", 0)),
            whole_tokens=int(selected.get("whole_tokens_bge", 0)),
            init_correct=int(init_ok),
            selected_correct=int(ok),
            solver_seconds=selected["solver_spent_seconds"],
        ))
    with (out / "scores.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return dict(
        complete=True,
        n=len(ids),
        init_correct=sum(r["init_correct"] for r in rows),
        correct=sum(r["selected_correct"] for r in rows),
        build_repaired_cases=sum(r["build_repaired"] for r in rows),
        whole_matched_cases=sum(r["accepted_examples"] > 0 for r in rows),
        statuses=Counter(r["final_status"] for r in rows),
    )


def run(work: Path, ids: list[str], out: Path, cfg: V3RagSettings, index: Index, make_client, *,
        workers: int = 1, metadata: dict | None = None) -> dict:
    cfg.validate()
    work, out = Path(work).resolve(), Path(out).resolve()
    if not ids or len(ids) != len(set(ids)) or workers < 1:
        raise ValueError("Require positive workers and distinct nonempty IDs")
    if not (work / "inputs/corpus.jsonl").is_file():
        shutil.copy2(CORPUS, work / "inputs/corpus.jsonl")

    inputs = {}
    for q in ids:
        if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", q):
            raise ValueError("Invalid problem ID")
        manifest = work / "inputs/public_input_manifests" / f"{q}.json"
        inputs[q] = [
            _sha(work / "inputs/prompts_no_rag" / f"{q}.json"),
            _sha(manifest) if manifest.exists() else None,
            *(_sha(p) for p in anchor_files(work, q, cfg.anchors)),
        ]
    config = dict(
        revision="v3_rag_1",
        public_inputs=inputs,
        work=str(work),
        settings=asdict(cfg),
        model=metadata,
        v3_inputs={f: _sha(work / "inputs" / f) for f in ("documents.json", "corpus.jsonl", "tokenizer.json")},
    )
    saved = out / "configuration.json"
    if saved.exists() and read(saved) != config:
        raise ValueError("Configuration changed. Use a new output directory.")
    if not saved.exists() and out.exists() and any(out.iterdir()):
        raise ValueError("Refusing to mix experiment outputs")
    dump(saved, config)

    v3_rerank, docs = _load_v3_rerank(work) if cfg.anchors == "rerank" else (None, {})

    def job(q: str):
        try:
            _run_case(work, q, out / "cases" / q, cfg, index, make_client, v3_rerank, docs)
        except Exception as exc:
            detail = str(exc).strip()
            return q, f"{type(exc).__name__}: {detail[:240]}" if detail else type(exc).__name__
        return q, None

    with ThreadPoolExecutor(max_workers=workers) as pool:
        errors = {q: err for q, err in pool.map(job, ids) if err}
    summary = dict(complete=False, n=len(ids), errors=errors) if errors else _score(work, ids, out)
    dump(out / "summary.json", summary)
    return summary


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--benchmark", choices=tuple(RUNS), default="miplib")
    p.add_argument("--cases", nargs="+")
    p.add_argument("--workers", type=int, default=40)
    p.add_argument("--provider", choices=("deepseek", "maas"), default="maas")
    p.add_argument("--model")
    p.add_argument("--key-file", type=Path)
    p.add_argument("--effort", choices=("high", "low", "disabled"), default="low")
    p.add_argument("--anchors", choices=("rerank", "frozen"), default="rerank")
    p.add_argument("--solver-limit", type=int, default=3600)
    p.add_argument("--build-limit", type=int, default=60)
    p.add_argument("--budget", choices=("per_solve", "per_candidate", "shared"), default="per_solve")
    a = p.parse_args(argv)

    cfg = V3RagSettings(solver_limit=a.solver_limit, build_limit=a.build_limit, budget=a.budget, anchors=a.anchors)
    cfg.validate()
    work = RUNS[a.benchmark]
    ids = a.cases or sorted(f.stem for f in (work / "inputs/prompts_no_rag").glob("*.json"))
    model = a.model or ("deepseek-flash" if a.provider == "deepseek" else "deepseek-v4.1-flash-1017")
    env, default = ("DEEPSEEK_API_KEY", "api_key.txt") if a.provider == "deepseek" else ("MAAS_API_KEY", "maas_key.txt")
    key = a.key_file.read_text(encoding="utf-8-sig") if a.key_file else (
        os.environ.get(env) or (ROOT / default).read_text(encoding="utf-8-sig"))
    provider = make_provider(a.provider, key)
    index = Index(fields=SEARCH_FIELDS)
    _ = index.tokenizer

    def factory(folder: Path):
        return ModelClient(folder, a.effort, model, api_workers=1, provider=provider)

    metadata = dict(model=model, provider=provider.url, effort=a.effort, corpus_sha256=_sha(CORPUS))
    report = run(work, ids, a.out, cfg, index, factory, workers=a.workers, metadata=metadata)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
