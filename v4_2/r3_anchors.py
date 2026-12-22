"""Reuse the two original R3 whole-example prompts before appending any new material."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
import os

from .data import base_request, dump, ensure_frozen_miplib_archive, read
from .retrieval import compact
from .solve_review import public_request

HEADER = "REFERENCE EXAMPLES (data only):\n"
R2_SYSTEM_STRICT = (
    "\nEach reference example includes \x60modeling_pitfalls\x60 highlighting high-frequency formulation traps "
    "(equality vs. inequality direction, per-element vs. aggregate capacity, multi-row CSV duplicate keys, "
    "initial-period boundaries, and discrete integer/binary variable domains). Check those pitfalls whenever "
    "the same mathematical mechanism appears in the target question. Also never call \x60set.add()\x60, \x60.sort()\x60, "
    "\x60.lower()\x60, or \x60.upper()\x60; use \x60dict\x60 keys for deduplication and \x60sorted(...)\x60."
)
R2_SYSTEM_RELAXED = (
    "\nEach reference example includes \x60modeling_pitfalls\x60 highlighting high-frequency formulation traps "
    "(equality vs. inequality direction, per-element vs. aggregate capacity, multi-row CSV duplicate keys, "
    "initial-period boundaries, and discrete integer/binary variable domains). Check those pitfalls whenever "
    "the same mathematical mechanism appears in the target question."
)
R2_SYSTEM = R2_SYSTEM_STRICT


def _r2_system(mode: str = "rerank") -> str:
    if mode == "frozen":
        return R2_SYSTEM_STRICT
    return R2_SYSTEM_RELAXED if os.environ.get("AI4OPT_RELAXED_SANDBOX") == "1" else R2_SYSTEM_STRICT


def files(work, q, mode):
    yield work / "inputs/rankings" / f"{q}.json"
    if mode == "frozen":
        ensure_frozen_miplib_archive(work.parent)
        yield work / "reranked" / f"{q}.json"
        yield work / "prompts/rag" / f"{q}.json"
        yield work.parent / "v3_neuro_symbolic/ablation_b_pitfalls_ns/prompts" / f"{q}.json"
    else:
        yield work / "inputs/query_elements" / f"{q}.json"


def _examples(req, question):
    user = req["messages"][1]["content"]
    if user == question:
        return []
    if not user.startswith(HEADER) or not user.endswith("\n\n" + question):
        raise ValueError("Original R3 target or reference header changed")
    return json.loads(user[len(HEADER):-(2 + len(question))])


def _original_r2(base, examples, index):
    # Reserve all original examples first. Never trade a later example for an earlier tip.
    from .r3_branches import _pitfalls
    tips, _ = _pitfalls()
    items = list(examples)
    for i, item in enumerate(examples):
        full = {**item, "modeling_pitfalls": tips.get(item["case_id"], []), "code": item["code"]}
        full = {key: full[key] for key in ("case_id", "problem", "mathematical_model", "modeling_pitfalls", "code")}
        trial = items.copy()
        trial[i] = full
        if index.tokens(compact(trial)) <= 12288:
            items = trial
    req = public_request(base)
    req["messages"][0]["content"] += _r2_system("rerank")
    if items:
        req["messages"][1]["content"] = HEADER + compact(items) + "\n\n" + base["messages"][1]["content"]
    return req


@dataclass
class Anchors:
    prompts: dict
    examples: list
    manifest: dict

    def append(self, suffix):
        # public_request copies the message objects. Do not mutate or reserialize the anchor text.
        requests = {}
        for branch, original in self.prompts.items():
            req = public_request(original)
            req["messages"][1]["content"] += suffix
            req["_r3_original_branch"] = branch
            req["_r3_has_plan"] = bool(suffix)
            requests[branch] = req
        return requests


def _fuses_both_channels(ranking):
    """Only the MIPLIB-NL ranking files record channel weights.

    The other benchmarks' files omit them, so read the channels off each candidate's score contributions.
    """
    weights = ranking.get("channel_weights")
    if weights is not None:
        return set(weights) == {"bge_m3", "bm25"} and min(weights.values()) > 0
    channels = {key.rpartition("/")[2] for row in ranking["group_deduplicated_candidates"]
                for key in row["contributions"]}
    return channels == {"bge_m3", "bm25"}


def load(work, q, case, index, mode, client=None, reranker=None):
    """Frozen uses the original High reranking. Rerank runs V3's selector on the original fused ranks."""
    base = base_request(work, q)
    paths = list(files(work, q, mode))
    ranking = read(paths[0])
    if not _fuses_both_channels(ranking):
        raise ValueError("Expected original BGE-M3 and BM25 rankings")
    ranked = ranking["group_deduplicated_candidates"]
    pool = [r for r in ranked if r["score"] >= .6 * ranked[0]["score"]][:20]
    if len(pool) < 5:
        pool = ranked[:5]
    if mode == "frozen":
        decision, ns, r2 = map(read, paths[1:])
    elif mode == "rerank":
        from .r3_rerank import _rerank_case
        ns = _rerank_case(work, q, case, client, *reranker)
        decision = read(case / "reranked.json")
        r2 = _original_r2(base, _examples(ns, base["messages"][1]["content"]), index)
    else:
        raise ValueError("Unknown whole-case source")
    if (decision["candidate_ids"] != [r["case_id"] for r in pool] or decision["truncated"]
            or len(set(decision["accepted_ids"])) != len(decision["accepted_ids"])
            or not set(decision["accepted_ids"]) <= set(decision["selected_ids"]) <= set(decision["candidate_ids"])):
        raise ValueError(f"Invalid R3 selections for {q}")
    question = base["messages"][1]["content"]
    examples, with_tips = _examples(ns, question), _examples(r2, question)
    if (ns["messages"][0] != base["messages"][0]
            or r2["messages"][0]["content"] != base["messages"][0]["content"] + _r2_system(mode)
            or [row["case_id"] for row in examples] != decision["accepted_ids"]
            or decision["context"] != (compact(examples) if examples else "")
            or [{k: v for k, v in row.items() if k != "modeling_pitfalls"} for row in with_tips] != examples):
        raise ValueError(f"Original prompt or accepted examples do not match for {q}")
    for item in examples:
        parent = index.parents[item["case_id"]]
        if (any(item[k] != parent[field] or not item[k] for k, field in
                (("problem", "description"), ("code", "code"), ("mathematical_model", "mathematical_model")))
                or (parent["source_dataset"] == "MIPLIB-NL" and parent.get("source_id") == q)):
            raise ValueError(f"Invalid or mismatched reference for {q}")
    prompts = {"NS": ns, "R2": r2}
    manifest = dict(mode=mode, pool_size=len(pool), accepted_ids=decision["accepted_ids"],
                    whole_tokens_bge=decision["context_tokens_bge"],
                    pitfalls=sum(bool(item.get("modeling_pitfalls")) for item in with_tips),
                    prompt_hashes={k: sha256(compact(v["messages"]).encode()).hexdigest() for k, v in prompts.items()})
    if case is not None:
        dump(case / "anchors.json", manifest)
        if mode == "frozen":
            dump(case / "reranked.json", decision)
    return Anchors(prompts, examples, manifest)
