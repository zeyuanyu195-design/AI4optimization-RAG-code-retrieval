# -*- coding: utf-8 -*-
"""Round-2 Autonomous Refinement (`round2_cegar_refined`):
Preserves Round-1 2x2 ablation untouched, and tests two principled improvements diagnosed from Round-1:
  1. CEGAR Monotonic Re-Verification Gate + Strict Direct-Violation Counterexample Semantics:
     - Auditor ONLY flags direct violations on SOL / CSV data (objective recomputation mismatch, constraint
       violation on SOL, fractional values on discrete count variables, artificial penalty slack activation,
       multi-row CSV scalar-dict overwrite, or degenerate collapse) — forbidding speculative 'maybe relaxing
       gives a lower cost' false flags that degraded eil33-2 and neos-3611447-jijia in Round 1.
     - Re-executes the executable `audit_model()` unit test on the repaired solution `SOL_new`: a revised
       model is accepted ONLY if it solves to Optimal AND strictly reduces/eliminates the executable issues!
  2. Compact-Formulation & AST-Safe Build Recovery on the 17 Build-Blocked Items (`invalid_code` / `invalid_model` / `code_build_timeout`).
"""
import collections, concurrent.futures as cf, json, math, pathlib, shutil, sys, threading, time

sys.stdout.reconfigure(encoding="utf-8")
HERE = pathlib.Path(__file__).resolve().parent
V3_HIGH = HERE.parent / "v3_miplib_high"
sys.path.insert(0, str(V3_HIGH))
sys.path.insert(0, str(HERE))

import runtime as rt
from response_cache import ResponseCache
import run_v3_high as drv
import verifier

PF_BASE = HERE / "ablation_pitfalls_only_194/results"
WB_OLD = HERE / "ablation_b_pitfalls_ns"
WORK = HERE / "blind_v1" / "round2_cegar_refined"
INP = V3_HIGH / "inputs"

API_WORKERS = 10
SOLVE_WORKERS = 8
SOLVER_LIMIT = 3600

STRICT_AUDIT_SYSTEM = """You are a strict, zero-false-positive neuro-symbolic verification engine (CEGAR auditor) for LP/MILP models.
You are given:
1. TARGET QUESTION (problem statement and input CSV/JSON schema previews)
2. CANDIDATE MODEL CODE (`build_model.py` — read variable naming AND inspect CSV parsing logic)
3. SYMBOLIC DIAGNOSTICS & SOLUTION SUMMARY (`REPORTED_OBJ`, fractional values in `SOL`, unread CSV columns, multi-row CSV keys, and sample `SOL` entries)

Write a Python function `def audit_model():` (with NO arguments) that executes against the FULL sanitized input files (`read_csv`, `read_csv_rows`, `read_json`), `SOL` (`dict[var_name, float]`), and `REPORTED_OBJ` (`float`).
Return ONLY JSON `{"code": "..."}` where `audit_model()` returns:
`{"verified": bool, "issues": [{"category": "variable|constraint|objective", "rule": "exact stated requirement", "counterexample": "concrete numerical/CSV proof"}]}`

STRICT DIRECT-VIOLATION RULES (CRITICAL — NEVER SPECULATE!):
You may set `verified = False` ONLY if your Python code numerically proves at least one of these 5 DIRECT violations:
1. **Objective Recomputation Mismatch or Artificial Penalty Slack**:
   - Recompute the true business objective directly from the raw CSVs on `SOL`. Flag if `abs(recomputed_obj - REPORTED_OBJ) > max(0.02, 1e-5 * abs(REPORTED_OBJ))`.
   - Also flag if `build_model.py` invented unstated artificial Big-M slack/unserved penalty variables that are nonzero in `SOL` (inflating `REPORTED_OBJ` by >= 1e5 instead of satisfying the real constraints)!
2. **Direct Constraint Violation on `SOL`**:
   - Recompute every stated constraint from raw CSVs on `SOL`; flag if violated by `> 1e-4 * max(1.0, abs(rhs))`.
3. **Discrete Count Integrality Violation on `SOL`**:
   - Check every variable family representing indivisible physical counts/choices in the TARGET QUESTION (e.g., how many vehicles, batches, equipment units, workers, packages, slabs, binary selections): flag if `abs(SOL[v] - round(SOL[v])) > 1e-4`!
4. **CSV Multi-Row Overwrite or Ignored Cost/Bound Column**:
   - Check raw CSV rows from scratch! If a key column (e.g. `option_id`, `item_id`, `arc_id`) appears in MULTIPLE rows of a CSV (e.g., an option unlocked by multiple candidate packages) and `build_model.py` overwrote a scalar dict `d[k] = v` instead of collecting all rows (restricting or losing valid couplings), prove it by citing two colliding CSV rows!
   - Also flag if a relevant numeric cost/bound/limit column or row 0 of a headerless CSV was ignored.
5. **Degenerate Model Collapse**:
   - Flag if `len(SOL) <= 2` on a multi-row instance.

FORBIDDEN FALSE POSITIVES (MUST RETURN `verified = True` IN THESE CASES!):
- **NEVER speculate** that removing standard variable nonnegativity (`>= 0`), changing set-partitioning `=` to covering `>=`, or shifting fixed timetable patterns earlier might yield a lower cost when `SOL` is feasible and `recomputed_obj == REPORTED_OBJ`!
- **NEVER require** matching variable counts or auxiliary variable names; compact/reduced equivalent formulations are 100% VALID.

Sandbox globals inside `audit_model()`: `SOL`, `REPORTED_OBJ`, `read_csv`, `read_csv_rows`, `read_json`, `parse_literal`.
Allowed builtins: `range` (<=200000), `len, sum, min, max, abs, round, int, float, str, bool, enumerate, zip, list, tuple, dict, set, sorted, any, all, isinstance`.
Allowed methods: `append, extend, items, keys, values, get, update, copy, add, split, strip, replace, startswith, endswith, lower, upper`.
NO `import`, `lambda`, `while`, `with`, or `class` (`try/except` and helper `def` ARE allowed inside `audit_model()`)."""


def active_pitfalls_code(qid: str) -> pathlib.Path:
    d = rt.read(PF_BASE / f"{qid}.json")
    arm = "generated_code_L1" if d.get("repaired_L1") else "generated_code"
    return WB_OLD / arm / f"{qid}.py"


def cleanup_heavy(jdir: pathlib.Path) -> None:
    for fn in ("build.json", "model.json"):
        fp = jdir / fn
        if fp.exists():
            try:
                fp.unlink()
            except OSError:
                pass


def eval_code(it: dict, code_path: pathlib.Path, tag: str) -> dict:
    qid = it["id"]
    mpath = INP / "public_input_manifests" / f"{qid}.json"
    jdir = WORK / "solve_jobs" / f"{tag}_{qid}"
    res = drv.code_eval.evaluate_code(
        code_path,
        jdir,
        it["gold"],
        SOLVER_LIMIT,
        drv.BUILD_LIMIT,
        input_manifest=str(mpath) if mpath.exists() else None,
        reference_kind=it["reference_kind"],
    )
    cleanup_heavy(jdir)
    return res


def strict_verify_one(qid: str, code_path: pathlib.Path, sol_json_path: pathlib.Path, cache) -> dict:
    out_p = WORK / "strict_audits" / f"{qid}.json"
    if out_p.exists():
        return rt.read(out_p)
    code_text = code_path.read_text(encoding="utf-8", errors="replace")
    sol_data = rt.read(sol_json_path)
    sym = verifier.symbolic_static_audit(qid, code_text, sol_data)
    q_txt = drv.base_prompt(qid)["messages"][1]["content"]

    user_payload = (
        f"{q_txt}\n\n"
        f"CANDIDATE MODEL CODE (`build_model.py`):\n```python\n{code_text[:18000]}\n```\n\n"
        f"SYMBOLIC DIAGNOSTICS & SOLUTION SUMMARY:\n{json.dumps(sym, ensure_ascii=False, indent=2)}\n\n"
        'Write `def audit_model():` following STRICT DIRECT-VIOLATION RULES and return ONLY JSON `{"code": "..."}`.'
    )
    req = drv.enforce_high_reasoning({
        "model": "deepseek-flash",
        "messages": [
            {"role": "system", "content": STRICT_AUDIT_SYSTEM},
            {"role": "user", "content": user_payload},
        ],
        "max_tokens": 131072,
        "stream": True,
        "stream_options": {"include_usage": True},
        "response_format": {"type": "json_object"},
    })
    try:
        resp = drv.call_api_cached(cache, req, WORK / "runs/strict_audit_resp" / f"{qid}.json", f"saudit {qid}")
        parsed = verifier.safe_parse(resp["choices"][0]["message"]["content"])
        audit_py = WORK / "strict_audit_scripts" / f"{qid}.py"
        audit_py.parent.mkdir(parents=True, exist_ok=True)
        audit_py.write_text(parsed["code"], encoding="utf-8")
        exec_res = verifier.run_audit_subprocess(
            audit_py, sol_json_path, WORK / "strict_audit_exec" / f"{qid}.json", qid
        )
        if not exec_res.get("ok"):
            fix_req = drv.enforce_high_reasoning({
                "model": "deepseek-flash",
                "messages": [
                    {"role": "system", "content": STRICT_AUDIT_SYSTEM},
                    {
                        "role": "user",
                        "content": user_payload
                        + f"\n\nYour previous audit_model() failed with: {exec_res.get('error')}\nPREVIOUS CODE:\n{parsed['code'][:8000]}\nReturn corrected JSON {{\"code\": \"...\"}}.",
                    },
                ],
                "max_tokens": 131072,
                "stream": True,
                "stream_options": {"include_usage": True},
                "response_format": {"type": "json_object"},
            })
            resp2 = drv.call_api_cached(cache, fix_req, WORK / "runs/strict_audit_fix" / f"{qid}.json", f"saudit_fix {qid}")
            parsed2 = verifier.safe_parse(resp2["choices"][0]["message"]["content"])
            audit_py.write_text(parsed2["code"], encoding="utf-8")
            exec_res = verifier.run_audit_subprocess(
                audit_py, sol_json_path, WORK / "strict_audit_exec" / f"{qid}.json", qid
            )
        res = {"qid": qid, "symbolic": sym, **exec_res}
    except Exception as e:
        res = {"qid": qid, "ok": False, "error": str(e)[:400], "symbolic": sym}
    rt.save(out_p, res)
    return res


def compact_build_repair_request(qid: str, prev_code: str, status: str, err_text: str) -> dict:
    prompt_p = WB_OLD / "prompts" / f"{qid}.json"
    base = rt.read(prompt_p) if prompt_p.exists() else drv.base_prompt(qid)
    req = json.loads(json.dumps(base))
    guidance = (
        f"\n\nYour previous attempt failed during model construction/validation with `{status}`:\n"
        f"ERROR: {err_text[:1000]}\n\n"
        f"PREVIOUS CODE:\n{prev_code[:13000]}\n\n"
        "TARGETED FIX INSTRUCTIONS:\n"
        "1. STRICT SANDBOX WHITELIST: NEVER call `.sort()` (use `arr = sorted(arr)`), `set.add()` (use `dict` keys `seen[k] = 1`), `.lower()` / `.upper()`, `int('1.0')` (use `int(round(float(val)))` when parsing integer strings that may have `.0`), or `read_csv` on ragged/variable-length rows (use `read_csv_rows` for ragged tables)!\n"
        "2. STRICT MODEL SIZE & BUILD SPEED (`<= 20,000` variables, `<= 100,000` constraints, `<= 60s` build): If your previous code hit `Model size limit` or `code_build_timeout`, avoid full Cartesian-product variables! Only create variables for valid/admissible pairs present in the input tables, aggregate symmetric or flow variables where exact, or use a compact polynomial-size formulation that fits strictly within 20,000 variables and 100,000 constraints.\n"
        'Return ONLY JSON `{"code": "..."}`.'
    )
    req["messages"][1]["content"] = base["messages"][1]["content"] + guidance
    return drv.enforce_high_reasoning(req)


def main():
    rt.API_STOP.clear()
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "results").mkdir(parents=True, exist_ok=True)
    cache = ResponseCache(WORK / "runs", rt.get_key(HERE.parent / "api_key.txt"))
    items = {it["id"]: it for it in drv.load_items()}

    # Seed Round-2 results from archived pitfalls_only (87/194)
    for qid in sorted(items):
        dst = WORK / "results" / f"{qid}.json"
        if not dst.exists():
            shutil.copy2(PF_BASE / f"{qid}.json", dst)

    pf_records = {qid: rt.read(PF_BASE / f"{qid}.json") for qid in items}

    # ------------------------------------------------------------------
    # Track 1: Compact/AST Build Recovery on the 17 build-failed items
    # ------------------------------------------------------------------
    build_failed_qids = [
        q for q, d in sorted(pf_records.items())
        if d["status"] in ("invalid_code", "invalid_model", "code_build_timeout")
    ]
    print(f"===== [Round 2 - Track 1] Compact/Syntax Build Recovery on {len(build_failed_qids)} build-blocked items =====", flush=True)

    def recover_build_code(qid: str):
        out_py = WORK / "recovered_build_code" / f"{qid}.py"
        if out_py.exists():
            return
        out_py.parent.mkdir(parents=True, exist_ok=True)
        d = pf_records[qid]
        prev_code = active_pitfalls_code(qid).read_text(encoding="utf-8", errors="replace")
        err_txt = str(d.get("error") or d.get("reason") or d["status"])
        try:
            req = compact_build_repair_request(qid, prev_code, d["status"], err_txt)
            resp = drv.call_api_cached(cache, req, WORK / "runs/build_rec_1" / f"{qid}.json", f"brec1 {qid}")
            v = verifier.safe_parse(resp["choices"][0]["message"]["content"])
            if isinstance(v, dict) and isinstance(v.get("code"), str) and v["code"].strip():
                out_py.write_text(v["code"], encoding="utf-8")
        except Exception as e:
            print(f"  brec1 error {qid}: {str(e)[:180]}", flush=True)

    with cf.ThreadPoolExecutor(max_workers=API_WORKERS) as pool:
        list(pool.map(recover_build_code, build_failed_qids))

    # ------------------------------------------------------------------
    # Track 2: audit each valid optimum without exposing grading fields to the auditor.
    # ------------------------------------------------------------------
    opt_qids = []
    for q, record in sorted(pf_records.items()):
        public = verifier.audit_projection(record)
        if public is not None:
            rt.save(WORK / "audit_inputs" / f"{q}.json", public)
            opt_qids.append(q)
    print(f"===== [Round 2 - Track 2] Strict Direct-Violation Audit on {len(opt_qids)} solved optimal models =====", flush=True)
    t_aud = time.time()
    aud_done = 0
    lock = threading.Lock()
    strict_audits = {}

    with cf.ThreadPoolExecutor(max_workers=API_WORKERS) as pool:
        futs = {
            pool.submit(strict_verify_one, q, active_pitfalls_code(q), WORK / "audit_inputs" / f"{q}.json", cache): q
            for q in opt_qids
        }
        for fut in cf.as_completed(futs):
            q = futs[fut]
            res = fut.result()
            with lock:
                strict_audits[q] = res
                aud_done += 1
                if aud_done % 15 == 0 or aud_done == len(opt_qids):
                    fl = sum(
                        1 for r in strict_audits.values()
                        if r.get("ok") and not (r.get("audit") or {}).get("verified", True)
                    )
                    print(f"  strict_audit {aud_done}/{len(opt_qids)} ({time.time()-t_aud:.0f}s) | flagged={fl}", flush=True)

    flagged_qids = [
        q for q in opt_qids
        if strict_audits[q].get("ok") and not (strict_audits[q].get("audit") or {}).get("verified", True)
    ]
    print(f"===== Strict audit flagged {len(flagged_qids)}/{len(opt_qids)} candidates =====", flush=True)

    # Generate counterexample repairs for flagged_qids
    def gen_cegar_repair(qid: str):
        rpath = WORK / "cegar_repaired_code" / f"{qid}.py"
        if rpath.exists():
            return
        rpath.parent.mkdir(parents=True, exist_ok=True)
        prev_code = active_pitfalls_code(qid).read_text(encoding="utf-8", errors="replace")
        robj = pf_records[qid]["solver"]["objective"]
        aud_entry = strict_audits[qid]
        issues = (aud_entry.get("audit") or {}).get("issues") or []
        sym_w = (aud_entry.get("symbolic") or {}).get("symbolic_warnings") or []
        try:
            req = verifier.semantic_counterexample_repair_request(
                qid, prev_code, robj, issues, sym_w, WB_OLD / "prompts" / f"{qid}.json"
            )
            resp = drv.call_api_cached(cache, req, WORK / "runs/cegar_rep" / f"{qid}.json", f"cegar_rep {qid}")
            v = verifier.safe_parse(resp["choices"][0]["message"]["content"])
            if isinstance(v, dict) and isinstance(v.get("code"), str) and v["code"].strip():
                rpath.write_text(v["code"], encoding="utf-8")
        except Exception as e:
            print(f"  cegar_rep error {qid}: {str(e)[:180]}", flush=True)

    with cf.ThreadPoolExecutor(max_workers=API_WORKERS) as pool:
        list(pool.map(gen_cegar_repair, flagged_qids))

    # ------------------------------------------------------------------
    # Phase 3: 8-Worker / 3600s Solve + CEGAR Re-Verification Gate
    # ------------------------------------------------------------------
    solve_tasks = [("build_rec", q) for q in build_failed_qids] + [("cegar", q) for q in flagged_qids]
    print(f"===== [Round 2 - Phase 3] Solving {len(solve_tasks)} refined candidates (8 workers / {SOLVER_LIMIT}s) =====", flush=True)
    t_sol = time.time()
    s_done = 0

    def solve_candidate(task):
        mode, qid = task
        dest = WORK / "results" / f"{qid}.json"
        cur = rt.read(dest)
        if cur.get("r2_done"):
            return mode, qid, cur["status"], cur.get("correct")
        it = items[qid]

        if mode == "build_rec":
            cpath = WORK / "recovered_build_code" / f"{qid}.py"
            if not cpath.exists():
                cur["r2_done"] = True
                rt.save(dest, cur)
                return mode, qid, cur["status"], cur.get("correct")
            res_new = eval_code(it, cpath, "br1")
            if res_new["status"] in ("invalid_code", "invalid_model", "code_build_timeout"):
                err_txt = str(res_new.get("error") or res_new.get("reason") or res_new["status"])
                req2 = compact_build_repair_request(qid, cpath.read_text(encoding="utf-8"), res_new["status"], err_txt)
                try:
                    resp2 = drv.call_api_cached(cache, req2, WORK / "runs/build_rec_2" / f"{qid}.json", f"brec2 {qid}")
                    v2 = verifier.safe_parse(resp2["choices"][0]["message"]["content"])
                    if isinstance(v2, dict) and isinstance(v2.get("code"), str) and v2["code"].strip():
                        cpath2 = WORK / "recovered_build_code" / f"{qid}_b.py"
                        cpath2.write_text(v2["code"], encoding="utf-8")
                        res_new = eval_code(it, cpath2, "br2")
                except Exception:
                    pass
            # Replace build-failed status if new code built validly (even solver_not_optimal is strictly better than invalid_code!)
            if res_new["status"] not in ("invalid_code", "invalid_model", "code_build_timeout", "solver_error"):
                out_rec = {
                    "case_id": qid,
                    "arm": "round2_cegar_refined",
                    "gold": it["gold"],
                    "r2_done": True,
                    "r2_mode": "build_recovery",
                    "prev_status": cur["status"],
                    **res_new,
                }
                rt.save(dest, out_rec)
                return mode, qid, out_rec["status"], out_rec.get("correct")
            cur["r2_done"] = True
            rt.save(dest, cur)
            return mode, qid, cur["status"], cur.get("correct")

        else:  # mode == "cegar"
            cpath = WORK / "cegar_repaired_code" / f"{qid}.py"
            if not cpath.exists():
                cur["r2_done"] = True
                rt.save(dest, cur)
                return mode, qid, cur["status"], cur.get("correct")
            res_new = eval_code(it, cpath, "cg1")
            active_new_py = cpath
            if res_new["status"] in ("invalid_code", "invalid_model", "code_build_timeout"):
                err_txt = str(res_new.get("error") or res_new.get("reason") or res_new["status"])
                req2 = compact_build_repair_request(qid, cpath.read_text(encoding="utf-8"), res_new["status"], err_txt)
                try:
                    resp2 = drv.call_api_cached(cache, req2, WORK / "runs/cegar_synfix" / f"{qid}.json", f"cgsyn {qid}")
                    v2 = verifier.safe_parse(resp2["choices"][0]["message"]["content"])
                    if isinstance(v2, dict) and isinstance(v2.get("code"), str) and v2["code"].strip():
                        cpath2 = WORK / "cegar_repaired_code" / f"{qid}_b.py"
                        cpath2.write_text(v2["code"], encoding="utf-8")
                        res_new = eval_code(it, cpath2, "cg2")
                        active_new_py = cpath2
                except Exception:
                    pass

            public = verifier.audit_projection(res_new)
            if public is not None:
                # Recheck the revised solution with the same public projection as the initial audit.
                new_sol_p = WORK / "cegar_new_sol" / f"{qid}.json"
                rt.save(new_sol_p, public)
                n_sol_vars = len(public["solver"]["solution"])
                old_issues = (strict_audits[qid].get("audit") or {}).get("issues") or []
                code_txt_new = active_new_py.read_text(encoding="utf-8", errors="replace")
                sym_new = verifier.symbolic_static_audit(qid, code_txt_new, public)
                q_txt = drv.base_prompt(qid)["messages"][1]["content"]
                re_payload = (
                    f"{q_txt}\n\nCANDIDATE MODEL CODE (`build_model.py`):\n```python\n{code_txt_new[:18000]}\n```\n\n"
                    f"SYMBOLIC DIAGNOSTICS & SOLUTION SUMMARY:\n{json.dumps(sym_new, ensure_ascii=False, indent=2)}\n\n"
                    'Write `def audit_model():` following STRICT DIRECT-VIOLATION RULES and return ONLY JSON `{"code": "..."}`.'
                )
                re_req = drv.enforce_high_reasoning({
                    "model": "deepseek-flash",
                    "messages": [{"role": "system", "content": STRICT_AUDIT_SYSTEM}, {"role": "user", "content": re_payload}],
                    "max_tokens": 131072,
                    "stream": True,
                    "stream_options": {"include_usage": True},
                    "response_format": {"type": "json_object"},
                })
                accepted = False
                try:
                    re_resp = drv.call_api_cached(cache, re_req, WORK / "runs/cegar_recheck_resp" / f"{qid}.json", f"recheck {qid}")
                    re_parsed = verifier.safe_parse(re_resp["choices"][0]["message"]["content"])
                    re_py = WORK / "strict_audit_scripts" / f"{qid}_recheck.py"
                    re_py.write_text(re_parsed["code"], encoding="utf-8")
                    re_exec = verifier.run_audit_subprocess(re_py, new_sol_p, WORK / "strict_audit_exec" / f"{qid}_recheck.json", qid)
                    if re_exec.get("ok"):
                        new_aud = re_exec["audit"]
                        if new_aud.get("verified") or len(new_aud.get("issues", [])) < len(old_issues):
                            if n_sol_vars > 2 or len((cur.get("solver") or {}).get("solution") or {}) <= 2:
                                accepted = True
                except Exception:
                    pass

                if accepted:
                    out_rec = {
                        "case_id": qid,
                        "arm": "round2_cegar_refined",
                        "gold": it["gold"],
                        "r2_done": True,
                        "r2_mode": "cegar_accepted",
                        "prev_status": cur["status"],
                        **res_new,
                    }
                    rt.save(dest, out_rec)
                    return mode, qid, out_rec["status"], out_rec.get("correct")

            cur["r2_done"] = True
            cur["r2_mode"] = "cegar_rejected_kept_original"
            rt.save(dest, cur)
            return mode, qid, cur["status"], cur.get("correct")

    with cf.ThreadPoolExecutor(max_workers=SOLVE_WORKERS) as pool:
        futs = [pool.submit(solve_candidate, t) for t in solve_tasks]
        for fut in cf.as_completed(futs):
            mode, qid, st, ok = fut.result()
            with lock:
                s_done += 1
                print(f"  [{time.time()-t_sol:5.0f}s] {s_done}/{len(solve_tasks)} ({mode}) {qid:22s} -> {st} (correct={ok})", flush=True)

    # Final Round-2 Summary
    tp_flags = [q for q in flagged_qids if not pf_records[q]["correct"]]
    fp_flags = [q for q in flagged_qids if pf_records[q]["correct"]]
    final_map = {q: rt.read(WORK / "results" / f"{q}.json") for q in items}
    rn = {q: rt.read(V3_HIGH / "results/no_rag" / f"{q}.json") for q in items}
    rr = {q: rt.read(V3_HIGH / "results/rag" / f"{q}.json") for q in items}

    ok_r2 = sum(bool(d.get("correct")) for d in final_map.values())
    fp_nor = [q for q in items if (not rn[q].get("correct")) and final_map[q].get("correct")]
    fn_nor = [q for q in items if rn[q].get("correct") and (not final_map[q].get("correct"))]
    lo = min(len(fp_nor), len(fn_nor))
    n_fl = len(fp_nor) + len(fn_nor)
    p_val = min(1.0, 2.0 * sum(math.comb(n_fl, i) for i in range(lo + 1)) / (2 ** n_fl)) if n_fl else 1.0

    # Also compute CEGAR-only (without Track 1 build recovery) so 2x2 table has exact gated L2 number too!
    cegar_only_ok = 0
    for q in items:
        d = final_map[q]
        if d.get("r2_mode") == "build_recovery":
            cegar_only_ok += bool(pf_records[q].get("correct"))
        else:
            cegar_only_ok += bool(d.get("correct"))

    report = {
        "round2_cegar_plus_pitfalls_only": {
            "n": 194,
            "correct": cegar_only_ok,
            "accuracy_pct": round(100.0 * cegar_only_ok / 194, 2),
            "delta_vs_pitfalls_only_87": cegar_only_ok - 87,
            "delta_vs_v3_rag_82": cegar_only_ok - 82,
            "delta_vs_no_rag_69": cegar_only_ok - 69,
        },
        "round2_full_cegar_plus_build_recovery": {
            "n": 194,
            "correct": ok_r2,
            "accuracy_pct": round(100.0 * ok_r2 / 194, 2),
            "delta_vs_pitfalls_only_87": ok_r2 - 87,
            "delta_vs_v3_rag_82": ok_r2 - 82,
            "delta_vs_no_rag_69": ok_r2 - 69,
            "flips_vs_no_rag": {"pos": len(fp_nor), "neg": len(fn_nor), "two_sided_p": round(p_val, 6)},
            "statuses": dict(collections.Counter(d["status"] for d in final_map.values())),
            "gained_over_pitfalls_87": [q for q in items if (not pf_records[q].get("correct")) and final_map[q].get("correct")],
            "lost_vs_pitfalls_87": [q for q in items if pf_records[q].get("correct") and (not final_map[q].get("correct"))],
        },
        "strict_audit_precision_recall": {
            "audited_n": len(opt_qids),
            "audited_ids": opt_qids,
            "flagged_n": len(flagged_qids),
            "true_positives": len(tp_flags),
            "false_positives": len(fp_flags),
            "tp_ids": tp_flags,
            "fp_ids": fp_flags,
        },
    }
    rt.save(WORK / "round2_report.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
