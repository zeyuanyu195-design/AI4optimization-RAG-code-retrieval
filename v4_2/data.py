"""Public-input-only data helpers for V4.2. Never read test_set gold labels here."""
from __future__ import annotations

import json
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RUNS = {
    "miplib": ROOT / "v3_miplib_high",
    "logior": ROOT / "v3_hard_benchmarks/logior",
    "orbench": ROOT / "v3_hard_benchmarks/orbench",
    "mamo": ROOT / "v3_hard_benchmarks/mamo",
    "optibench_sep": ROOT / "v3_hard_benchmarks/optibench_sep",
    "industryor": ROOT / "v3_cross_benchmarks/industryor",
    "optmath": ROOT / "v3_cross_benchmarks/optmath",
    "industryor_avail_84": ROOT / "v3_avail_benchmarks/industryor_avail_84",
    "mamo_complexlp_avail_123": ROOT / "v3_avail_benchmarks/mamo_complexlp_avail_123",
    "combined_avail_207": ROOT / "v3_avail_benchmarks/combined_avail_207",
    "industryor_pure_81": ROOT / "v3_avail_benchmarks/industryor_pure_81",
    "mamo_complexlp_pure_113": ROOT / "v3_avail_benchmarks/mamo_complexlp_pure_113",
    "combined_pure_194": ROOT / "v3_avail_benchmarks/combined_pure_194",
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
    query = read(w / "inputs/query_elements" / f"{qid}.json")
    choice = read(w / "reranked" / f"{qid}.json")
    return query, choice


def base_request(work: Path | str, qid: str) -> dict:
    request = read(Path(work) / "inputs/prompts_no_rag" / f"{qid}.json")
    messages = request["messages"]
    if [m["role"] for m in messages] != ["system", "user"]:
        raise ValueError("Expected V3 system and user prompts")
    return request
