"""Public-input-only data helpers for V4.2. Never read test_set gold labels here."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import tarfile
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]
_INIT_LOCK = threading.Lock()
RUNS = {
    "miplib": ROOT / "v3_miplib_high",
    "logior": ROOT / "v3_hard_benchmarks/logior",
    "orbench": ROOT / "v3_hard_benchmarks/orbench",
    "lit_hard_100": ROOT / "v3_hard_benchmarks/lit_hard_100",
    "mamo": ROOT / "v3_hard_benchmarks/mamo",
    "optibench_sep": ROOT / "v3_hard_benchmarks/optibench_sep",
    "industryor": ROOT / "v3_cross_benchmarks/industryor",
    "optmath": ROOT / "v3_cross_benchmarks/optmath",
    "industryor_avail_84": (
        ROOT / "v3_avail_benchmarks/industryor_avail_84"
        if (ROOT / "v3_avail_benchmarks/industryor_avail_84").is_dir()
        else ROOT / "v3_avail_benchmarks/industryor_pure_81"
    ),
    "mamo_complexlp_avail_123": (
        ROOT / "v3_avail_benchmarks/mamo_complexlp_avail_123"
        if (ROOT / "v3_avail_benchmarks/mamo_complexlp_avail_123").is_dir()
        else ROOT / "v3_avail_benchmarks/mamo_complexlp_pure_113"
    ),
    "combined_avail_207": ROOT / "v3_avail_benchmarks/combined_avail_207",
    "industryor_pure_81": ROOT / "v3_avail_benchmarks/industryor_pure_81",
    "mamo_complexlp_pure_113": ROOT / "v3_avail_benchmarks/mamo_complexlp_pure_113",
    "combined_pure_194": ROOT / "v3_avail_benchmarks/combined_pure_194",
    "complexor": ROOT / "v3_new3_benchmarks/complexor_18",
    "nlp4lp": ROOT / "v3_new3_benchmarks/nlp4lp_242",
    "resocratic_pure_445": ROOT / "v3_new3_benchmarks/resocratic_pure_445",
}
CORPUS = (
    ROOT / "corpus_official/release_v3/corpus_v3.jsonl"
    if (ROOT / "corpus_official/release_v3/corpus_v3.jsonl").is_file()
    else ROOT / "data/corpus_v3.jsonl"
)
OUTPUT = ROOT / "analysis/v4_2"


def read(path: Path | str):
    return json.loads(Path(path).read_bytes())


def dump(path: Path | str, value):
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    body = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf8") as f:
        f.write(body)
        tmp = Path(f.name)
    tmp.replace(path)


def corpus(path: Path | None = None) -> list[dict]:
    src = CORPUS if path is None else Path(path)
    return [json.loads(line) for line in src.read_bytes().splitlines() if line.strip()]


def problems(work: Path | str) -> list[str]:
    return sorted(p.stem for p in (Path(work) / "inputs/query_elements").glob("*.json"))


def load_query(work: Path | str, qid: str) -> tuple[dict, dict]:
    if not qid or Path(qid).name != qid or ":" in qid:
        raise ValueError("Invalid question id")
    w = Path(work)
    ensure_frozen_miplib_archive(w.parent)
    query = read(w / "inputs/query_elements" / f"{qid}.json")
    choice = read(w / "reranked" / f"{qid}.json")
    return query, choice


def base_request(work: Path | str, qid: str) -> dict:
    request = read(Path(work) / "inputs/prompts_no_rag" / f"{qid}.json")
    messages = request["messages"]
    if [m["role"] for m in messages] != ["system", "user"]:
        raise ValueError("Expected V3 system and user prompts")
    return request


def ensure_shared_v3_inputs(work: Path | str) -> None:
    inp = Path(work) / "inputs"
    if not inp.is_dir():
        return
    docs_src = (
        CORPUS.with_name("documents_v3.json")
        if CORPUS.with_name("documents_v3.json").is_file()
        else ROOT / "data/documents_v3.json"
    )
    tok_src = ROOT / "v3_miplib_high/inputs/tokenizer.json"
    with _INIT_LOCK:
        for dst_name, src_path in (
            ("corpus.jsonl", CORPUS),
            ("documents.json", docs_src),
            ("tokenizer.json", tok_src),
        ):
            dst_p = inp / dst_name
            if not dst_p.is_file() and src_path.is_file():
                shutil.copy2(src_path, dst_p)


def ensure_frozen_miplib_archive(root: Path | str = ROOT) -> None:
    r = Path(root).resolve()
    archive = r / "v3_miplib_high/miplib_frozen_high_194.tar.xz"
    marker = r / "v3_miplib_high/reranked/.extracted_frozen_194_ok"
    if not archive.is_file() or (r / "v3_miplib_high/reranked/bppc8-02.json").is_file() or marker.is_file():
        return
    with _INIT_LOCK:
        if (r / "v3_miplib_high/reranked/bppc8-02.json").is_file() or marker.is_file():
            return
        with tarfile.open(archive, "r:xz") as tf:
            for member in tf.getmembers():
                target = (r / member.name).resolve()
                if not target.is_relative_to(r):
                    raise ValueError(f"Unsafe archive member path: {member.name}")
            tf.extractall(r)
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text("ok\n", encoding="utf-8")


def ensure_public_inputs(work: Path | str) -> None:
    w = Path(work)
    ensure_frozen_miplib_archive(w.parent)
    archive = w / "miplib_public_194.tar.xz"
    marker = w / "public/.extracted_194_ok"
    if not archive.is_file() or marker.is_file():
        return
    with _INIT_LOCK:
        if marker.is_file():
            return
        pub_root = (w / "public").resolve()
        pub_root.mkdir(parents=True, exist_ok=True)
        with tarfile.open(archive, "r:xz") as tf:
            for member in tf.getmembers():
                target = (pub_root / member.name).resolve()
                if not target.is_relative_to(pub_root):
                    raise ValueError(f"Unsafe archive member path: {member.name}")
            tf.extractall(pub_root)
        marker.write_text("ok\n", encoding="utf-8")
