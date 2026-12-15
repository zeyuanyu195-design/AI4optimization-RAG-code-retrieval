"""Zero-gold R3 comparative neuro-symbolic arbitration over two V4.2 matrix arms (e.g. B vs S3).

Uses Huawei Cloud MaaS (deepseek-v4.1-flash-1017) by default and never accesses gold labels
during selection, sandboxed audit_pair() execution, or synthesis.
"""
from __future__ import annotations

import argparse
import ast
import builtins
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import math
from pathlib import Path
from v3_miplib_high.public_inputs import loaders

from .adapter import ModelClient, evaluate, make_provider  # noqa: E402
from .data import OUTPUT, ROOT, RUNS, base_request, dump, problems, read  # noqa: E402
from .pipeline import SANDBOX_RULES  # noqa: E402
from .report import paired_diff  # noqa: E402

SUCCESS = {"correct", "correct_infeasible"}

PAIR_AUDIT_SYSTEM = """You are a neuro-symbolic arbiter comparing TWO candidate LP/MILP formulations (Model A and Model B) that produced DIFFERENT solver outcomes or DIFFERENT optimal objective values on the exact same TARGET QUESTION and input CSV files.
Mathematically, AT LEAST ONE of the two models (or both) misformulated the TARGET QUESTION.

You are given:
1. TARGET QUESTION (problem description and CSV schemas)
2. MODEL A CODE (`CODE_A`), `STATUS_A`, `OBJ_A`, and sample `SOL_A` entries
3. MODEL B CODE (`CODE_B`), `STATUS_B`, `OBJ_B`, and sample `SOL_B` entries

Write a Python function `def audit_pair():` (no arguments) that executes against the FULL public input files (`read_csv`, `read_csv_rows`, `read_json`, `parse_literal`) and globals `SOL_A`, `OBJ_A`, `STATUS_A`, `SOL_B`, `OBJ_B`, `STATUS_B`.
Return ONLY JSON `{"code": "..."}` where `audit_pair()` returns:
`{"verdict": "A" | "B" | "REPAIR", "reason": "concise numerical/structural proof", "issues": [{"target": "A|B|BOTH", "counterexample": "exact proof"}]}`

DECISION RULES:
1. Compare EVERY mathematical difference between `CODE_A` and `CODE_B` (variable integrality/bounds, unstated slack/penalty variables, `=` vs `<=`/`>=`, CSV parsing/headers, objective coefficients/constants/scaling, off-by-one indices, missing or invented constraints) against the TARGET QUESTION and full CSVs.
2. In `audit_pair()`, numerically evaluate the true target constraints and true target objective directly on `SOL_A` and `SOL_B` using the full CSV data:
   - If one model is `"infeasible"` (`OBJ is None`) and the other is `"optimal"`, test whether the `"optimal"` model's `SOL` genuinely satisfies ALL target constraints and variable domains without unstated slacks or dropped constraints: if `SOL` is truly feasible, that model wins; if `SOL` only became feasible by dropping/relaxing a required constraint, the `"infeasible"` model wins.
   - If both are `"optimal"` and both satisfy all constraints, compare whether one added an unstated restriction (making minimization higher / maximization lower) or omitted a required constraint/cost term (making minimization artificially lower / maximization artificially higher).
   - Return `"verdict": "A"` if Model A is faithful and Model B has a flaw; `"verdict": "B"` if Model B is faithful and Model A has a flaw; ONLY return `"verdict": "REPAIR"` when BOTH demonstrably violate the TARGET QUESTION.
3. Allowed globals inside `audit_pair()`: `SOL_A`, `OBJ_A`, `STATUS_A`, `SOL_B`, `OBJ_B`, `STATUS_B`, `read_csv`, `read_csv_rows`, `read_json`, `parse_literal`.
   Allowed builtins: `range` (<=200000), `len, sum, min, max, abs, round, int, float, str, bool, enumerate, zip, list, tuple, dict, set, sorted, any, all, isinstance`.
   Allowed methods: `append, extend, items, keys, values, get, update, copy, add, split, strip, replace, startswith, endswith, lower, upper`.
   NO `import`, `lambda`, `while`, `with`, or `class` (`try/except` and helper `def` ARE allowed)."""


def has_cert(rec: dict) -> str | None:
    s = rec.get("solver") or {}
    if s.get("optimal") and s.get("vector_valid"):
        return "optimal"
    if s.get("solver_status") == 2:
        return "infeasible"
    return None


def sol_preview(sol: dict, limit: int = 40) -> dict:
    if not sol:
        return {}
    nonzero = {k: round(float(v), 6) for k, v in sol.items() if abs(float(v)) > 1e-9}
    items = list(nonzero.items())[:limit]
    if not items:
        items = [(k, round(float(v), 6)) for k, v in list(sol.items())[:limit]]
    return {"total_vars": len(sol), "nonzero_vars": len(nonzero), "sample": dict(items)}


def run_pair_audit_code(
    code_str: str,
    sol_a: dict,
    obj_a: float | None,
    st_a: str,
    sol_b: dict,
    obj_b: float | None,
    st_b: str,
    manifest_path: Path,
) -> dict:
    tree = ast.parse(code_str)
    banned = (
        ast.Import, ast.ImportFrom, ast.ClassDef, ast.AsyncFunctionDef, ast.Await,
        ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal, ast.While, ast.With,
        ast.AsyncWith, ast.Lambda, ast.Delete,
    )
    safe_names = {
        "range", "len", "sum", "min", "max", "abs", "round", "int", "float", "str", "bool",
        "enumerate", "zip", "list", "tuple", "dict", "set", "sorted", "any", "all", "isinstance",
        "Exception", "ValueError", "KeyError", "IndexError", "ZeroDivisionError", "TypeError",
        "SOL_A", "OBJ_A", "STATUS_A", "SOL_B", "OBJ_B", "STATUS_B",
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
            raise ValueError("range limit exceeded")
        return r

    sb = {k: getattr(builtins, k) for k in safe_names if hasattr(builtins, k)}
    sb["range"] = bounded_range
    ns = {
        "__builtins__": sb,
        "SOL_A": dict(sol_a or {}),
        "OBJ_A": None if obj_a is None else float(obj_a),
        "STATUS_A": st_a,
        "SOL_B": dict(sol_b or {}),
        "OBJ_B": None if obj_b is None else float(obj_b),
        "STATUS_B": st_b,
    }
    if manifest_path.is_file():
        ns.update(loaders(manifest_path))
    exec(compile(tree, "<pair_audit>", "exec"), ns)
    out = ns["audit_pair"]()
    if not isinstance(out, dict) or out.get("verdict") not in ("A", "B", "REPAIR"):
        raise ValueError("audit_pair must return dict with verdict in {'A', 'B', 'REPAIR'}")
    json.dumps(out, allow_nan=False)
    return out


def strip_labels(rec: dict) -> dict:
    """Keep solver public outputs only during blind decision; attach grading only at final tally."""
    s = rec.get("solver") or {}
    return {"solver": {k: s[k] for k in ("solver_status", "optimal", "vector_valid", "objective", "solution") if k in s}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--matrix-root", type=Path, default=OUTPUT / "miplib194/matrix")
    p.add_argument("--effort", default="low")
    p.add_argument("--arm-a", default="B", help="Candidate A (e.g. V3 whole-case B)")
    p.add_argument("--arm-b", default="S3", help="Candidate B (e.g. V4.2 decomposed hybrid S3)")
    p.add_argument("--provider", choices=("maas", "deepseek"), default="maas")
    p.add_argument("--model", default="deepseek-v4.1-flash-1017")
    p.add_argument("--key-file", type=Path, default=ROOT / "maas_key.txt")
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--synth-solver-limit", type=int, default=300)
    p.add_argument("--out", type=Path, default=OUTPUT / "miplib194/r3_low_B_S3")
    args = p.parse_args(argv)

    work = RUNS["miplib"]
    ids = problems(work)
    dir_a = args.matrix_root / args.effort / args.arm_a / "cases"
    dir_b = args.matrix_root / args.effort / args.arm_b / "cases"
    dir_norag = args.matrix_root / args.effort / "A/cases"

    ra = {q: read(dir_a / q / "result.json") for q in ids}
    rb = {q: read(dir_b / q / "result.json") for q in ids}
    rn = {q: read(dir_norag / q / "result.json") for q in ids}

    args.out.mkdir(parents=True, exist_ok=True)
    disagreements = []
    decisions: dict[str, dict] = {}

    for q in ids:
        da, db = strip_labels(ra[q]), strip_labels(rb[q])
        ca, cb = has_cert(da), has_cert(db)
        sa, sb = da.get("solver") or {}, db.get("solver") or {}
        if ca and cb:
            if ca == "infeasible" and cb == "infeasible":
                decisions[q] = {**db, "r3_source": "both_infeasible_B"}
            elif ca == "optimal" and cb == "optimal":
                za, zb = float(sa["objective"]), float(sb["objective"])
                if abs(za - zb) <= max(0.02, 1e-5 * max(abs(za), abs(zb))):
                    decisions[q] = {**db, "r3_source": "both_agree_B"}
                else:
                    disagreements.append(q)
            else:
                # One optimal, one infeasible -> semantic disagreement!
                disagreements.append(q)
        elif cb and not ca:
            decisions[q] = {**db, "r3_source": "cert_B"}
        elif ca and not cb:
            decisions[q] = {**da, "r3_source": "cert_A"}
        else:
            decisions[q] = {**db, "r3_source": "neither_solved_B"}

    print(f"[R3-V4] Total cases={len(ids)} | auto-decided={len(decisions)} | disagreements={len(disagreements)}: {disagreements}", flush=True)

    key = args.key_file.read_text(encoding="utf-8-sig").strip()
    provider = make_provider(args.provider, key)

    def resolve_one(qid: str) -> tuple[str, dict]:
        vpath = args.out / "verdicts" / f"{qid}.json"
        rpath = args.out / "results" / f"{qid}.json"
        if rpath.is_file():
            return qid, read(rpath)

        # Share the transport and on-disk cache only. Each job owns its logging context.
        client = ModelClient(args.out, args.effort, model=args.model, api_workers=1, provider=provider)
        da, db = strip_labels(ra[qid]), strip_labels(rb[qid])
        ca, cb = has_cert(da), has_cert(db)
        sa, sb = da.get("solver") or {}, db.get("solver") or {}
        code_a = (dir_a / qid / "generation.py").read_text(encoding="utf-8", errors="replace")
        code_b = (dir_b / qid / "generation.py").read_text(encoding="utf-8", errors="replace")
        sol_a, obj_a = sa.get("solution") or {}, sa.get("objective")
        sol_b, obj_b = sb.get("solution") or {}, sb.get("objective")
        manifest = work / "inputs/public_input_manifests" / f"{qid}.json"

        q_req = base_request(work, qid)
        q_txt = q_req["messages"][1]["content"]
        user_msg = (
            f"{q_txt}\n\n"
            f"=== MODEL A (`STATUS_A={ca}`, `OBJ_A={obj_a}`) ===\n```python\n{code_a[:14000]}\n```\n"
            f"SOL_A PREVIEW: {json.dumps(sol_preview(sol_a), ensure_ascii=False)}\n\n"
            f"=== MODEL B (`STATUS_B={cb}`, `OBJ_B={obj_b}`) ===\n```python\n{code_b[:14000]}\n```\n"
            f"SOL_B PREVIEW: {json.dumps(sol_preview(sol_b), ensure_ascii=False)}\n\n"
            'Write `def audit_pair():` and return ONLY JSON `{"code": "..."}`.'
        )

        client.case_id = qid
        client.stage = "pair_audit"
        verdict_obj = None
        last_err = None
        for attempt in range(2):
            prompt_u = user_msg if attempt == 0 else (user_msg + f"\n\nPrevious audit_pair() runtime error: {last_err}\nFix the script and return valid JSON {{\"code\": \"...\"}}.")
            try:
                ans = client(PAIR_AUDIT_SYSTEM, prompt_u)
                script = ans.get("code", "")
                (args.out / "scripts").mkdir(parents=True, exist_ok=True)
                (args.out / "scripts" / f"{qid}_{attempt+1}.py").write_text(script, encoding="utf8")
                verdict_obj = run_pair_audit_code(script, sol_a, obj_a, ca or "unknown", sol_b, obj_b, cb or "unknown", manifest)
                break
            except Exception as exc:
                last_err = str(exc)[:300]

        if verdict_obj is None:
            verdict_obj = {"verdict": "B", "reason": f"fallback_after_audit_error: {last_err}", "issues": []}
        dump(vpath, verdict_obj)

        v = verdict_obj["verdict"]
        print(f"  [verdict] {qid:22s} | A={obj_a} ({ca}) vs B={obj_b} ({cb}) -> {v} | {str(verdict_obj.get('reason',''))[:100]}", flush=True)
        if v == "A":
            rec = {**da, "r3_source": "arbiter_A", "r3_verdict": verdict_obj}
        elif v == "B":
            rec = {**db, "r3_source": "arbiter_B", "r3_verdict": verdict_obj}
        else:
            # Synthesize repaired model C when BOTH A and B violated target rules
            client.stage = "pair_synth"
            sys_msg = q_req["messages"][0]["content"] + "\n\n" + SANDBOX_RULES
            syn_u = (
                f"{q_txt}\n\n=== COMPARATIVE NEURO-SYMBOLIC SYNTHESIS ===\n"
                f"Both candidate models failed verification:\n{json.dumps(verdict_obj, ensure_ascii=False)}\n\n"
                f"MODEL A (`OBJ_A={obj_a}`):\n{code_a[:9000]}\n\n"
                f"MODEL B (`OBJ_B={obj_b}`):\n{code_b[:9000]}\n\n"
                'Synthesize a corrected `def build_model():` resolving ALL counterexamples above. Return ONLY JSON `{"code": "..."}`.'
            )
            rec = {**db, "r3_source": "pair_fallback_B", "r3_verdict": verdict_obj}
            try:
                syn_ans = client(sys_msg, syn_u)
                syn_code = syn_ans.get("code", "")
                if isinstance(syn_code, str) and syn_code.strip():
                    (args.out / "synth_code").mkdir(parents=True, exist_ok=True)
                    (args.out / "synth_code" / f"{qid}.py").write_text(syn_code, encoding="utf8")
                    scored = evaluate(work, qid, syn_code, args.out / "synth_jobs" / qid, solver_limit=args.synth_solver_limit, build_limit=60)
                    if has_cert(scored):
                        rec = {**scored, "r3_source": "synthesized_C", "r3_verdict": verdict_obj}
            except Exception as exc:
                print(f"  [synth_err] {qid}: {exc}", flush=True)

        if rec["r3_source"] != "synthesized_C":
            original = ra[qid] if rec["r3_source"] == "arbiter_A" else rb[qid]
            rec = {**original, "r3_source": rec["r3_source"], "r3_verdict": verdict_obj}
        dump(rpath, rec)
        return qid, rec

    for q, rec in decisions.items():
        original = ra[q] if rec["r3_source"] == "cert_A" else rb[q]
        rec = decisions[q] = {**original, "r3_source": rec["r3_source"]}
        dump(args.out / "results" / f"{q}.json", rec)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(resolve_one, q) for q in disagreements]
        for f in as_completed(futs):
            q, rec = f.result()
            decisions[q] = rec

    # Final offline scoring & summary
    hits_norag = {q for q in ids if rn[q].get("status") in SUCCESS}
    hits_a = {q for q in ids if ra[q].get("status") in SUCCESS}
    hits_b = {q for q in ids if rb[q].get("status") in SUCCESS}
    hits_union = hits_a | hits_b
    hits_r3 = {q for q in ids if decisions[q].get("status") in SUCCESS}

    # Count arbitration tokens
    arb_tokens = 0
    arb_calls = 0
    ufile = args.out / "api_usage.jsonl"
    if ufile.is_file():
        for line in ufile.read_bytes().splitlines():
            if not line.strip():
                continue
            ev = json.loads(line)
            if not ev.get("cache_hit"):
                arb_calls += 1
                arb_tokens += int((ev.get("usage") or {}).get("total_tokens", 0))

    summary = {
        "effort": args.effort,
        "provider": args.provider,
        "model": args.model,
        "n": len(ids),
        "disagreements_count": len(disagreements),
        "arbitration_calls": arb_calls,
        "arbitration_tokens": arb_tokens,
        "scores": {
            "A_no_rag": len(hits_norag),
            f"CandA_{args.arm_a}": len(hits_a),
            f"CandB_{args.arm_b}": len(hits_b),
            "Oracle_Union_Pass2": len(hits_union),
            "R3_ZeroGold_Selected": len(hits_r3),
        },
        "accuracy_pct": {
            "A_no_rag": round(100.0 * len(hits_norag) / len(ids), 2),
            f"CandA_{args.arm_a}": round(100.0 * len(hits_a) / len(ids), 2),
            f"CandB_{args.arm_b}": round(100.0 * len(hits_b) / len(ids), 2),
            "Oracle_Union_Pass2": round(100.0 * len(hits_union) / len(ids), 2),
            "R3_ZeroGold_Selected": round(100.0 * len(hits_r3) / len(ids), 2),
        },
        "union_capture_pct": round(100.0 * len(hits_r3) / len(hits_union), 2) if hits_union else 0.0,
        "pairs": {
            "R3_vs_NoRAG": paired_diff(hits_r3, hits_norag, len(ids)),
            f"R3_vs_{args.arm_a}": paired_diff(hits_r3, hits_a, len(ids)),
            f"R3_vs_{args.arm_b}": paired_diff(hits_r3, hits_b, len(ids)),
        },
        "sources": dict(Counter(decisions[q].get("r3_source", "") for q in ids)),
        "statuses": dict(Counter(decisions[q].get("status", "") for q in ids)),
    }
    dump(args.out / "r3_summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
