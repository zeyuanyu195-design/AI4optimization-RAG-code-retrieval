# -*- coding: utf-8 -*-
"""Scalable Neuro-Symbolic Counterexample Verifier & Targeted Model Repair for CSV-driven LP/MILP.

Combines:
  1. Deterministic Symbolic CSV/AST/Solution Checks (0 tokens, <30ms, via public_inputs loaders):
     - Unread CSV files or unread CSV columns
     - Multi-row CSV duplicate-key scalar dict overwrite counterexamples
     - Fractional values in SOL vs discrete/count semantics
     - Degenerate 1-variable / trivial collapse detection
  2. Sandboxed Executable Neuro-Symbolic Solution & Formulation Auditor (`audit_worker.py`):
     - LLM synthesizes `def audit_model():` executed by Python against full CSV tables + full SOL vector
     - Produces concrete numerical counterexamples ordered by (variable -> constraint -> objective)
"""
import ast, json, math, os, pathlib, subprocess, sys

V3_HIGH = pathlib.Path(__file__).resolve().parents[1] / "v3_miplib_high"
sys.path.insert(0, str(V3_HIGH))
import runtime as rt
import run_v3_high as drv
from public_inputs import loaders


def audit_projection(record: dict) -> dict | None:
    """Select by public solver evidence and expose only the audit worker's two inputs."""
    solver = record.get("solver") or {}
    value, solution = solver.get("objective"), solver.get("solution")
    if (
        solver.get("optimal") is not True
        or solver.get("vector_valid") is not True
        or type(value) not in (int, float)
        or not math.isfinite(value)
        or not isinstance(solution, dict)
    ):
        return None
    return {"solver": {"objective": value, "solution": solution}}


def safe_parse(s: str):
    s = s.strip()
    if s.startswith("```"):
        import re
        s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s)
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        obj, _ = json.JSONDecoder().raw_decode(s)
        return obj

HERE = pathlib.Path(__file__).resolve().parent
INP = V3_HIGH / "inputs"

AUDIT_SYSTEM = """You are a rigorous neuro-symbolic verification engine for mathematical optimization models.
You are given:
1. TARGET QUESTION (problem statement and input CSV/JSON schema previews)
2. EXTRACTED FIVE ELEMENTS (informal reading aid ONLY)
3. CANDIDATE MODEL CODE (`build_model.py` — use ONLY to understand how `SOL` variable names map to problem entities)
4. SYMBOLIC DIAGNOSTICS & SOLUTION SUMMARY (`REPORTED_OBJ`, fractional values in `SOL`, unread CSV columns, multi-row CSV keys, and sample `SOL` entries)

Your job is to write a Python verification function `def audit_model():` (with NO arguments) that executes against the FULL sanitized input files (`read_csv`, `read_csv_rows`, `read_json`), the FULL solution dictionary `SOL` (`dict[var_name, float]`), and `REPORTED_OBJ` (`float`).

Return ONLY JSON `{"code": "..."}` containing `def audit_model():` which returns:
`{"verified": bool, "issues": [{"category": "variable|constraint|objective", "rule": "concise stated requirement from TARGET QUESTION", "counterexample": "exact numerical/CSV counterexample"}]}`

CRITICAL ANTI-FALSE-POSITIVE & INDEPENDENCE RULES:
1. **NEVER treat EXTRACTED FIVE ELEMENTS' variable parameterization or variable count as mandatory!** Equivalent compact/reduced formulations (e.g., modeling integer delay steps `d[t]` instead of explicit station arrival/departure variables `A[t,s], D[t,s]`, or substituting out deterministic intermediate variables) are 100% VALID unless you demonstrate a concrete violation of a requirement explicitly stated in the TARGET QUESTION itself!
2. **NEVER copy-paste `build_model.py`'s data-loading loops or variable-type assumptions!** Write fresh loops from raw `read_csv` / `read_csv_rows` / `read_json`:
   - Read ALL rows of `parameters.csv` / `parameter.csv` / `instance.json` (there are often extra parameter bounds like `N`, `horizon`, `max_time` beyond the 3 preview rows!).
   - **Discrete integrality check**: For every decision quantity that represents indivisible counts in the TARGET QUESTION (e.g., how many vehicles, machines, batches, workers, equipment units, packages, slabs, binary selections), check `SOL` directly for fractional values `abs(val - round(val)) > 1e-4`!
   - **CSV multi-row & completeness check**: Check if a key column repeats across multiple CSV rows where `build_model.py` overwrote a scalar dict `d[k] = v` and lost valid relationships, or ignored an active data/cost/bound column, or collapsed to a dummy 1-variable model!
   - **Constraint & Objective recomputation**: Recompute every stated constraint (tolerance `1e-4 * max(1.0, abs(rhs))`) and independently recompute the stated objective value on `SOL` from raw CSVs (flag if `abs(recomputed_obj - REPORTED_OBJ) > max(0.02, 1e-5 * abs(REPORTED_OBJ))`). Also flag if the candidate model imposed an unstated extra restriction (such as forcing `=` where the question allows `>=`/`<=`, or forbidding valid earlier/later flexibility) ONLY when the TARGET QUESTION clearly permits broader feasible choices AND tightening it changes optimality, Wait—do NOT flag domain-standard fixed-pattern schedules unless contradicted by explicit TARGET QUESTION wording!
3. If `SOL` and the model satisfy every explicitly stated requirement of the TARGET QUESTION on the full CSVs, return `{"verified": True, "issues": []}`.
4. Sandbox rules inside `audit_model()`:
   - Globals: `SOL`, `REPORTED_OBJ`, `read_csv`, `read_csv_rows`, `read_json`, `parse_literal`.
   - Builtins: `range` (<=200000), `len, sum, min, max, abs, round, int, float, str, bool, enumerate, zip, list, tuple, dict, set, sorted, any, all, isinstance`.
   - Methods: `append, extend, items, keys, values, get, update, copy, add, split, strip, replace, startswith, endswith, lower, upper`.
   - NO `import`, nested `def`, `lambda`, `while`, `try`, `raise`, `with`, or `class`. Return at most 5 root-cause issues ordered: `variable`, `constraint`, `objective`."""


def symbolic_static_audit(qid: str, code_text: str, sol_data: dict, *, inputs=None) -> dict:
    """Zero-token deterministic symbolic analysis using sanitized public_inputs loaders (zero gold leakage)."""
    diagnostics = []
    mpath = (INP if inputs is None else pathlib.Path(inputs)) / "public_input_manifests" / f"{qid}.json"
    sol = (sol_data.get("solver") or {}).get("solution") or {}
    robj = (sol_data.get("solver") or {}).get("objective")

    try:
        tree = ast.parse(code_text)
    except SyntaxError:
        tree = None

    string_lits = set()
    if tree:
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                string_lits.add(node.value)

    total_csv_rows = 0
    extra_params = {}
    if mpath.exists():
        man = rt.read(mpath)
        io_fns = loaders(mpath)
        rcsv = io_fns["read_csv"]
        rcsv_rows = io_fns["read_csv_rows"]
        input_files = list((man.get("input_files") or {}).keys())
        for rel in input_files:
            if not str(rel).endswith(".csv"):
                continue
            if rel not in code_text and pathlib.Path(rel).name not in code_text:
                diagnostics.append(f"UNREAD_FILE: Declared CSV '{rel}' is never referenced in build_model.py.")
                continue
            try:
                raw_rows = rcsv_rows(rel)
            except Exception:
                continue
            if len(raw_rows) < 2 or not raw_rows[0]:
                continue
            total_csv_rows += len(raw_rows) - 1

            # Capture full sanitized parameter tables (<30 rows) so hidden parameters beyond row 3 are visible
            if pathlib.Path(rel).name in ("parameter.csv", "parameters.csv") and len(raw_rows) <= 40:
                extra_params[rel] = raw_rows

            # Try structured header check
            try:
                dict_rows = rcsv(rel)
                header = list(dict_rows[0].keys()) if dict_rows else []
            except Exception:
                dict_rows = None
                header = []

            if dict_rows and "read_csv(" in code_text and len(header) >= 2:
                for col in header:
                    if not col or col in string_lits:
                        continue
                    svals = [str(r.get(col, "")).strip() for r in dict_rows[:6] if str(r.get(col, "")).strip()]
                    if svals:
                        diagnostics.append(
                            f"UNREAD_CSV_COLUMN: In '{rel}', column '{col}' (samples: {svals[:3]}) is never accessed by name in build_model.py."
                        )

            if dict_rows and len(dict_rows) >= 2 and len(header) >= 2:
                for col in header[:2]:
                    seen = {}
                    dup = None
                    for r in dict_rows:
                        k = r.get(col)
                        if k in seen and r != seen[k]:
                            dup = (seen[k], r)
                            break
                        seen[k] = r
                    if dup is not None and col in string_lits:
                        diagnostics.append(
                            f"MULTI_ROW_CSV_KEY_NOTE: In '{rel}', key '{col}' repeats across distinct rows "
                            f"(e.g. {dup[0]} vs {dup[1]}). Ensure build_model.py accumulates rather than overwriting scalar dicts!"
                        )

    nonzero = [(k, v) for k, v in sol.items() if abs(v) > 1e-6]
    fractional = [(k, round(v, 6)) for k, v in sol.items() if abs(v - round(v)) > 1e-4]

    if len(sol) <= 2 and total_csv_rows >= 10:
        diagnostics.append(
            f"DEGENERATE_COLLAPSE: Model has only {len(sol)} variable(s) despite {total_csv_rows} CSV rows!"
        )
    elif len(nonzero) == 1 and robj in (0.0, 1.0) and len(sol) >= 20:
        diagnostics.append(
            f"SINGLE_ACTIVE_VAR_WARNING: Only 1 variable is nonzero ({nonzero[0][0]}={nonzero[0][1]}) giving objective={robj}."
        )

    if fractional:
        diagnostics.append(
            f"FRACTIONAL_SOLUTION_VARS: {len(fractional)}/{len(sol)} variables have fractional values in SOL (samples: {fractional[:8]}). Check whether any of these represent indivisible integer/binary counts in the problem!"
        )

    return {
        "num_sol_vars": len(sol),
        "num_nonzero_vars": len(nonzero),
        "num_fractional_vars": len(fractional),
        "reported_obj": robj,
        "full_parameter_tables": extra_params,
        "sample_nonzero_sol": [(k, round(v, 6)) for k, v in nonzero[:20]],
        "sample_fractional_sol": fractional[:15],
        "sample_all_var_names": list(sol.keys())[:20],
        "symbolic_warnings": diagnostics,
    }


def run_audit_subprocess(audit_py: pathlib.Path, sol_json: pathlib.Path, out_json: pathlib.Path, qid: str, *, inputs=None) -> dict:
    mpath = (INP if inputs is None else pathlib.Path(inputs)) / "public_input_manifests" / f"{qid}.json"
    cmd = [
        sys.executable, "-I", "-X", "utf8",
        str(HERE / "audit_worker.py"),
        str(audit_py.resolve()),
        str(sol_json.resolve()),
        str(out_json.resolve()),
    ]
    if mpath.exists():
        cmd += ["--input-manifest", str(mpath.resolve())]
    env = dict(os.environ)
    env.pop("DEEPSEEK_API_KEY", None)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=35,
        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
    )
    if res.returncode != 0 or not out_json.exists():
        return {"ok": False, "error": res.stderr[-400:]}
    return rt.read(out_json)


def verify_solved_model(qid: str, code_path: pathlib.Path, sol_json_path: pathlib.Path, cache, work_dir: pathlib.Path) -> dict:
    """Run Symbolic + Executable Neuro-Symbolic verification on an optimal solved model."""
    code_text = code_path.read_text(encoding="utf-8", errors="replace")
    sol_data = rt.read(sol_json_path)
    sym = symbolic_static_audit(qid, code_text, sol_data)

    base = drv.base_prompt(qid)
    question_text = base["messages"][1]["content"]
    qe = rt.read(INP / "query_elements" / f"{qid}.json").get("elements") or {}

    user_payload = (
        f"{question_text}\n\n"
        f"EXTRACTED FIVE ELEMENTS (informal aid only — equivalent variable parameterizations are allowed):\n{json.dumps(qe, ensure_ascii=False, indent=2)}\n\n"
        f"CANDIDATE MODEL CODE (use only to read variable naming, do NOT copy its bugs):\n```python\n{code_text[:18000]}\n```\n\n"
        f"SYMBOLIC DIAGNOSTICS & SOLUTION SUMMARY:\n{json.dumps(sym, ensure_ascii=False, indent=2)}\n\n"
        'Write `def audit_model():` and return ONLY JSON `{"code": "..."}`.'
    )

    req = drv.enforce_high_reasoning({
        "model": "deepseek-flash",
        "messages": [
            {"role": "system", "content": AUDIT_SYSTEM},
            {"role": "user", "content": user_payload},
        ],
        "max_tokens": 131072,
        "stream": True,
        "stream_options": {"include_usage": True},
        "response_format": {"type": "json_object"},
    })

    resp_dest = work_dir / "runs" / "audit_responses" / f"{qid}.json"
    audit_py = work_dir / "audit_scripts" / f"{qid}.py"
    audit_out = work_dir / "audit_results" / f"{qid}.json"
    audit_py.parent.mkdir(parents=True, exist_ok=True)

    resp = drv.call_api_cached(cache, req, resp_dest, f"audit {qid}")
    parsed = safe_parse(resp["choices"][0]["message"]["content"])
    if not isinstance(parsed, dict) or not isinstance(parsed.get("code"), str):
        return {"qid": qid, "ok": False, "error": "invalid audit JSON", "symbolic": sym}

    audit_py.write_text(parsed["code"], encoding="utf-8")
    exec_res = run_audit_subprocess(audit_py, sol_json_path, audit_out, qid)

    if not exec_res.get("ok"):
        fix_req = drv.enforce_high_reasoning({
            "model": "deepseek-flash",
            "messages": [
                {"role": "system", "content": AUDIT_SYSTEM},
                {
                    "role": "user",
                    "content": user_payload
                    + f"\n\nYour previous audit_model() failed in sandbox with: {exec_res.get('error')}\nPREVIOUS AUDIT CODE:\n{parsed['code'][:8000]}\nReturn corrected JSON {{\"code\": \"...\"}}.",
                },
            ],
            "max_tokens": 131072,
            "stream": True,
            "stream_options": {"include_usage": True},
            "response_format": {"type": "json_object"},
        })
        resp2 = drv.call_api_cached(cache, fix_req, work_dir / "runs" / "audit_fix_responses" / f"{qid}.json", f"audit_fix {qid}")
        parsed2 = safe_parse(resp2["choices"][0]["message"]["content"])
        if isinstance(parsed2, dict) and isinstance(parsed2.get("code"), str):
            audit_py.write_text(parsed2["code"], encoding="utf-8")
            exec_res = run_audit_subprocess(audit_py, sol_json_path, audit_out, qid)

    return {"qid": qid, "symbolic": sym, **exec_res}


def semantic_counterexample_repair_request(qid: str, prev_code: str, reported_obj, issues: list[dict], sym_warnings: list[str], rag_prompt_path: pathlib.Path | None = None) -> dict:
    """Build counterexample-guided semantic repair request ordered (variable -> constraint -> objective)."""
    if rag_prompt_path and rag_prompt_path.exists():
        base = rt.read(rag_prompt_path)
    else:
        base = drv.base_prompt(qid)
    req = json.loads(json.dumps(base))

    order_rank = {"variable": 0, "constraint": 1, "objective": 2}
    sorted_issues = sorted(issues, key=lambda x: order_rank.get(str(x.get("category", "")).lower(), 1))

    feedback = (
        "\n\n=== NEURO-SYMBOLIC COUNTEREXAMPLE VERIFICATION FEEDBACK ===\n"
        f"Your previous `build_model()` solved to optimal objective `{reported_obj}`, "
        "but automated neuro-symbolic verification against the input CSV files and problem requirements "
        "found concrete semantic violations / counterexamples (processed in order: Variables -> Constraints -> Objective):\n"
        + json.dumps(sorted_issues, ensure_ascii=False, indent=2)
    )
    if sym_warnings:
        feedback += "\n\nSTATIC CSV/MODEL DIAGNOSTICS:\n" + "\n".join(f"- {w}" for w in sym_warnings[:6])
    feedback += (
        f"\n\nPREVIOUS CODE:\n{prev_code[:14000]}\n\n"
        "SANDBOX REMINDERS:\n"
        "- Do NOT use `set.add()`, `.sort()`, `.lower()`, `.upper()`, nested `def`, `lambda`, `while`, or `try` inside `build_model()`! "
        "Use `dict` keys (`seen[k] = 1`) for deduplication and `sorted(...)` for sorting.\n"
        "- Keep total variables <= 20,000 and constraints <= 100,000.\n"
        'Revise `build_model()` so EVERY counterexample above is resolved while preserving all valid components. Return ONLY JSON `{"code": "..."}`.'
    )
    req["messages"][1]["content"] = base["messages"][1]["content"] + feedback
    return drv.enforce_high_reasoning(req)
