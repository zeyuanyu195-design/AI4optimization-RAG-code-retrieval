"""Blind zero-RAG baseline sharing the exact solver worker, 1-round build repair,
SHA-256 case freezing, and post-freeze grading boundary as R3-Fusion.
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

from .adapter import ModelClient, make_provider
from .data import ROOT, RUNS, base_request, dump, read
from .r3_branches import _code
from .r3_legacy_repair import build_repair_request
from .r3_policy import observe
from .r3_plus import _correct, _freeze, _sha
from .r3_solver import _blind_score
from .solve_review import BUILD_ERRORS, public_request


@dataclass(frozen=True)
class NoRagSettings:
    solver_limit: int = 3600
    build_limit: int = 60
    budget: str = "per_solve"  # per_solve | per_candidate | shared

    def validate(self) -> None:
        if self.budget not in ("per_solve", "per_candidate", "shared"):
            raise ValueError("Invalid budget mode")
        if self.solver_limit < 2 or self.build_limit < 1:
            raise ValueError("Invalid solver or build limit")


def _run_case(work: Path, q: str, case: Path, cfg: NoRagSettings, make_client) -> None:
    frozen = case / "frozen.json"
    if frozen.exists():
        hashes = read(frozen)
        if not hashes or hashes != _freeze(case, hashes):
            raise ValueError("Frozen case was modified")
        return

    case.mkdir(parents=True, exist_ok=True)
    client = make_client(case / "no_rag")
    client.case_id = q

    base = public_request(base_request(work, q))
    dump(case / "request.json", base)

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
        code = _code(client, stage, req)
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

    code, result = solve_stage("generation", base)
    init_res = result
    repaired = False
    rem_after = cfg.solver_limit if cfg.budget == "per_solve" else max(0.0, cfg.solver_limit - spent)
    if result["status"] in BUILD_ERRORS and rem_after >= 1:
        fix_req = build_repair_request(base_request(work, q), code, result)
        code, result = solve_stage("build_repair", fix_req)
        repaired = True

    (case / "generation.py").write_text(code, encoding="utf-8")
    selected = case / "selected"
    selected.mkdir(exist_ok=True)
    (selected / "generation.py").write_text(code, encoding="utf-8")
    public = dict(
        result,
        case_id=q,
        selected_source="no_rag",
        selection_reason="single_branch",
        init_status=init_res["status"],
        build_repaired=repaired,
        budget_mode=cfg.budget,
        solver_spent_seconds=spent,
        solver_attempts=calls,
    )
    dump(selected / "public.json", public)

    files = ["request.json", "generation.py", "generation_result.json", "selected/generation.py", "selected/public.json"]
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
        statuses=Counter(r["final_status"] for r in rows),
    )


def run(work: Path, ids: list[str], out: Path, cfg: NoRagSettings, make_client, *,
        workers: int = 1, metadata: dict | None = None) -> dict:
    cfg.validate()
    work, out = Path(work).resolve(), Path(out).resolve()
    if not ids or len(ids) != len(set(ids)) or workers < 1:
        raise ValueError("Require positive workers and distinct nonempty IDs")
    inputs = {}
    for q in ids:
        if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", q):
            raise ValueError("Invalid problem ID")
        manifest = work / "inputs/public_input_manifests" / f"{q}.json"
        inputs[q] = [_sha(work / "inputs/prompts_no_rag" / f"{q}.json"),
                     _sha(manifest) if manifest.exists() else None]
    config = dict(revision="no_rag_1", public_inputs=inputs, work=str(work),
                  settings=asdict(cfg), model=metadata)
    saved = out / "configuration.json"
    if saved.exists() and read(saved) != config:
        raise ValueError("Configuration changed. Use a new output directory.")
    if not saved.exists() and out.exists() and any(out.iterdir()):
        raise ValueError("Refusing to mix experiment outputs")
    dump(saved, config)

    def job(q: str):
        try:
            _run_case(work, q, out / "cases" / q, cfg, make_client)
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
    p.add_argument("--benchmark", choices=tuple(RUNS), default="miplib", help="Question set to run")
    p.add_argument("--cases", nargs="+", help="Default: every public prompt of the benchmark")
    p.add_argument("--workers", type=int, default=40)
    p.add_argument("--provider", choices=("deepseek", "maas"), default="maas")
    p.add_argument("--model")
    p.add_argument("--key-file", type=Path)
    p.add_argument("--effort", choices=("high", "low", "disabled"), default="low")
    p.add_argument("--solver-limit", type=int, default=3600)
    p.add_argument("--build-limit", type=int, default=60)
    p.add_argument("--budget", choices=("per_solve", "per_candidate", "shared"), default="per_solve")
    a = p.parse_args(argv)

    cfg = NoRagSettings(solver_limit=a.solver_limit, build_limit=a.build_limit, budget=a.budget)
    cfg.validate()
    work = RUNS[a.benchmark]
    ids = a.cases or sorted(f.stem for f in (work / "inputs/prompts_no_rag").glob("*.json"))
    model = a.model or ("deepseek-flash" if a.provider == "deepseek" else "deepseek-v4.1-flash-1017")
    env, default = ("DEEPSEEK_API_KEY", "api_key.txt") if a.provider == "deepseek" else ("MAAS_API_KEY", "maas_key.txt")
    key = a.key_file.read_text(encoding="utf-8-sig") if a.key_file else (
        os.environ.get(env) or (ROOT / default).read_text(encoding="utf-8-sig"))
    provider = make_provider(a.provider, key)

    def factory(folder: Path):
        return ModelClient(folder, a.effort, model, api_workers=1, provider=provider)

    metadata = dict(model=model, provider=provider.url, effort=a.effort)
    report = run(work, ids, a.out, cfg, factory, workers=a.workers, metadata=metadata)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
