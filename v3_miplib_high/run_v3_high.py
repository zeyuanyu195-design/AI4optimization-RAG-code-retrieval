# -*- coding: utf-8 -*-
"""v3 RAG corpus (305 entries) evaluation on MIPLIB-NL (194q) with deepseek-flash reasoning_effort='high'.

Identical pipeline to v2.1:
  A. Selective RAG: rerank pool filtered to fused score >= 0.6 x top score (min 5, max 20)
  B. Build-error feedback loop: invalid_code / invalid_model / code_build_timeout -> 1 repair round
  C. Post-hoc & pre-gen abstention diagnostics logged in report.json

Model: deepseek-flash, thinking enabled, reasoning_effort='high' across ALL calls (rerank, no_rag, rag, repair).
Solver: SciPy/HiGHS, 8 concurrent workers, 3600s per question.
"""
import argparse, collections, concurrent.futures as cf, json, os, re, sys, time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import runtime as rt
import api_transport
from response_cache import ResponseCache
import rerank
import code_eval

WORK = ROOT
INP = WORK / "inputs"
REASONING_EFFORT = "high"
API_WORKERS = 32
SOLVE_WORKERS = 8
SOLVER_LIMIT = 3600
BUILD_LIMIT = 60
SELECTIVE = 0.6
MIN_POOL = 5
PENDING = {"api_error", "invalid_rerank", "solver_error", "interrupted"}
V21_LOW_RAG, V21_LOW_NOR = 82, 78


def load_items():
    items = rt.read(INP / "test_set.json")
    out = []
    for it in items:
        try:
            gold = float(it["gold"])
        except Exception:
            gold = None
        out.append({
            "id": it["id"],
            "gold": gold,
            "raw_gold": it["gold"],
            "reference_kind": it.get("reference_kind") or "finite_objective",
        })
    return out


def enforce_high_reasoning(req):
    req["model"] = "deepseek-flash"
    req["thinking"] = {"type": "enabled"}
    req["reasoning_effort"] = REASONING_EFFORT
    return req


def call_api_cached(cache, req, dest, label):
    enforce_high_reasoning(req)
    for attempt in range(6):
        if dest.exists():
            return rt.read(dest)
        try:
            response = cache.get(req, dest)
            if response["choices"][0]["finish_reason"] != "stop":
                raise ValueError("did not finish normally: " + str(response["choices"][0].get("finish_reason")))
            return response
        except rt.FatalAPI:
            raise
        except (rt.TransientAPI, Exception) as e:
            if isinstance(e, ValueError):
                raise
            time.sleep(min(180, 6 * 2 ** attempt))
            print(f"  retry {attempt+1} {label}: {str(e)[:140]}", flush=True)
    raise RuntimeError("exhausted retries: " + label)


def purge_cache(rel_sub):
    base = WORK / "runs"
    for sub in (Path(rel_sub), Path("cache_receipts") / rel_sub, Path("cache_requests") / rel_sub):
        p = base / sub
        if p.exists():
            p.unlink()


def run_with_retries(items, fn, label, passes=4, workers=API_WORKERS):
    pending = list(items)
    for p in range(passes):
        if not pending:
            return
        fails = []
        done = 0
        t0 = time.time()
        with cf.ThreadPoolExecutor(max_workers=workers) as pool:
            futs = {pool.submit(fn, it): it for it in pending}
            for fut in cf.as_completed(futs):
                it = futs[fut]
                try:
                    fut.result()
                except Exception as e:
                    fails.append((it, e))
                done += 1
                if done % 20 == 0 or done == len(pending):
                    print(f"{label} {done}/{len(pending)} (pass {p+1}, {time.time()-t0:.0f}s, fails={len(fails)})", flush=True)
        if fails:
            for it, e in fails[:10]:
                print(f"  {label} fail {str(it)[:70]}: {str(e)[:140]}", flush=True)
            print(f"{label}: {len(fails)} failed -> retry pass {p+2}/{passes}", flush=True)
        pending = [it for it, _ in fails]


def base_prompt(qid):
    req = rt.read(INP / "prompts_no_rag" / (qid + ".json"))
    return enforce_high_reasoning(req)


# ---------------------------------------------------------------- rerank
def phase_rerank(a):
    items = load_items()
    rerank.initialize(INP)
    docs = {d["case_id"]: d for d in rt.read(INP / "documents.json")}
    cache = ResponseCache(WORK / "runs", rt.get_key(Path(a.key_file)))
    (WORK / "reranked").mkdir(parents=True, exist_ok=True)

    def one(item):
        qid = item["id"]
        dest = WORK / "reranked" / (qid + ".json")
        if dest.exists():
            return
        ranking = rt.read(INP / "rankings" / (qid + ".json"))["group_deduplicated_candidates"]
        maxs = ranking[0]["score"]
        keep = [e for e in ranking if e["score"] >= SELECTIVE * maxs][:20]
        if len(keep) < MIN_POOL:
            keep = ranking[:MIN_POOL]
        pool = {
            "ids": [e["case_id"] for e in keep],
            "groups": [e["group_id"] for e in keep],
            "original_ranks": list(range(1, len(keep) + 1)),
        }
        base = base_prompt(qid)
        query = rt.read(INP / "query_elements" / (qid + ".json"))
        req = enforce_high_reasoning(rerank.rerank_request(base, query, pool, docs))
        response = call_api_cached(cache, req, WORK / "runs" / "rerank_responses" / (qid + ".json"), "rerank " + qid)
        decision = rerank.parse(response, pool["ids"])
        decision.update(rerank.pack(decision["selected_ids"]))
        decision["candidate_ids"] = pool["ids"]
        decision["pool_size_selective"] = len(pool["ids"])
        decision["selected_original_ranks"] = [pool["ids"].index(cid) + 1 for cid in decision["selected_ids"]]
        rt.save(dest, decision)

    def one_retry(item):
        try:
            return one(item)
        except ValueError:
            purge_cache(Path("rerank_responses") / (item["id"] + ".json"))
            raise

    run_with_retries(items, one_retry, "rerank", workers=a.api_workers)
    sizes = [json.load(open(WORK / "reranked" / (it["id"] + ".json"), encoding="utf-8")).get("pool_size_selective") for it in items]
    sizes = [s for s in sizes if s is not None]
    empty_sel = sum(1 for it in items if not json.load(open(WORK / "reranked" / (it["id"] + ".json"), encoding="utf-8")).get("accepted_ids"))
    print(f"rerank complete; pool mean/min/max: {round(sum(sizes)/len(sizes),1)}/{min(sizes)}/{max(sizes)}; empty selections: {empty_sel}/194", flush=True)


# ---------------------------------------------------------------- generate
def phase_generate(a):
    items = load_items()
    rerank.initialize(INP)
    cache = ResponseCache(WORK / "runs", rt.get_key(Path(a.key_file)))
    for arm in ("no_rag", "rag"):
        (WORK / "generated_code" / arm).mkdir(parents=True, exist_ok=True)
        (WORK / "prompts" / arm).mkdir(parents=True, exist_ok=True)

    def one(arm_item):
        arm, item = arm_item
        qid = item["id"]
        code_path = WORK / "generated_code" / arm / (qid + ".py")
        if code_path.exists():
            return
        base = base_prompt(qid)
        if arm == "rag":
            dec = rt.read(WORK / "reranked" / (qid + ".json"))
            req = enforce_high_reasoning(rerank.generation_request(base, dec["accepted_ids"]))
        else:
            req = enforce_high_reasoning(json.loads(json.dumps(base)))
        rt.save(WORK / "prompts" / arm / (qid + ".json"), req)
        response = call_api_cached(cache, req, WORK / "runs" / "responses" / arm / (qid + ".json"), f"gen {arm} {qid}")
        v = rt.parse_response(response["choices"][0]["message"]["content"])
        if not isinstance(v, dict) or set(v) != {"code"} or not isinstance(v["code"], str) or not v["code"].strip():
            raise ValueError("expected code string")
        code_path.write_text(v["code"], encoding="utf-8")

    def one_retry(arm_item):
        arm, item = arm_item
        try:
            return one(arm_item)
        except ValueError:
            purge_cache(Path("responses") / arm / (item["id"] + ".json"))
            raise

    jobs = [(arm, it) for arm in ("no_rag", "rag") for it in items]
    run_with_retries(jobs, one_retry, "generate", workers=a.api_workers)
    print("generate complete", flush=True)


# ---------------------------------------------------------------- solve (+ feedback loop)
def repair_request(qid, code, error_text):
    base = base_prompt(qid)
    req = json.loads(json.dumps(base))
    req["messages"][1]["content"] = (
        base["messages"][1]["content"]
        + "\n\nYour previous attempt returned code that failed with:\nERROR:\n"
        + error_text[:1200]
        + "\n\nPREVIOUS CODE:\n"
        + code[:12000]
        + '\n\nReturn ONLY the corrected JSON {"code": "..."}, fixing the reported error.'
    )
    return enforce_high_reasoning(req)


def evaluate(item, arm, code_path, tag):
    mpath = INP / "public_input_manifests" / (item["id"] + ".json")
    return code_eval.evaluate_code(
        code_path,
        WORK / "solve_jobs" / arm / (tag + "_" + item["id"]),
        item["gold"],
        SOLVER_LIMIT,
        BUILD_LIMIT,
        input_manifest=str(mpath) if mpath.exists() else None,
        reference_kind=item["reference_kind"],
    )


def phase_solve(a):
    items = load_items()
    cache = ResponseCache(WORK / "runs", rt.get_key(Path(a.key_file)))
    (WORK / "results").mkdir(parents=True, exist_ok=True)
    jobs = []
    for arm in ("no_rag", "rag"):
        (WORK / "results" / arm).mkdir(parents=True, exist_ok=True)
        for it in items:
            dest = WORK / "results" / arm / (it["id"] + ".json")
            code_path = WORK / "generated_code" / arm / (it["id"] + ".py")
            if dest.exists() and json.load(open(dest, encoding="utf-8"))["status"] not in PENDING:
                continue
            if not code_path.exists():
                continue
            jobs.append((arm, it, code_path, dest))

    def one(job):
        arm, it, code_path, dest = job
        try:
            result = evaluate(it, arm, code_path, "a")
            if result["status"] in ("invalid_code", "invalid_model", "code_build_timeout"):
                error_text = (
                    result.get("error")
                    or result.get("reason")
                    or json.dumps({k: v for k, v in result.items() if k not in ("solver",)}, default=str)
                )
                code = code_path.read_text(encoding="utf-8", errors="replace")
                req = repair_request(it["id"], code, error_text)
                response = call_api_cached(
                    cache, req, WORK / "runs" / "repair_responses" / arm / (it["id"] + ".json"), f"repair {arm} {it['id']}"
                )
                v = rt.parse_response(response["choices"][0]["message"]["content"])
                if isinstance(v, dict) and set(v) == {"code"} and isinstance(v["code"], str) and v["code"].strip():
                    rpath = WORK / "generated_code" / (arm + "_repair") / (it["id"] + ".py")
                    rpath.parent.mkdir(parents=True, exist_ok=True)
                    rpath.write_text(v["code"], encoding="utf-8")
                    result2 = evaluate(it, arm, rpath, "b")
                    result2["repaired"] = True
                    result2["first_status"] = result["status"]
                    result = result2
        except Exception as e:
            result = {"status": "solver_error", "correct": False, "error": str(e)[:600]}
        rt.save(dest, {"case_id": it["id"], "arm": arm, "gold": it["gold"], **result})
        return arm, result["status"]

    t0 = time.time()
    done = 0
    statuses = collections.Counter()
    with cf.ThreadPoolExecutor(max_workers=a.solve_workers) as pool:
        futs = [pool.submit(one, j) for j in jobs]
        for f in cf.as_completed(futs):
            arm, st = f.result()
            statuses[arm + "/" + st] += 1
            done += 1
            if done % 25 == 0 or done == len(jobs):
                print(f"solve {done}/{len(jobs)} ({time.time()-t0:.0f}s) {dict(statuses)}", flush=True)
    print("solve complete:", dict(statuses), flush=True)


# ---------------------------------------------------------------- report
NEG = re.compile(r"no candidate|none of the|no (?:close|strong|suitable)|captures? (?:neither|no)", re.I)


def phase_report(a):
    items = load_items()
    out = {}
    per_arm = {}
    for arm in ("no_rag", "rag"):
        rows = {}
        for it in items:
            p = WORK / "results" / arm / (it["id"] + ".json")
            if p.exists():
                rows[it["id"]] = json.load(open(p, encoding="utf-8"))
        per_arm[arm] = rows
        correct = sum(1 for d in rows.values() if d.get("correct"))
        statuses = collections.Counter(d.get("status") for d in rows.values())
        repairs = sum(1 for d in rows.values() if d.get("repaired"))
        repairs_ok = sum(1 for d in rows.values() if d.get("repaired") and d.get("correct"))
        out[arm] = {
            "n": len(rows),
            "correct": correct,
            "accuracy_pct": round(100.0 * correct / max(1, len(rows)), 2),
            "statuses": dict(statuses),
            "repairs": repairs,
            "repairs_correct": repairs_ok,
        }

    flip_pos, flip_neg, both_ok, both_fail = [], [], [], []
    rule = 0
    negq = []
    for it in items:
        qid = it["id"]
        if qid not in per_arm["no_rag"] or qid not in per_arm["rag"]:
            continue
        nor_ok = bool(per_arm["no_rag"][qid].get("correct"))
        rag_ok = bool(per_arm["rag"][qid].get("correct"))
        if not nor_ok and rag_ok:
            flip_pos.append(qid)
        elif nor_ok and not rag_ok:
            flip_neg.append(qid)
        elif nor_ok and rag_ok:
            both_ok.append(qid)
        else:
            both_fail.append(qid)
        rp = WORK / "reranked" / (qid + ".json")
        neg = bool(NEG.search(json.load(open(rp, encoding="utf-8")).get("selection_note", "") or "")) if rp.exists() else False
        rule += (nor_ok if neg else rag_ok)
        if neg:
            negq.append(qid)

    report = {
        "config": {
            "corpus": "v3 (305 official + paper DSL entries)",
            "model": "deepseek-flash",
            "reasoning_effort": REASONING_EFFORT,
            "solver": "SciPy/HiGHS",
            "solve_workers": a.solve_workers,
            "solver_limit_seconds": SOLVER_LIMIT,
        },
        "arms": out,
        "paired": {
            "rag_minus_no_rag": out["rag"]["correct"] - out["no_rag"]["correct"],
            "flip_positive_count": len(flip_pos),
            "flip_negative_count": len(flip_neg),
            "both_correct": len(both_ok),
            "both_failed": len(both_fail),
            "flip_positive_ids": flip_pos,
            "flip_negative_ids": flip_neg,
        },
        "abstention_rule": {"rule_correct": rule, "negative_notes": len(negq)},
        "reference_v21_low": {"rag": V21_LOW_RAG, "no_rag": V21_LOW_NOR},
    }
    rt.save(WORK / "report.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True, choices=["rerank", "generate", "solve", "report", "api_only", "all"])
    ap.add_argument("--key-file", default=str(Path(r"D:\AI4optimization\api_key.txt")))
    ap.add_argument("--api-workers", type=int, default=API_WORKERS)
    ap.add_argument("--solve-workers", type=int, default=SOLVE_WORKERS)
    a = ap.parse_args()
    if a.phase == "all":
        phases = ["rerank", "generate", "solve", "report"]
    elif a.phase == "api_only":
        phases = ["rerank", "generate"]
    else:
        phases = [a.phase]
    for p in phases:
        t0 = time.time()
        print(f"===== [v3 miplib high] PHASE {p} =====", flush=True)
        globals()["phase_" + p](a)
        print(f"===== {p} done in {time.time()-t0:.0f}s =====", flush=True)


if __name__ == "__main__":
    main()
