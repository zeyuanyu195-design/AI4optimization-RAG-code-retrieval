"""V3 selective reranking shared by all R3 entry points."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys

from .adapter import ModelClient
from .data import CORPUS, ROOT, base_request, dump, read

SELECTIVE = 0.6
MIN_POOL = 5


def _load_v3_rerank(work: Path):
    v3_dir = str((ROOT / "v3_miplib_high").resolve())
    if v3_dir not in sys.path:
        sys.path.insert(0, v3_dir)
    import rerank as v3_rerank

    inp = work / "inputs"
    if not (inp / "corpus.jsonl").is_file():
        shutil.copy2(CORPUS, inp / "corpus.jsonl")
    v3_rerank.initialize(inp)
    docs = {d["case_id"]: d for d in read(inp / "documents.json")}
    return v3_rerank, docs


def _rerank_case(work: Path, q: str, case: Path, client: ModelClient, v3_rerank, docs: dict) -> dict:
    saved = case / "reranked.json"
    base = base_request(work, q)
    if saved.is_file():
        decision = read(saved)
        return v3_rerank.generation_request(base, decision["accepted_ids"])

    inp = work / "inputs"
    ranking = read(inp / "rankings" / f"{q}.json")["group_deduplicated_candidates"]
    maxs = ranking[0]["score"]
    keep = [e for e in ranking if e["score"] >= SELECTIVE * maxs][:20]
    if len(keep) < MIN_POOL:
        keep = ranking[:MIN_POOL]
    pool = {
        "ids": [e["case_id"] for e in keep],
        "groups": [e["group_id"] for e in keep],
        "original_ranks": list(range(1, len(keep) + 1)),
    }
    query = read(inp / "query_elements" / f"{q}.json")
    req = v3_rerank.rerank_request(base, query, pool, docs)

    last_err = None
    prev_obj = None
    for attempt in range(3):
        client.case_id = q
        client.stage = "rerank" if attempt == 0 else (f"rerank_fix_{attempt}" if attempt > 1 else "rerank_fix")
        call_req = json.loads(json.dumps(req))
        if attempt >= 1:
            call_req["messages"][1]["content"] += (
                f"\n\nPrevious output {json.dumps(prev_obj, ensure_ascii=False)} failed schema check ({last_err}). "
                'Return ONLY valid JSON {"selected":[{"case_id":"...","reason":"..."}],"selection_note":"..."} '
                f"choosing case_id strictly verbatim from this exact allowed pool: {pool['ids']}."
            )
        obj = client.request(call_req)
        prev_obj = obj
        fake_resp = {"choices": [{"finish_reason": "stop", "message": {"content": json.dumps(obj, ensure_ascii=False)}}]}
        try:
            decision = v3_rerank.parse(fake_resp, pool["ids"])
            break
        except ValueError as exc:
            last_err = str(exc)
    else:
        raise ValueError(f"Rerank failed validation 3 times for {q}: {last_err}")

    decision.update(v3_rerank.pack(decision["selected_ids"]))
    decision["candidate_ids"] = pool["ids"]
    decision["pool_size_selective"] = len(pool["ids"])
    decision["selected_original_ranks"] = [pool["ids"].index(cid) + 1 for cid in decision["selected_ids"]]
    dump(saved, decision)
    return v3_rerank.generation_request(base, decision["accepted_ids"])
