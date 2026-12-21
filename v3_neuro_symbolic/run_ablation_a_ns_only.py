# -*- coding: utf-8 -*-
"""Audit all validated numerical optima in the High RAG arm, preserving the archived run."""
import collections, concurrent.futures as cf, json, pathlib, shutil, sys, threading, time

sys.stdout.reconfigure(encoding="utf-8")
HERE = pathlib.Path(__file__).resolve().parent
V3_HIGH = HERE.parent / "v3_miplib_high"
sys.path.insert(0, str(V3_HIGH))
sys.path.insert(0, str(HERE))

import runtime as rt
from response_cache import ResponseCache
import run_v3_high as drv
import verifier

WORK = HERE / "blind_v1" / "ablation_a_ns"
API_WORKERS = 10
SOLVE_WORKERS = 8
SOLVER_LIMIT = 3600


def active_code_path(qid: str) -> pathlib.Path:
    res = rt.read(V3_HIGH / "results/rag" / f"{qid}.json")
    arm = "rag_repair" if res.get("repaired") else "rag"
    return V3_HIGH / "generated_code" / arm / f"{qid}.py"


def cleanup_heavy(job_dir: pathlib.Path) -> None:
    for fn in ("build.json", "model.json"):
        p = job_dir / fn
        if p.exists():
            try:
                p.unlink()
            except OSError:
                pass


def evaluate_ns_code(item: dict, code_path: pathlib.Path, tag: str) -> dict:
    qid = item["id"]
    mpath = V3_HIGH / "inputs/public_input_manifests" / f"{qid}.json"
    jdir = WORK / "solve_jobs" / f"{tag}_{qid}"
    res = drv.code_eval.evaluate_code(
        code_path,
        jdir,
        item["gold"],
        SOLVER_LIMIT,
        drv.BUILD_LIMIT,
        input_manifest=str(mpath) if mpath.exists() else None,
        reference_kind=item["reference_kind"],
    )
    cleanup_heavy(jdir)
    return res


def main():
    rt.API_STOP.clear()
    WORK.mkdir(parents=True, exist_ok=True)
    cache = ResponseCache(WORK / "runs", rt.get_key(HERE.parent / "api_key.txt"))
    items = {it["id"]: it for it in drv.load_items()}

    # Never send a graded result file to an auditor, even for an infeasible reference.
    candidates = []
    for qid in sorted(items):
        orig = rt.read(V3_HIGH / "results/rag" / f"{qid}.json")
        public = verifier.audit_projection(orig)
        if public is not None:
            rt.save(WORK / "audit_inputs" / f"{qid}.json", public)
            candidates.append(qid)

    print(f"===== Phase 1: Blind Neuro-Symbolic Audit on {len(candidates)} optimal solved models =====", flush=True)
    t0 = time.time()
    audit_map = {}
    done = 0
    lock = threading.Lock()

    def audit_one(qid: str):
        out_p = WORK / "audits" / f"{qid}.json"
        if out_p.exists():
            return rt.read(out_p)
        try:
            res = verifier.verify_solved_model(
                qid,
                active_code_path(qid),
                WORK / "audit_inputs" / f"{qid}.json",
                cache,
                WORK,
            )
        except Exception as e:
            res = {"qid": qid, "ok": False, "error": str(e)[:400]}
        rt.save(out_p, res)
        return res

    with cf.ThreadPoolExecutor(max_workers=API_WORKERS) as pool:
        futs = {pool.submit(audit_one, q): q for q in candidates}
        for fut in cf.as_completed(futs):
            q = futs[fut]
            res = fut.result()
            with lock:
                audit_map[q] = res
                done += 1
                if done % 10 == 0 or done == len(candidates):
                    flagged_so_far = sum(
                        1 for r in audit_map.values() if r.get("ok") and not (r.get("audit") or {}).get("verified", True)
                    )
                    print(f"  audited {done}/{len(candidates)} ({time.time()-t0:.0f}s) | flagged={flagged_so_far}", flush=True)

    flagged = [
        q for q in candidates
        if audit_map[q].get("ok") and not (audit_map[q].get("audit") or {}).get("verified", True)
    ]
    print(f"===== Audit complete: {len(flagged)}/{len(candidates)} flagged with concrete counterexamples =====", flush=True)

    # Phase 2: Generate counterexample-guided revised models for flagged items
    print(f"===== Phase 2: Counterexample-Guided Model Repair ({len(flagged)} items) =====", flush=True)
    (WORK / "repaired_code").mkdir(parents=True, exist_ok=True)

    def gen_repair(qid: str):
        rpath = WORK / "repaired_code" / f"{qid}.py"
        if rpath.exists():
            return
        try:
            prev_code = active_code_path(qid).read_text(encoding="utf-8", errors="replace")
            orig = rt.read(V3_HIGH / "results/rag" / f"{qid}.json")
            robj = (orig.get("solver") or {}).get("objective")
            aud_entry = audit_map[qid]
            issues = (aud_entry.get("audit") or {}).get("issues") or []
            sym_w = (aud_entry.get("symbolic") or {}).get("symbolic_warnings") or []
            req = verifier.semantic_counterexample_repair_request(
                qid, prev_code, robj, issues, sym_w, V3_HIGH / "prompts/rag" / f"{qid}.json"
            )
            resp = drv.call_api_cached(
                cache, req, WORK / "runs/ns_repair_responses" / f"{qid}.json", f"ns_repair {qid}"
            )
            v = rt.parse_response(resp["choices"][0]["message"]["content"])
            if isinstance(v, dict) and isinstance(v.get("code"), str) and v["code"].strip():
                rpath.write_text(v["code"], encoding="utf-8")
        except Exception as e:
            print(f"  gen_repair error on {qid}: {str(e)[:200]}", flush=True)

    with cf.ThreadPoolExecutor(max_workers=API_WORKERS) as pool:
        list(pool.map(gen_repair, flagged))

    # Phase 3: Solve repaired models with 8-worker / 3600s HiGHS (+ 1 syntax fix if needed);
    # NS accepts a validated optimum. R2 separately performs the CEGAR recheck.
    print(f"===== Phase 3: Solving {len(flagged)} revised models (8 workers / {SOLVER_LIMIT}s) =====", flush=True)
    (WORK / "results").mkdir(parents=True, exist_ok=True)

    # First copy all 194 baseline v3_rag results; flagged ones will be updated if revised model solves validly
    for qid in items:
        dest = WORK / "results" / f"{qid}.json"
        if not dest.exists():
            shutil.copy2(V3_HIGH / "results/rag" / f"{qid}.json", dest)

    t_solve = time.time()
    sdone = 0

    def solve_revised(qid: str):
        dest = WORK / "results" / f"{qid}.json"
        cur = rt.read(dest)
        if cur.get("ns_evaluated"):
            return qid, cur["status"], cur["correct"]
        it = items[qid]
        rpath = WORK / "repaired_code" / f"{qid}.py"
        if not rpath.exists():
            cur["ns_evaluated"] = True
            cur["ns_kept_original"] = True
            rt.save(dest, cur)
            return qid, cur["status"], cur["correct"]

        res_new = evaluate_ns_code(it, rpath, "ns1")
        if res_new["status"] in ("invalid_code", "invalid_model", "code_build_timeout"):
            err_txt = res_new.get("error") or res_new.get("reason") or str(res_new["status"])
            fix_req = drv.repair_request(
                qid,
                rpath.read_text(encoding="utf-8"),
                err_txt + "\nReminder: Do NOT use set.add(), .sort(), .lower(), .upper(), nested def, lambda, while, or >20000 vars.",
            )
            resp2 = drv.call_api_cached(
                cache, fix_req, WORK / "runs/ns_syntax_fix" / f"{qid}.json", f"ns_synfix {qid}"
            )
            v2 = rt.parse_response(resp2["choices"][0]["message"]["content"])
            if isinstance(v2, dict) and isinstance(v2.get("code"), str) and v2["code"].strip():
                rpath2 = WORK / "repaired_code" / f"{qid}_b.py"
                rpath2.write_text(v2["code"], encoding="utf-8")
                res_new = evaluate_ns_code(it, rpath2, "ns2")

        if verifier.audit_projection(res_new) is not None:
            out_rec = {
                "case_id": qid,
                "arm": "rag_ns",
                "gold": it["gold"],
                "ns_evaluated": True,
                "ns_repaired": True,
                "prev_status": cur["status"],
                **res_new,
            }
            rt.save(dest, out_rec)
            return qid, out_rec["status"], out_rec["correct"]
        else:
            cur["ns_evaluated"] = True
            cur["ns_kept_original"] = True
            cur["ns_rejected_status"] = res_new["status"]
            rt.save(dest, cur)
            return qid, cur["status"], cur["correct"]

    with cf.ThreadPoolExecutor(max_workers=SOLVE_WORKERS) as pool:
        futs = {pool.submit(solve_revised, q): q for q in flagged}
        for fut in cf.as_completed(futs):
            q, st, ok = fut.result()
            with lock:
                sdone += 1
                print(f"  [{time.time()-t_solve:5.0f}s] solved {sdone}/{len(flagged)}: {q} -> {st} (correct={ok})", flush=True)

    # Final summary vs v3_rag and no_rag
    rn = {q: rt.read(V3_HIGH / "results/no_rag" / f"{q}.json") for q in items}
    rr_old = {q: rt.read(V3_HIGH / "results/rag" / f"{q}.json") for q in items}
    rr_ns = {q: rt.read(WORK / "results" / f"{q}.json") for q in items}

    tp_flag = sum(not rr_old[q]["correct"] for q in flagged)
    fp_flag = sum(bool(rr_old[q]["correct"]) for q in flagged)
    summary = {
        "n_audited_optimal": len(candidates),
        "audited_ids": candidates,
        "n_flagged": len(flagged),
        "true_positive_flags": tp_flag,
        "false_positive_flags": fp_flag,
        "no_rag_correct": sum(bool(rn[q].get("correct")) for q in items),
        "v3_rag_before_ns_correct": sum(bool(rr_old[q].get("correct")) for q in items),
        "v3_rag_after_ns_correct": sum(bool(rr_ns[q].get("correct")) for q in items),
        "v3_rag_after_ns_statuses": dict(collections.Counter(rr_ns[q]["status"] for q in items)),
        "fixed_ids": [q for q in items if (not rr_old[q].get("correct")) and rr_ns[q].get("correct")],
        "regressed_ids": [q for q in items if rr_old[q].get("correct") and (not rr_ns[q].get("correct"))],
    }
    rt.save(WORK / "ablation_a_summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
