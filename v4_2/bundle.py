"""Build self-contained V4.2 planning & code transfer bundles for remote 40-core Linux servers.

Fixes the v4_fix1 omission in mip_plan_bundle.py by exporting sanitized whole-case `context`
(only case_id, problem, mathematical_model, code) AND content-hashed precomputed BGE-M3 +
semantic_fallback (cos >= 0.68) retrieval matches, so remote servers need neither PyTorch nor
BGE-M3 weights while running full Hybrid (anchor1 + local) and V3 whole-case controls identically.
"""
from __future__ import annotations

import argparse
from gzip import GzipFile
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import tarfile
import tempfile

from . import REVISION
from .data import CORPUS, OUTPUT, ROOT, RUNS, dump, load_query, problems, read
from .planner import make_plan
from .retrieval import Index, text_key

BASE = Path("v3_miplib_high")
CORPUS_REL = Path("corpus_official/release_v3/corpus_v3.jsonl")
CORPUS_FIELDS = ("case_id", "group_id", "source_dataset", "five_elements")
CTX_FIELDS = ("case_id", "problem", "mathematical_model", "code")
CODE_MODULES = (
    "v4_2/__init__.py",
    "v4_2/data.py",
    "v4_2/mechanisms.py",
    "v4_2/consistency.py",
    "v4_2/solve_review.py",
    "v4_2/planner.py",
    "v4_2/retrieval.py",
    "v4_2/pipeline.py",
    "v4_2/adapter.py",
    "v4_2/bundle.py",
    "v4_2/matrix_runner.py",
    "v4_2/report.py",
    "v4_2/diagnose.py",
)
SENSITIVE = re.compile(
    r"\bsk[-_][a-z0-9_-]{12,}|api[_-]?key|authorization|access_token|refresh_token"
    r"|Bearer\s+[a-z0-9_.-]{12,}|private key|secret|password|\bgold\b|reference_objective"
    r"|reference_value|solver_result",
    re.IGNORECASE,
)


def _check_clean(value, name: str) -> None:
    if isinstance(value, dict):
        for k, v in value.items():
            _check_clean(k, name)
            _check_clean(v, name)
    elif isinstance(value, list):
        for item in value:
            _check_clean(item, name)
    elif isinstance(value, str) and SENSITIVE.search(value):
        raise ValueError(f"Possible private/gold data in {name}")


def _encode(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n").encode("utf8")


def precompute_dense_matches(work: Path = RUNS["miplib"], semantic_threshold: float = 0.68) -> dict:
    """Compute content-hashed BGE-M3 + BM25 + blank semantic fallback matches locally."""
    from v4_modeling.dense import Dense

    dense = Dense()
    idx = Index(dense=dense)
    ids = problems(work)
    table: dict[str, dict] = {}
    stats = {"cases": len(ids), "tasks": 0, "semantic_fallbacks": 0, "blanks_remaining": 0}
    for qid in ids:
        query, choice = load_query(work, qid)
        question = read(work / "inputs/prompts_no_rag" / f"{qid}.json")["messages"][1]["content"]
        plan = make_plan(query, question, split=True)
        matched = idx.search(
            plan["tasks"],
            choice,
            scope="library",
            per_task=2,
            exclude_sources=(),
            semantic_threshold=semantic_threshold,
        )
        for row in matched:
            stats["tasks"] += 1
            if row["hits"] and row["hits"][0].get("match") == "semantic_fallback":
                stats["semantic_fallbacks"] += 1
            elif not row["hits"] and row.get("reason") == "no_supported_match":
                stats["blanks_remaining"] += 1
            key = text_key(row["field"], row["text"])
            # Store compact hit info keyed by content hash
            table[key] = {
                "labels": row["labels"],
                "hits": row["hits"],
                **({"reason": row["reason"]} if "reason" in row else {}),
            }
    return {"revision": REVISION, "semantic_threshold": semantic_threshold, "stats": stats, "entries": table}


def _sanitize_reranked(raw_choice: dict, available_cases: set[str]) -> dict:
    accepted = list(raw_choice.get("accepted_ids", []))
    candidates = list(raw_choice.get("candidate_ids", []))
    if not (set(accepted) <= available_cases and set(candidates) <= available_cases):
        raise ValueError("Missing retrieval case in corpus")
    raw_ctx = raw_choice.get("context") or "[]"
    parsed = json.loads(raw_ctx) if isinstance(raw_ctx, str) else raw_ctx
    clean_ctx = []
    for ex in parsed:
        cid = ex.get("case_id", "")
        if cid not in available_cases:
            raise ValueError(f"Unknown case_id in context: {cid}")
        clean_ctx.append({k: ex[k] for k in CTX_FIELDS if k in ex})
    return {
        "accepted_ids": accepted,
        "candidate_ids": candidates,
        "context": json.dumps(clean_ctx, ensure_ascii=False, separators=(",", ":")),
    }


def _pack_tar(members: list[tuple[str, bytes]], output: Path) -> dict:
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        archive = Path(tmp) / output.name
        with archive.open("wb") as raw, GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=5, mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode="w") as tar:
                for name, data in members:
                    entry = tarfile.TarInfo(name)
                    entry.size = len(data)
                    entry.mode = 0o600
                    tar.addfile(entry, BytesIO(data))
        digest = sha256(archive.read_bytes()).hexdigest()
        archive.replace(output)
    output.with_name(output.name + ".sha256").write_bytes(f"{digest}  {output.name}\n".encode())
    return {"archive": str(output), "bytes": output.stat().st_size, "sha256": digest}


def build_bundles(out_dir: Path = OUTPUT / "transfer", with_dense: bool = True) -> dict:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Precompute content-hashed dense matches locally (uses existing bge_cache.sqlite)
    dense_path = OUTPUT / "miplib194/dense_matches.json"
    if with_dense:
        dense_obj = precompute_dense_matches(RUNS["miplib"], semantic_threshold=0.68)
        dump(dense_path, dense_obj)
    elif not dense_path.is_file():
        raise FileNotFoundError(f"Missing {dense_path}; run with --with-dense")
    else:
        dense_obj = read(dense_path)

    # 2. Pack sanitized planning inputs + whole-case anchor contexts + dense_matches + durations
    corpus_rows = []
    for line in CORPUS.read_bytes().splitlines():
        if line.strip():
            row = json.loads(line)
            corpus_rows.append({k: row[k] for k in CORPUS_FIELDS})
    _check_clean(corpus_rows, str(CORPUS_REL))
    available = {r["case_id"] for r in corpus_rows}

    plan_members: list[tuple[str, bytes]] = [
        (CORPUS_REL.as_posix(), b"".join(_encode(r) for r in corpus_rows)),
        ("analysis/v4_2/miplib194/dense_matches.json", _encode(dense_obj)),
    ]
    durations_src = ROOT / "analysis/v4_modeling/miplib194/durations.json"
    if durations_src.is_file():
        plan_members.append(("analysis/v4_2/miplib194/durations.json", durations_src.read_bytes()))

    ids = problems(RUNS["miplib"])
    if len(ids) != 194:
        raise ValueError(f"Expected 194 MIPLIB-NL cases, found {len(ids)}")

    anchor_count = 0
    for qid in ids:
        for sub in ("inputs/prompts_no_rag", "inputs/query_elements"):
            rel = (BASE / sub / f"{qid}.json").as_posix()
            raw = (ROOT / rel).read_bytes()
            _check_clean(json.loads(raw), rel)
            plan_members.append((rel, raw))
        rank_rel = (BASE / "reranked" / f"{qid}.json").as_posix()
        raw_choice = json.loads((ROOT / rank_rel).read_bytes())
        sanitized = _sanitize_reranked(raw_choice, available)
        if json.loads(sanitized["context"]):
            anchor_count += 1
        _check_clean(sanitized, rank_rel)
        plan_members.append((rank_rel, _encode(sanitized)))

    if anchor_count != 193:
        raise ValueError(f"Expected 193 whole-case anchors, got {anchor_count}")

    plans_info = _pack_tar(plan_members, out_dir / "plans_v4_2.tar.gz")

    # 3. Pack V4.2 code bundle
    code_members: list[tuple[str, bytes]] = []
    for rel in CODE_MODULES:
        p = ROOT / rel
        code_members.append((rel, p.read_bytes()))
    code_info = _pack_tar(code_members, out_dir / "code_v4_2.tar.gz")

    return {
        "plans": plans_info,
        "code": code_info,
        "dense_stats": dense_obj["stats"],
        "anchors_verified": anchor_count,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=OUTPUT / "transfer")
    p.add_argument("--skip-dense", action="store_true")
    args = p.parse_args()
    print(json.dumps(build_bundles(args.out, with_dense=not args.skip_dense), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
