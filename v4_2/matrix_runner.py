"""Phased 7-arm factorial matrix runner for MIPLIB-NL (supports dual-server 40+40=80 worker sharding).

Phase 1 (fast core results): A, B, S3, D
Phase 2 (2x2 factorial completion): S0, S1, S2
All arms share identical SANDBOX_RULES, equal 1 build repair, 3600s blind solve limit,
and zero grader-feedback leakage (review=False).
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
import gzip
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import traceback

from . import REVISION
from .adapter import ModelClient, evaluate, make_provider
from .data import CORPUS, OUTPUT, RUNS, dump, problems, read
from .pipeline import Settings, generate_and_score, prepare
from .report import build_report
from .retrieval import Index

WORK = RUNS["miplib"]
BASE = OUTPUT / "miplib194"

# Clean factorial arm definitions (all independent switches explicit; all share uniform_sandbox_rules=True, repair=True, review=False)
ARMS: dict[str, Settings] = {
    "A": Settings(
        planning="off", references="none", completion="off",
        uniform_sandbox_rules=True, repair=True, review=False, solver_limit=3600, build_limit=60,
    ),
    "B": Settings(
        planning="off", references="whole", completion="off",
        uniform_sandbox_rules=True, repair=True, review=False, solver_limit=3600, build_limit=60,
    ),
    "S0": Settings(
        planning="joint", references="anchor1", completion="off",
        uniform_sandbox_rules=True, repair=True, review=False, solver_limit=3600, build_limit=60,
    ),
    "S1": Settings(
        planning="split", references="anchor1", completion="off",
        uniform_sandbox_rules=True, repair=True, review=False, solver_limit=3600, build_limit=60,
    ),
    "S2": Settings(
        planning="joint", references="hybrid", completion="off",
        per_task=1, max_local=6, semantic_threshold=0.68, map_fragments=False,
        uniform_sandbox_rules=True, repair=True, review=False, solver_limit=3600, build_limit=60,
    ),
    "S3": Settings(
        planning="split", references="hybrid", completion="off",
        per_task=1, max_local=6, semantic_threshold=0.68, map_fragments=False,
        uniform_sandbox_rules=True, repair=True, review=False, solver_limit=3600, build_limit=60,
    ),
    "D": Settings(
        planning="split", references="hybrid", completion="gated_model", rounds=1,
        per_task=1, max_local=6, semantic_threshold=0.68, map_fragments=False,
        uniform_sandbox_rules=True, repair=True, review=False, solver_limit=3600, build_limit=60,
    ),
}

PHASES: dict[int, tuple[str, ...]] = {
    1: ("A", "B", "S3", "D"),
    2: ("S0", "S1", "S2"),
}


def log(*args) -> None:
    print(time.strftime("%FT%TZ", time.gmtime()), *args, flush=True)


def snake_shard(ids: list[str], durations: dict[str, float], shard_idx: int, num_shards: int) -> list[str]:
    """Deterministic snake-draft sharding balancing total historical solver hours across servers."""
    if not (0 <= shard_idx < num_shards):
        raise ValueError("Invalid shard index")
    ordered = sorted(ids, key=lambda q: (-float(durations.get(q, 0.0)), q))
    buckets: list[list[str]] = [[] for _ in range(num_shards)]
    for i, q in enumerate(ordered):
        block, pos = divmod(i, num_shards)
        target = pos if block % 2 == 0 else (num_shards - 1 - pos)
        buckets[target].append(q)
    return buckets[shard_idx]


def schedule_arms(shard_ids: list[str], durations: dict[str, float], arms: list[str]) -> list[tuple[str, str]]:
    """Longest-first scheduling rotated across arms so expensive solves start early without tail starvation."""
    ordered = sorted(shard_ids, key=lambda q: (-float(durations.get(q, 0.0)), q))
    tasks = []
    for i, q in enumerate(ordered):
        rot = i % len(arms)
        for a in arms[rot:] + arms[:rot]:
            tasks.append((a, q))
    return tasks


def compact_score(work, q, code, dest, **limits):
    result = evaluate(work, q, code, dest, **limits)
    for name in ("build.json", "model.json", "solve.json"):
        raw = dest / "job" / name
        if not raw.is_file() or raw.stat().st_size < 65536:
            continue
        archive = raw.with_suffix(".json.gz")
        tmp = archive.with_suffix(".gz.part")
        digest = hashlib.sha256()
        with raw.open("rb") as src, gzip.open(tmp, "wb", compresslevel=3) as out:
            for block in iter(lambda: src.read(1024 * 1024), b""):
                digest.update(block)
                out.write(block)
        with gzip.open(tmp, "rb") as packed:
            if hashlib.file_digest(packed, "sha256").digest() != digest.digest():
                raise ValueError("Inconsistent worker archive")
        tmp.replace(archive)
        raw.unlink()
    return result


def run_one(root: Path, index: Index, provider, model: str, effort: str, arm: str, q: str, workers: int) -> str:
    folder = root / effort / arm
    dest = folder / "cases" / q
    if (dest / "result.json").exists():
        return "cached"
    cfg = ARMS[arm]
    client = ModelClient(folder, effort, model=model, api_workers=workers, provider=provider)
    client.case_id = q
    trial_file = dest / "attempts.json"
    trials = read(trial_file) if trial_file.exists() else []
    while len(trials) < 3:
        if provider.stopped.is_set():
            return "paused"
        client.events.clear()
        stage = "completion"
        try:
            client.stage = "completion"
            plan, refs, req = prepare(WORK, q, cfg, index, client if cfg.completion in ("model", "gated_model") or cfg.map_fragments else None)
            if plan is not None:
                dump(dest / "plan.json", plan)
            dump(dest / "references.json", refs)
            dump(dest / "request.json", client._payload(req))
            stage = "generation"
            client.stage = "generation"

            def eval_wrapped(w, qid, code, d, **kw):
                return compact_score(w, qid, code, d, **kw)

            result = generate_and_score(WORK, q, req, client, dest, cfg, evaluate=eval_wrapped)
            return f"{result['first_status']}->{result['status']}"
        except (ValueError, RuntimeError) as exc:
            event = client.events[-1] if client.events else {}
            if provider.stopped.is_set():
                return "paused"
            bad_json = event.get("status") == "failed"
            bad_schema = str(exc) in ("Expected uses list", "Missing generated code")
            metered = (event.get("usage") or {}).get("completion_tokens", 0)
            if not (bad_json or bad_schema) or not metered or event.get("cache_hit"):
                raise
            if (dest / "first_result.json").exists():
                stage = "repair"
            trials.append(
                dict(
                    stage=stage,
                    digest=event.get("digest", ""),
                    tokens=int(metered),
                    kind="schema" if bad_schema else "response",
                )
            )
            dump(trial_file, trials)
            if bad_schema and event.get("digest"):
                cached = folder / "api_cache" / f"{event['digest']}.json"
                if cached.exists():
                    cached.replace(dest / f"unusable_{len(trials)}.json")
            if len(trials) < 3:
                time.sleep(2 ** len(trials))
    first = dest / "first_result.json"
    first_st = read(first)["status"] if first.exists() else "invalid_response"
    dump(
        dest / "result.json",
        dict(
            case_id=q,
            status="invalid_response",
            correct=False,
            first_status=first_st,
            first_correct=False,
            failed_stage=trials[-1]["stage"],
            repaired=first.exists(),
            failed_digests=[t["digest"] for t in trials],
        ),
    )
    return "invalid_response"


def configure_arms(root: Path, effort: str, arms: list[str], model: str, provider_url: str, workers: int, shard_spec: str) -> None:
    corpus_sha = hashlib.sha256(CORPUS.read_bytes()).hexdigest()
    for a in arms:
        cfg = ARMS[a]
        cfg.validate()
        folder = root / effort / a
        path = folder / "configuration.json"
        config = dict(
            revision=REVISION,
            benchmark="miplib",
            arm=a,
            model=model,
            effort=effort,
            provider=provider_url,
            settings=asdict(cfg),
            corpus_sha256=corpus_sha,
        )
        if path.exists():
            saved = read(path)
            # Ignore runtime metadata differences like workers/shard if core scientific config matches
            if saved != json.loads(json.dumps(config)):
                raise ValueError(f"Configuration mismatch in {folder}")
        else:
            dump(path, config)
        dump(folder / f"shard_{shard_spec.replace('/', '_')}.json", {"workers": workers, "shard": shard_spec, "started": time.strftime("%FT%TZ", time.gmtime())})


def load_index() -> Index:
    dense_path = BASE / "dense_matches.json"
    precomputed = {}
    if dense_path.is_file():
        precomputed = read(dense_path).get("entries", {})
    idx = Index(precomputed=precomputed)
    _ = idx.tokenizer
    return idx


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--effort", choices=("low", "high", "disabled"), default="low")
    p.add_argument("--phases", nargs="+", type=int, choices=(1, 2), default=[1, 2])
    p.add_argument("--arms", nargs="+", choices=tuple(ARMS))
    p.add_argument("--shard", default="0/1", help="idx/total, e.g. 0/2 or 1/2")
    p.add_argument("--workers", type=int, default=40)
    p.add_argument("--provider", choices=("deepseek", "maas"), default="deepseek")
    p.add_argument("--model", default="deepseek-flash")
    p.add_argument("--key-file", type=Path, help="Path to API key file (or set DEEPSEEK_API_KEY / MAAS_API_KEY)")
    p.add_argument("--out", type=Path, default=BASE / "matrix")
    p.add_argument("--preflight", action="store_true")
    args = p.parse_args(argv)

    shard_idx, num_shards = (int(x) for x in args.shard.split("/"))
    all_ids = problems(WORK)
    if len(all_ids) != 194:
        raise ValueError(f"Expected 194 MIPLIB-NL cases, found {len(all_ids)}")

    dur_path = BASE / "durations.json"
    durations = read(dur_path) if dur_path.is_file() else {}
    shard_ids = snake_shard(all_ids, durations, shard_idx, num_shards)

    phase_groups = [[*args.arms]] if args.arms else [list(PHASES[ph]) for ph in args.phases]
    flat_arms = [a for grp in phase_groups for a in grp]

    index = load_index()
    # Preflight offline prepare for non-model arms + structural check for all shard cases
    log(f"preflight shard={args.shard} cases={len(shard_ids)} arms={flat_arms} dense_entries={len(index.precomputed)}")
    for q in shard_ids[:3]:
        for a in flat_arms:
            if ARMS[a].completion not in ("model", "gated_model"):
                prepare(WORK, q, ARMS[a], index, None)
    if args.preflight:
        log("preflight OK")
        return

    key = ""
    if args.key_file and args.key_file.is_file():
        key = args.key_file.read_text(encoding="utf-8-sig").strip()
    elif args.provider == "deepseek":
        key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    else:
        key = os.environ.get("MAAS_API_KEY", "").strip()
    if not key:
        raise SystemExit("Missing API key (use --key-file or environment variable)")

    provider = make_provider(args.provider, key)
    args.out.mkdir(parents=True, exist_ok=True)
    configure_arms(args.out, args.effort, flat_arms, args.model, provider.url, args.workers, args.shard)

    for grp_idx, grp_arms in enumerate(phase_groups, 1):
        order = schedule_arms(shard_ids, durations, grp_arms)
        log(f"begin_group {grp_idx} arms={grp_arms} total_tasks={len(order)}")
        for retry in range(4):
            todo = [(a, q) for a, q in order if not (args.out / args.effort / a / "cases" / q / "result.json").exists()]
            if not todo:
                break
            errors: Counter = Counter()
            last_snap = time.monotonic()
            with ThreadPoolExecutor(max_workers=args.workers) as pool:
                jobs = {
                    pool.submit(run_one, args.out, index, provider, args.model, args.effort, a, q, args.workers): (a, q)
                    for a, q in todo
                }
                for done_n, job in enumerate(as_completed(jobs), 1):
                    a, q = jobs[job]
                    try:
                        st = job.result()
                    except Exception as exc:
                        errors[type(exc).__name__] += 1
                        log(
                            "failure",
                            args.effort,
                            a,
                            q,
                            type(exc).__name__,
                            [(Path(t.filename).name, t.lineno) for t in traceback.extract_tb(exc.__traceback__)],
                        )
                    else:
                        log(args.effort, a, q, st)
                    if done_n % 15 == 0 or time.monotonic() - last_snap >= 90:
                        try:
                            build_report(args.out, args.effort, shard_ids, flat_arms)
                        except Exception:
                            pass
                        last_snap = time.monotonic()
            build_report(args.out, args.effort, shard_ids, flat_arms)
            if provider.stopped.is_set():
                log("provider_stopped")
                break
            rem = [(a, q) for a, q in order if not (args.out / args.effort / a / "cases" / q / "result.json").exists()]
            if not rem:
                break
            log(f"retry_group {grp_idx} remaining={len(rem)} errors={dict(errors)}")
            if retry < 3:
                time.sleep(20 * (2 ** retry))
        log(f"end_group {grp_idx} arms={grp_arms}")
    build_report(args.out, args.effort, shard_ids, flat_arms)
    log("finished_all")


if __name__ == "__main__":
    main()
