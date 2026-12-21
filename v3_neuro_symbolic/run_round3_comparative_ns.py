# -*- coding: utf-8 -*-
"""Round-3 (`round3_comparative_ns`):
Operationalizes Paper §3.2 (Neuro-Symbolic Verification for Gold-Free Candidate Selection & Synthesis):
Given two independently generated RAG candidates on the same local machine (8w / 3600s):
  - Candidate A: `v3_rag + NS` (83/194)
  - Candidate B: `v3_rag + Pitfalls + CEGAR + Build Recovery` (88/194)
Selection & Synthesis Protocol (100% blind to gold answers):
  1. Solver Certificate Dominance: if one candidate has a proven HiGHS certificate (`optimal` or `infeasible`)
     and the other failed build or timed out (`solver_not_optimal`), select the proven certificate.
  2. Agreement: if both solved to the same optimal objective (|z_A - z_B| <= tol), select Candidate B.
  3. Disagreement (`z_A != z_B`): since two optimal values on the same problem prove at least one formulation
     has a semantic bug, run a Sandboxed Comparative Python Auditor (`audit_pair()`) over (SOL_A, OBJ_A, CODE_A)
     and (SOL_B, OBJ_B, CODE_B) + raw CSVs to return `{"verdict": "A" | "B" | "REPAIR", "reason": ..., "issues": ...}`.
     If verdict == "REPAIR", synthesize a merged/fixed `build_model()` resolving both models' bugs and solve in HiGHS!
"""
import argparse, ast, builtins, collections, concurrent.futures as cf, json, math, os, pathlib, shutil, subprocess, sys, time

sys.stdout.reconfigure(encoding="utf-8")
HERE = pathlib.Path(__file__).resolve().parent
V3_HIGH = HERE.parent / "v3_miplib_high"
sys.path.insert(0, str(V3_HIGH))
sys.path.insert(0, str(HERE))

import runtime as rt
from response_cache import ResponseCache
from public_inputs import loaders
import run_v3_high as drv
import verifier
from r3_sources import BRANCH, program

# Fresh runs must not reuse historical, reference-kind-filtered audit caches.
RUN_ROOT = HERE / "blind_v1"
CAND_A_DIR = RUN_ROOT / BRANCH["NS"] / "results"
CAND_B_DIR = RUN_ROOT / BRANCH["R2"] / "results"
WORK = RUN_ROOT / BRANCH["R3"]
INP = V3_HIGH / "inputs"
SOLVER_LIMIT = 3600

PAIR_AUDIT_SYSTEM = """You are a neuro-symbolic arbiter comparing TWO candidate LP/MILP formulations (Model A and Model B) that produced DIFFERENT optimal objective values (`OBJ_A != OBJ_B`) on the exact same TARGET QUESTION and input CSV files.
Because `OBJ_A != OBJ_B`, mathematically AT LEAST ONE of the two models (or both) misformulated the TARGET QUESTION!

You are given:
1. TARGET QUESTION (problem description and CSV schemas)
2. MODEL A CODE (`CODE_A`), `OBJ_A`, and `SOL_A` summary
3. MODEL B CODE (`CODE_B`), `OBJ_B`, and `SOL_B` summary

Write a Python function `def audit_pair():` (no arguments) that executes against the FULL sanitized input files (`read_csv`, `read_csv_rows`, `read_json`), `SOL_A`, `OBJ_A`, `SOL_B`, and `OBJ_B`.
Return ONLY JSON `{"code": "..."}` where `audit_pair()` returns:
`{"verdict": "A" | "B" | "REPAIR", "reason": "concise proof of why A wins, B wins, or BOTH violate the question", "issues": [{"target": "A|B|BOTH", "counterexample": "exact numerical/structural proof"}]}`

DECISION RULES:
1. Compare EVERY difference between `CODE_A` and `CODE_B` (variable integrality/bounds, invented artificial slack/penalty variables, equality `=` vs inequality `<=`/`>=`, CSV parsing, objective terms, off-by-one index ranges) against the exact wording of the TARGET QUESTION and full CSVs!
2. In `audit_pair()`, numerically evaluate the true constraints and true objective on `SOL_A` and `SOL_B`:
   - If Model A faithfully satisfies every requirement of the TARGET QUESTION (e.g., zero unstated artificial penalty slack, exact integrality, exact constraints & objective) while Model B has a bug (e.g., activated artificial Big-M slack, relaxed integer variables, wrong sign/constraint, or dummy collapse), return `"verdict": "A"`.
   - Conversely, if Model B faithfully satisfies every requirement while Model A has a bug, return `"verdict": "B"`.
   - ONLY return `"verdict": "REPAIR"` when BOTH `SOL_A` and `SOL_B` demonstrably violate a stated requirement of the TARGET QUESTION (e.g., both collapsed to dummy/relaxed solutions or both missed a constraint/bound)!
3. Predefined globals inside `audit_pair()`: `SOL_A`, `OBJ_A`, `SOL_B`, `OBJ_B`, `read_csv`, `read_csv_rows`, `read_json`, `parse_literal`.
   Allowed builtins: `range` (<=200000), `len, sum, min, max, abs, round, int, float, str, bool, enumerate, zip, list, tuple, dict, set, sorted, any, all, isinstance`.
   Allowed methods: `append, extend, items, keys, values, get, update, copy, add, split, strip, replace, startswith, endswith, lower, upper`.
   NO `import`, `lambda`, `while`, `with`, or `class` (`try/except` and helper `def` ARE allowed)."""


def get_code_a(qid: str) -> pathlib.Path:
    return program(RUN_ROOT, qid, "NS", rt.read(CAND_A_DIR / f"{qid}.json"))


def get_code_b(qid: str) -> pathlib.Path:
    return program(RUN_ROOT, qid, "R2", rt.read(CAND_B_DIR / f"{qid}.json"))


def run_pair_audit_code(code_str: str, sol_a: dict, obj_a: float, sol_b: dict, obj_b: float, qid: str) -> dict:
    tree = ast.parse(code_str)
    banned = (
        ast.Import, ast.ImportFrom, ast.ClassDef, ast.AsyncFunctionDef, ast.Await,
        ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal, ast.While, ast.With,
        ast.AsyncWith, ast.Lambda, ast.Delete,
    )
    safe_names = {
        "range", "len", "sum", "min", "max", "abs", "round", "int", "float", "str", "bool",
        "enumerate", "zip", "list", "tuple", "dict", "set", "sorted", "any", "all", "isinstance",
        "SOL_A", "OBJ_A", "SOL_B", "OBJ_B",
    }
    methods = {
        "append", "extend", "items", "keys", "values", "get", "update", "copy", "add",
        "split", "strip", "replace", "startswith", "endswith", "lower", "upper",
    }
    for n in ast.walk(tree):
        if isinstance(n, banned):
            raise ValueError("Unsupported construct: " + type(n).__name__)
        if isinstance(n, ast.Name) and n.id.startswith("__"):
            raise ValueError("Dunder forbidden")
        if isinstance(n, ast.Attribute) and n.attr not in methods:
            raise ValueError("Unsupported attr: " + n.attr)

    def bounded_range(*a):
        r = range(*a)
        if len(r) > 200000:
            raise ValueError("range limit")
        return r

    sb = {k: getattr(builtins, k) for k in safe_names if hasattr(builtins, k)}
    sb["range"] = bounded_range
    ns = {"__builtins__": sb, "SOL_A": dict(sol_a), "OBJ_A": float(obj_a), "SOL_B": dict(sol_b), "OBJ_B": float(obj_b)}
    mpath = INP / "public_input_manifests" / f"{qid}.json"
    if mpath.exists():
        ns.update(loaders(mpath))
    exec(compile(tree, "<pair_audit>", "exec"), ns)
    out = ns["audit_pair"]()
    if not isinstance(out, dict) or out.get("verdict") not in ("A", "B", "REPAIR"):
        raise ValueError("audit_pair must return verdict in {'A', 'B', 'REPAIR'}")
    json.dumps(out, allow_nan=False)
    return out


def has_cert(d: dict) -> bool:
    s = d.get("solver") or {}
    return bool(s.get("optimal") or s.get("solver_status") == 2)


def main():
    rt.API_STOP.clear()
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "results").mkdir(parents=True, exist_ok=True)
    cache = ResponseCache(WORK / "runs", rt.get_key(HERE.parent / "api_key.txt"))
    items = {it["id"]: it for it in drv.load_items()}

    ra = {q: rt.read(CAND_A_DIR / f"{q}.json") for q in items}
    rb = {q: rt.read(CAND_B_DIR / f"{q}.json") for q in items}

    disagreements = []
    for q in sorted(items):
        da, db = ra[q], rb[q]
        ca, cb = has_cert(da), has_cert(db)
        sa, sb = da.get("solver") or {}, db.get("solver") or {}
        if sa.get("optimal") and sb.get("optimal"):
            za, zb = sa["objective"], sb["objective"]
            if abs(za - zb) > max(0.02, 1e-5 * max(abs(za), abs(zb))):
                disagreements.append(q)
                continue
            chosen, src = db, "both_agree_B"
        elif cb and not ca:
            chosen, src = db, "cert_B"
        elif ca and not cb:
            chosen, src = da, "cert_A"
        else:
            chosen, src = db, "fallback_B"
        rec = dict(chosen)
        rec["r3_source"] = src
        rt.save(WORK / "results" / f"{q}.json", rec)

    print(f"===== [Round 3] Resolving {len(disagreements)} objective-disagreeing optimal pairs: {disagreements} =====", flush=True)

    def resolve_pair(qid: str):
        it = items[qid]
        da, db = ra[qid], rb[qid]
        code_a = get_code_a(qid).read_text(encoding="utf-8", errors="replace")
        code_b = get_code_b(qid).read_text(encoding="utf-8", errors="replace")
        sol_a = (da.get("solver") or {}).get("solution") or {}
        sol_b = (db.get("solver") or {}).get("solution") or {}
        obj_a = da["solver"]["objective"]
        obj_b = db["solver"]["objective"]

        sym_a = verifier.symbolic_static_audit(qid, code_a, da)
        sym_b = verifier.symbolic_static_audit(qid, code_b, db)
        q_txt = drv.base_prompt(qid)["messages"][1]["content"]

        payload = (
            f"{q_txt}\n\n"
            f"=== MODEL A (`OBJ_A = {obj_a}`) ===\n```python\n{code_a[:12000]}\n```\n"
            f"MODEL A SUMMARY:\n{json.dumps(sym_a, ensure_ascii=False)}\n\n"
            f"=== MODEL B (`OBJ_B = {obj_b}`) ===\n```python\n{code_b[:12000]}\n```\n"
            f"MODEL B SUMMARY:\n{json.dumps(sym_b, ensure_ascii=False)}\n\n"
            'Write `def audit_pair():` and return ONLY JSON `{"code": "..."}`.'
        )
        req = drv.enforce_high_reasoning({
            "model": "deepseek-flash",
            "messages": [{"role": "system", "content": PAIR_AUDIT_SYSTEM}, {"role": "user", "content": payload}],
            "max_tokens": 131072,
            "stream": True,
            "stream_options": {"include_usage": True},
            "response_format": {"type": "json_object"},
        })
        verdict_obj = None
        try:
            resp = drv.call_api_cached(cache, req, WORK / "runs/pair_audit" / f"{qid}.json", f"pair {qid}")
            parsed = verifier.safe_parse(resp["choices"][0]["message"]["content"])
            (WORK / "pair_scripts").mkdir(parents=True, exist_ok=True)
            (WORK / "pair_scripts" / f"{qid}.py").write_text(parsed["code"], encoding="utf-8")
            verdict_obj = run_pair_audit_code(parsed["code"], sol_a, obj_a, sol_b, obj_b, qid)
        except Exception as e:
            print(f"  pair_audit retry {qid}: {str(e)[:160]}", flush=True)
            fix_req = drv.enforce_high_reasoning({
                "model": "deepseek-flash",
                "messages": [
                    {"role": "system", "content": PAIR_AUDIT_SYSTEM},
                    {"role": "user", "content": payload + f"\n\nPrevious audit_pair() error: {e}\nReturn valid JSON {{\"code\": \"...\"}}."},
                ],
                "max_tokens": 131072,
                "stream": True,
                "stream_options": {"include_usage": True},
                "response_format": {"type": "json_object"},
            })
            try:
                resp2 = drv.call_api_cached(cache, fix_req, WORK / "runs/pair_audit_fix" / f"{qid}.json", f"pairfix {qid}")
                parsed2 = verifier.safe_parse(resp2["choices"][0]["message"]["content"])
                verdict_obj = run_pair_audit_code(parsed2["code"], sol_a, obj_a, sol_b, obj_b, qid)
            except Exception as e2:
                verdict_obj = {"verdict": "B", "reason": f"fallback after error: {e2}", "issues": []}

        rt.save(WORK / "pair_verdicts" / f"{qid}.json", verdict_obj)
        v_choice = verdict_obj["verdict"]
        print(f"  [pair_verdict] {qid:22s}: OBJ_A={obj_a} vs OBJ_B={obj_b} -> verdict={v_choice} | {verdict_obj.get('reason','')[:120]}", flush=True)

        if v_choice == "A":
            rec = dict(da)
            rec["r3_source"] = "pair_arbiter_A"
            rec["r3_verdict"] = verdict_obj
            rt.save(WORK / "results" / f"{qid}.json", rec)
            return qid, rec["status"], rec.get("correct")
        elif v_choice == "B":
            rec = dict(db)
            rec["r3_source"] = "pair_arbiter_B"
            rec["r3_verdict"] = verdict_obj
            rt.save(WORK / "results" / f"{qid}.json", rec)
            return qid, rec["status"], rec.get("correct")
        else:
            # Synthesize repaired merged Model C fixing both A and B!
            wb_prompt = HERE / "ablation_b_pitfalls_ns/prompts" / f"{qid}.json"
            base = rt.read(wb_prompt) if wb_prompt.exists() else drv.base_prompt(qid)
            syn_req = json.loads(json.dumps(base))
            syn_req["messages"][1]["content"] = (
                base["messages"][1]["content"]
                + f"\n\n=== COMPARATIVE NEURO-SYMBOLIC SYNTHESIS ===\n"
                f"Two previous formulations BOTH failed verification:\n"
                f"VERDICT: {json.dumps(verdict_obj, ensure_ascii=False)}\n\n"
                f"MODEL A (`OBJ_A={obj_a}`):\n{code_a[:8000]}\n\n"
                f"MODEL B (`OBJ_B={obj_b}`):\n{code_b[:8000]}\n\n"
                "Synthesize a corrected `def build_model():` (<=20,000 vars, no `.sort()`/`set.add()`) resolving ALL counterexamples above. Return ONLY JSON `{\"code\": \"...\"}`."
            )
            syn_req = drv.enforce_high_reasoning(syn_req)
            try:
                sresp = drv.call_api_cached(cache, syn_req, WORK / "runs/pair_synth" / f"{qid}.json", f"psyn {qid}")
                sv = verifier.safe_parse(sresp["choices"][0]["message"]["content"])
                spy = WORK / "synth_code" / f"{qid}.py"
                spy.parent.mkdir(parents=True, exist_ok=True)
                spy.write_text(sv["code"], encoding="utf-8")
                mpath = INP / "public_input_manifests" / f"{qid}.json"
                jdir = WORK / "solve_jobs" / f"syn_{qid}"
                res_c = drv.code_eval.evaluate_code(
                    spy, jdir, it["gold"], SOLVER_LIMIT, drv.BUILD_LIMIT,
                    input_manifest=str(mpath) if mpath.exists() else None,
                    reference_kind=it["reference_kind"],
                )
                for fn in ("build.json", "model.json"):
                    if (jdir / fn).exists():
                        (jdir / fn).unlink()
                if (res_c.get("solver") or {}).get("optimal"):
                    rec = {"case_id": qid, "arm": "round3_comparative_ns", "gold": it["gold"], "r3_source": "pair_synthesized_C", "r3_verdict": verdict_obj, **res_c}
                    rt.save(WORK / "results" / f"{qid}.json", rec)
                    return qid, rec["status"], rec.get("correct")
            except Exception as e:
                print(f"  synth error {qid}: {e}", flush=True)
            rec = dict(db)
            rec["r3_source"] = "pair_fallback_B"
            rec["r3_verdict"] = verdict_obj
            rt.save(WORK / "results" / f"{qid}.json", rec)
            return qid, rec["status"], rec.get("correct")

    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        for fut in cf.as_completed([pool.submit(resolve_pair, q) for q in disagreements]):
            q, st, ok = fut.result()
            print(f"  [resolved] {q:22s} -> {st} (correct={ok})", flush=True)

    final_map = {q: rt.read(WORK / "results" / f"{q}.json") for q in items}
    rn = {q: rt.read(V3_HIGH / "results/no_rag" / f"{q}.json") for q in items}
    rr = {q: rt.read(V3_HIGH / "results/rag" / f"{q}.json") for q in items}
    ok_r3 = sum(bool(d.get("correct")) for d in final_map.values())
    fp_nor = [q for q in items if (not rn[q].get("correct")) and final_map[q].get("correct")]
    fn_nor = [q for q in items if rn[q].get("correct") and (not final_map[q].get("correct"))]
    lo = min(len(fp_nor), len(fn_nor))
    nfl = len(fp_nor) + len(fn_nor)
    pval = min(1.0, 2.0 * sum(math.comb(nfl, i) for i in range(lo + 1)) / (2 ** nfl)) if nfl else 1.0

    report = {
        "n": 194,
        "correct": ok_r3,
        "accuracy_pct": round(100.0 * ok_r3 / 194, 2),
        "delta_vs_no_rag_69": ok_r3 - 69,
        "delta_vs_v3_rag_82": ok_r3 - 82,
        "delta_vs_round2_single_88": ok_r3 - 88,
        "flips_vs_no_rag": {"pos": len(fp_nor), "neg": len(fn_nor), "two_sided_p": round(pval, 8)},
        "flips_vs_v3_rag": {
            "pos": sum((not rr[q].get("correct")) and final_map[q].get("correct") for q in items),
            "neg": sum(rr[q].get("correct") and (not final_map[q].get("correct")) for q in items),
        },
        "statuses": dict(collections.Counter(d["status"] for d in final_map.values())),
        "selection_sources": dict(collections.Counter(d.get("r3_source") for d in final_map.values())),
    }
    rt.save(WORK / "round3_report.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
