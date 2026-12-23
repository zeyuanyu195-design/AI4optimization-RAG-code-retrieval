#!/usr/bin/env python3
"""Portable multi-model 6-method (+ ORLM SFT `coptpy`) benchmark runner over OpenAI/vLLM HTTP API.

Supports any open-source model served via `vllm serve` (e.g. `meta-llama/Llama-3.1-8B-Instruct`,
`CardinalOperations/ORLM-LLaMA-3-8B`, `Qwen/Qwen3-8B`, `Qwen/Qwen3-14B`, `microsoft/Phi-4`,
`Aurora-Gem/OptMATH-Qwen2.5-7B`) as well as cloud endpoints (`--provider maas | deepseek | openai`).

Methods supported (`--methods`):
  - `native_no_rag` : Fair single-pass standard Python solver baseline (`scipy` / `pulp` / `highspy`),
                      graded strictly on final objective value or infeasibility status.
  - `orlm_copt`     : Official `CardinalOperations/ORLM-LLaMA-3-8B` prompt template (`using coptpy`)
                      with isolated `coptpy` execution and objective extraction.
  - `v3_fusion`     : Complete `R3-Fusion` (`--preset v3` + relaxed sandbox).
  - `optitree`      : OptiTree (NeurIPS 2025, official hierarchical template tree + 4 debug rounds).
  - `reloop`        : ReLoop (NeurIPS 2026, 4-stage generation + L1 IIS + L2 CPT/OPT + repair).
  - `sacopt`        : SAC-Opt (ICML 2026, modular extraction + 5-iter semantic-anchor alignment).
  - `autoformulator`: AutoFormulator (ICML 2025, 5-stage online MCTS formulation search).
  - `all6`          : Shorthand for all 6 main paper methods (`native_no_rag`, `v3_fusion`,
                      `optitree`, `reloop`, `sacopt`, `autoformulator`).
"""
from __future__ import annotations

import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import sys
import time
import uuid

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

os.environ.setdefault("AI4OPT_RELAXED_SANDBOX", "1")

from v4_2 import r3_fusion
from v4_2.adapter import ModelClient, resolve_cli_provider
from v4_2.data import CORPUS, RUNS, dump, ensure_public_inputs, ensure_shared_v3_inputs, read
from v4_2.r3_front import SEARCH_FIELDS
from v4_2.r3_plus import _sha
from v4_2.retrieval import Index

from ccfa_baselines.common import (
    SOLVER_CONCURRENCY,
    WAIT_EVT,
    BaselineLLMClient,
    clean_user_question,
    execute_script_isolated,
    extract_python_code_fence,
    grade_result,
    has_public_inputs,
    log,
)
from ccfa_baselines.http_engine import HTTPBaselineEngine, is_native_thinking_model


def _get_ccfa_runner(method: str):
    if method == "optitree":
        from ccfa_baselines.optitree_runner import run_optitree_case
        return run_optitree_case
    if method == "reloop":
        from ccfa_baselines.reloop_runner import run_reloop_case
        return run_reloop_case
    if method == "sacopt":
        from ccfa_baselines.sacopt_runner import run_sacopt_case
        return run_sacopt_case
    if method == "autoformulator":
        from ccfa_baselines.autoformulator_runner import run_autoformulator_case
        return run_autoformulator_case
    raise KeyError(f"Unknown baseline method: {method}")

# 16 `原题存疑` (`suspect`) items in OptiBench-Sep identified by the ReSocratic-605 audit checklist
OPTIBENCH_SEP_SUSPECT_16 = frozenset(
    f"optibench-sep-{i}"
    for i in (43, 52, 102, 109, 120, 122, 140, 220, 233, 278, 309, 328, 494, 548, 579, 587)
)

MAIN_6_BENCHMARKS = (
    "optibench_sep",
    "industryor_pure_81",
    "mamo_complexlp_pure_113",
    "logior",
    "orbench",
    "optmath",
)
ALL_BENCHMARKS = MAIN_6_BENCHMARKS + ("lit_hard_100", "miplib")

MAIN_6_METHODS = (
    "native_no_rag",
    "v3_fusion",
    "optitree",
    "reloop",
    "sacopt",
    "autoformulator",
)
SUPPORTED_METHODS = MAIN_6_METHODS + ("orlm_copt", "all6")

NATIVE_NORAG_SYSTEM = """You are an operations research expert. Write a standalone, executable Python 3 script to formulate and solve the TARGET QUESTION as a mathematical optimization model (LP / MILP) and print its optimal objective value.

ENVIRONMENT & LIBRARIES:
- Python 3 with standard library (`csv`, `json`, `math`, `collections`, `itertools`, `re`) and open-source optimization packages: `numpy`, `pandas`, `scipy` (`scipy.optimize.milp`, `scipy.optimize.linprog`, `Bounds`, `LinearConstraint`), `pulp` (`pulp.PULP_CBC_CMD(msg=False)` or `pulp.HiGHS(msg=False)`), and `highspy`.
- Do NOT import commercial or uninstalled packages unless explicitly available.
- Any declared input files (e.g., `./data/*.csv`, `data/*.csv`, `instance.json`, `*.csv`) exist directly in the current working directory at their declared relative paths. Read the complete files from disk rather than hardcoding preview rows; check the preview carefully to see whether row 0 is a header row or already a data row.
- Model every stated constraint and variable domain (`continuous`, `integer`, or `binary`) accurately.

OUTPUT FORMAT:
- Return ONLY JSON `{"code": "..."}` (or a single ```python ... ``` code block) containing the complete Python 3 script.
- When executed, your script MUST solve the model and print the final result on stdout using the exact format below:
  - If an optimal solution exists: `FINAL_OBJECTIVE: <numeric_value>` (plain float or int, no units or commas)
  - If the problem is mathematically infeasible: `FINAL_STATUS: INFEASIBLE`"""

ORLM_PROMPT_TEMPLATE = (
    "Below is an operations research question. Build a mathematical model and corresponding "
    "python code using `coptpy` that appropriately addresses the question.\n\n"
    "# Question:\n{question}\n\n# Response:\n"
)

ORLM_EXTERNAL_NOTE = (
    "\nNote: Any declared CSV/JSON input files exist directly in the current working directory "
    "at their declared relative paths; read the complete files from disk in Python."
)

# Appended safely after ORLM-generated coptpy scripts so optimal/infeasible status is always emitted cleanly
COPT_STDOUT_EPILOGUE = """

# --- Standardized COPT result reporter ---
try:
    import coptpy as _cp_mod
    _copt_models = [
        _v for _k, _v in list(globals().items())
        if hasattr(_v, "status") and hasattr(_v, "objval") and hasattr(_v, "solve")
    ]
    if _copt_models:
        _m_last = _copt_models[-1]
        _st = int(getattr(_m_last, "status", -1))
        if _st == int(getattr(_cp_mod.COPT, "OPTIMAL", 1)):
            print(f"FINAL_OBJECTIVE: {float(_m_last.objval):.12g}")
        elif _st in (int(getattr(_cp_mod.COPT, "INFEASIBLE", 2)), int(getattr(_cp_mod.COPT, "INF_OR_UNB", 4))):
            print("FINAL_STATUS: INFEASIBLE")
except Exception:
    pass
"""

_PY_FENCE_LANG_RE = re.compile(r"```([A-Za-z0-9_+-]*)[ \t]*\r?\n(.*?)```", re.DOTALL)
_ESCAPE_MAP = {'"': '"', "\\": "\\", "/": "/", "n": "\n", "r": "\r", "t": "\t"}


def _unescape_json_code(raw_inner: str) -> str:
    return re.sub(r'\\(["\\/nrt])', lambda m: _ESCAPE_MAP[m.group(1)], raw_inner).strip()


def extract_code_flexible(raw_text: str) -> str:
    s = (raw_text or "").strip()
    if not s:
        raise ValueError("EmptyModelResponse")
    s_strip = re.sub(r"^```(?:json)?\s*|\s*```$", "", s, flags=re.IGNORECASE).strip() if s.startswith("```") else s
    try:
        obj = json.loads(s_strip)
        if isinstance(obj, dict) and isinstance(obj.get("code"), str) and obj["code"].strip():
            return obj["code"].strip()
    except Exception:
        pass
    for m in re.finditer(r"```json\s*(\{.*?\})\s*```", s, flags=re.DOTALL | re.IGNORECASE):
        try:
            obj = json.loads(m.group(1))
            if isinstance(obj, dict) and isinstance(obj.get("code"), str) and obj["code"].strip():
                return obj["code"].strip()
        except Exception:
            pass
    py_blocks = []
    for m in _PY_FENCE_LANG_RE.finditer(s):
        lang = (m.group(1) or "").strip().lower()
        body = (m.group(2) or "").strip()
        if body and lang in ("python", "py", "python3", "") and not body.lstrip().startswith("{"):
            py_blocks.append(body)
    if py_blocks:
        return py_blocks[-1]
    m_wrap = re.search(r'\{\s*"code"\s*:\s*"(.*)"\s*\}', s, flags=re.DOTALL)
    if m_wrap:
        cand_raw = m_wrap.group(1).strip()
        cand_unesc = _unescape_json_code(cand_raw)
        for cand in (cand_raw, cand_unesc):
            try:
                ast.parse(cand)
                return cand
            except SyntaxError:
                pass
        return cand_unesc if ("\\nimport " in cand_raw or "\\ndef " in cand_raw) else cand_raw
    dec = json.JSONDecoder()
    pos = 0
    while True:
        idx = s.find("{", pos)
        if idx < 0:
            break
        try:
            obj, _ = dec.raw_decode(s, idx)
            if isinstance(obj, dict) and isinstance(obj.get("code"), str) and obj["code"].strip():
                return obj["code"].strip()
        except Exception:
            pass
        pos = idx + 1
    fence_any = extract_python_code_fence(s)
    if fence_any and ("import " in fence_any or "FINAL_OBJECTIVE" in fence_any or "coptpy" in fence_any):
        return fence_any
    raise ValueError("MalformedCodeResponse")


def select_benchmark_cases(
    bname: str,
    *,
    exclude_suspect_16: bool,
    only_cases: list[str] | None,
) -> list[str]:
    work = RUNS[bname]
    ensure_shared_v3_inputs(work)
    ensure_public_inputs(work)
    all_ids = sorted(p.stem for p in (work / "inputs/prompts_no_rag").glob("*.json"))
    if bname == "optibench_sep" and exclude_suspect_16:
        all_ids = [cid for cid in all_ids if cid not in OPTIBENCH_SEP_SUSPECT_16]
    if only_cases is not None:
        wanted = set(only_cases)
        all_ids = [cid for cid in all_ids if cid in wanted]
    return all_ids


def _check_done(arm_dir: Path, method: str, effort: str, bname: str, cases: list[str], solver_limit: int) -> dict | None:
    sp = arm_dir / "summary.json"
    cp = arm_dir / "scores.csv"
    if not sp.is_file() or not cp.is_file():
        return None
    try:
        prev = read(sp)
        if not prev.get("complete"):
            return None
        if prev.get("n") != len(cases) or int(prev.get("solver_limit", solver_limit)) != int(solver_limit):
            return None
        with cp.open("r", encoding="utf-8-sig", newline="") as f:
            ids = [r["case_id"].strip() for r in csv.DictReader(f)]
        if sorted(ids) != sorted(cases):
            return None
        log(f"SKIP_DONE [{method}/{effort}/{bname}] correct={prev.get('correct')}/{prev.get('n')}")
        return prev
    except Exception:
        return None


def _write_arm_outputs(
    *,
    arm_dir: Path,
    method: str,
    effort: str,
    bname: str,
    model_name: str,
    solver_limit: int,
    rows: list[dict],
    status_counts: dict[str, int],
    elapsed_s: float,
    exclude_suspect_16: bool,
) -> dict:
    arm_dir.mkdir(parents=True, exist_ok=True)
    tmp_csv = arm_dir / f"scores.csv.tmp.{uuid.uuid4().hex}"
    with tmp_csv.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp_csv, arm_dir / "scores.csv")

    correct = sum(int(r["correct"]) for r in rows)
    n = len(rows)
    summary = {
        "complete": True,
        "method": method,
        "model": model_name,
        "effort": effort,
        "benchmark": bname,
        "exclude_suspect_16": bool(exclude_suspect_16 and bname == "optibench_sep"),
        "solver_limit": solver_limit,
        "n": n,
        "correct": correct,
        "accuracy_pct": round(100.0 * correct / max(1, n), 2),
        "status_counts": status_counts,
        "total_llm_calls": sum(int(r.get("llm_calls") or 0) for r in rows),
        "total_prompt_tokens": sum(int(r.get("prompt_tokens") or 0) for r in rows),
        "total_completion_tokens": sum(int(r.get("completion_tokens") or 0) for r in rows),
        "total_reasoning_tokens": sum(int(r.get("reasoning_tokens") or 0) for r in rows),
        "elapsed_seconds": round(elapsed_s, 2),
        "case_ids_sha256": sha256(",".join(sorted(r["case_id"] for r in rows)).encode("utf-8")).hexdigest(),
    }
    tmp_sum = arm_dir / f"summary.json.tmp.{uuid.uuid4().hex}"
    tmp_sum.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp_sum, arm_dir / "summary.json")
    log(
        f"DONE [{method}/{effort}/{bname}] correct={correct}/{n} ({summary['accuracy_pct']:.2f}%) "
        f"statuses={status_counts} elapsed={summary['elapsed_seconds']}s"
    )
    return summary


def run_single_pass_arm(
    *,
    method: str,
    bname: str,
    effort: str,
    cases: list[str],
    arm_dir: Path,
    engine: HTTPBaselineEngine,
    workers: int,
    solver_limit: int,
    exclude_suspect_16: bool,
) -> dict:
    assert method in ("native_no_rag", "orlm_copt")
    prev = _check_done(arm_dir, method, effort, bname, cases, solver_limit)
    if prev is not None:
        return prev

    work = RUNS[bname]
    enable_thinking = effort != "disabled"
    t0 = time.monotonic()
    gen_records: dict[str, tuple[str | None, dict[str, int], str | None]] = {}

    def gen_one(q: str):
        raw_prompt = read(work / "inputs/prompts_no_rag" / f"{q}.json")
        user_q = clean_user_question(raw_prompt["messages"][1]["content"])
        if method == "orlm_copt":
            q_clean = re.sub(r"^\s*TARGET QUESTION:\s*", "", user_q).strip()
            if has_public_inputs(work, q):
                q_clean += ORLM_EXTERNAL_NOTE
            base_msgs = [{"role": "user", "content": ORLM_PROMPT_TEMPLATE.format(question=q_clean)}]
        else:
            base_msgs = [{"role": "system", "content": NATIVE_NORAG_SYSTEM}, {"role": "user", "content": user_q}]

        ptoks = ctoks = rtoks = calls = 0
        for n in range(3):
            msgs = [dict(m) for m in base_msgs]
            temp = min(0.85, (0.20 if method == "orlm_copt" else 0.65) + 0.10 * n)
            if n >= 1 and method == "native_no_rag":
                msgs[-1]["content"] += '\n\nIMPORTANT: Return ONLY valid JSON `{"code": "..."}` containing the Python 3 script.'
            try:
                res = engine.submit(msgs, enable_thinking=enable_thinking, max_ans_tokens=4096, temperature=temp)
                ptoks += res.in_tokens
                ctoks += res.out_tokens
                rtoks += res.reasoning_tokens
                calls += 1
                code = extract_code_flexible(res.raw_content)
                if method == "orlm_copt":
                    code = code + COPT_STDOUT_EPILOGUE
                return q, (
                    code,
                    {"llm_calls": calls, "prompt_tokens": ptoks, "completion_tokens": ctoks, "reasoning_tokens": rtoks},
                    None,
                )
            except Exception as exc:
                if n == 2:
                    return q, (
                        None,
                        {"llm_calls": calls, "prompt_tokens": ptoks, "completion_tokens": ctoks, "reasoning_tokens": rtoks},
                        str(exc)[:500],
                    )
                WAIT_EVT.wait(0.2)
        return q, (None, {"llm_calls": calls, "prompt_tokens": 0, "completion_tokens": 0, "reasoning_tokens": 0}, "exhausted")

    with ThreadPoolExecutor(max_workers=min(workers, max(1, len(cases)))) as pool:
        for q, rec in pool.map(gen_one, cases):
            gen_records[q] = rec

    exec_map: dict[str, dict] = {}

    def solve_one(q: str):
        code, umeta, g_err = gen_records[q]
        if code is None:
            res = {"status": "generation_error", "objective": None, "elapsed_seconds": 0.0, "stderr": g_err or ""}
        else:
            res = execute_script_isolated(work, q, code, timeout=solver_limit)
        res["usage"] = umeta
        res["code"] = code or ""
        return q, res

    with ThreadPoolExecutor(max_workers=min(SOLVER_CONCURRENCY, max(1, len(cases)))) as pool:
        for q, res in pool.map(solve_one, cases):
            exec_map[q] = res

    refs = {r["id"]: r for r in read(work / "inputs/test_set.json")}
    rows = []
    status_counts: dict[str, int] = {}
    cases_dir = arm_dir / "cases"
    cases_dir.mkdir(parents=True, exist_ok=True)
    for q in cases:
        pub = exec_map[q]
        ok = grade_result(pub, refs[q])
        st = str(pub.get("status") or "unknown")
        status_counts[st] = status_counts.get(st, 0) + 1
        u = pub["usage"]
        qdir = cases_dir / q
        qdir.mkdir(parents=True, exist_ok=True)
        if pub.get("code"):
            (qdir / "script.py").write_text(pub["code"], encoding="utf-8")
        dump(qdir / "public_result.json", {k: v for k, v in pub.items() if k != "code"})
        rows.append({
            "case_id": q,
            "method": method,
            "status": st,
            "pred_objective": pub.get("objective"),
            "gold_objective": refs[q].get("gold"),
            "reference_kind": refs[q].get("reference_kind", "finite_objective"),
            "correct": int(ok),
            "elapsed_seconds": pub.get("elapsed_seconds", 0.0),
            "llm_calls": u["llm_calls"],
            "prompt_tokens": u["prompt_tokens"],
            "completion_tokens": u["completion_tokens"],
            "reasoning_tokens": u["reasoning_tokens"],
        })

    return _write_arm_outputs(
        arm_dir=arm_dir,
        method=method,
        effort=effort,
        bname=bname,
        model_name=engine.model_name,
        solver_limit=solver_limit,
        rows=rows,
        status_counts=status_counts,
        elapsed_s=time.monotonic() - t0,
        exclude_suspect_16=exclude_suspect_16,
    )


def run_ccfa_baseline_arm(
    *,
    method: str,
    bname: str,
    effort: str,
    cases: list[str],
    arm_dir: Path,
    engine: HTTPBaselineEngine,
    workers: int,
    solver_limit: int,
    exclude_suspect_16: bool,
) -> dict:
    prev = _check_done(arm_dir, method, effort, bname, cases, solver_limit)
    if prev is not None:
        return prev

    work = RUNS[bname]
    runner_fn = _get_ccfa_runner(method)
    cases_dir = arm_dir / "cases"
    cases_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()

    def process_one(q: str):
        cdir = cases_dir / q
        cdir.mkdir(parents=True, exist_ok=True)
        raw_prompt = read(work / "inputs/prompts_no_rag" / f"{q}.json")
        user_q = clean_user_question(raw_prompt["messages"][1]["content"])
        llm = BaselineLLMClient(engine, effort)
        try:
            rec = runner_fn(work, q, user_q, llm, solver_limit=solver_limit)
        except Exception as exc:
            rec = {
                "case_id": q,
                "method": method,
                "status": "pipeline_error",
                "returncode": -3,
                "objective": None,
                "elapsed_seconds": 0.0,
                "stdout": "",
                "stderr": f"{type(exc).__name__}: {exc}"[:1200],
                "code": "",
                "meta": {},
                "usage": llm.usage_dict(),
            }
        code_txt = rec.pop("code", "")
        if code_txt:
            (cdir / "script.py").write_text(code_txt, encoding="utf-8")
        dump(cdir / "public_result.json", rec)
        return q

    outer_cap = min(8, workers) if method == "autoformulator" else workers
    with ThreadPoolExecutor(max_workers=min(max(1, outer_cap), max(1, len(cases)))) as pool:
        for _ in pool.map(process_one, cases):
            pass

    refs = {r["id"]: r for r in read(work / "inputs/test_set.json")}
    rows = []
    status_counts: dict[str, int] = {}
    for q in cases:
        pub = read(cases_dir / q / "public_result.json")
        ok = grade_result(pub, refs[q])
        st = str(pub.get("status") or "unknown")
        status_counts[st] = status_counts.get(st, 0) + 1
        u = pub.get("usage") or {}
        rows.append({
            "case_id": q,
            "method": method,
            "status": st,
            "pred_objective": pub.get("objective"),
            "gold_objective": refs[q].get("gold"),
            "reference_kind": refs[q].get("reference_kind", "finite_objective"),
            "correct": int(ok),
            "elapsed_seconds": pub.get("elapsed_seconds", 0.0),
            "llm_calls": int(u.get("llm_calls", 0)),
            "prompt_tokens": int(u.get("prompt_tokens", 0)),
            "completion_tokens": int(u.get("completion_tokens", 0)),
            "reasoning_tokens": int(u.get("reasoning_tokens", 0)),
        })

    return _write_arm_outputs(
        arm_dir=arm_dir,
        method=method,
        effort=effort,
        bname=bname,
        model_name=engine.model_name,
        solver_limit=solver_limit,
        rows=rows,
        status_counts=status_counts,
        elapsed_s=time.monotonic() - t0,
        exclude_suspect_16=exclude_suspect_16,
    )


def _sum_v42_case_usage(case_dir: Path) -> dict[str, int]:
    ptoks = ctoks = rtoks = calls = 0
    for ufp in case_dir.rglob("api_usage.jsonl"):
        try:
            for ln in ufp.read_text(encoding="utf-8").splitlines():
                if not ln.strip():
                    continue
                ev = json.loads(ln)
                if ev.get("status") != "ok":
                    continue
                u = ev.get("usage") or {}
                ptoks += int(u.get("prompt_tokens") or 0)
                ctoks += int(u.get("completion_tokens") or 0)
                rtoks += int((u.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0)
                calls += 1
        except Exception:
            pass
    return {
        "llm_calls": calls,
        "prompt_tokens": ptoks,
        "completion_tokens": ctoks,
        "reasoning_tokens": rtoks,
    }


def run_r3_fusion_arm(
    *,
    bname: str,
    effort: str,
    cases: list[str],
    arm_dir: Path,
    args,
    index: Index,
    exclude_suspect_16: bool,
) -> dict:
    prev = _check_done(arm_dir, "v3_fusion", effort, bname, cases, args.solver_limit)
    if prev is not None:
        return prev

    os.environ["AI4OPT_RELAXED_SANDBOX"] = "1"
    provider, model_name = resolve_cli_provider(args, REPO_ROOT)
    work = RUNS[bname]
    raw_dir = arm_dir / "_v42_run"
    raw_dir.mkdir(parents=True, exist_ok=True)

    cfg = r3_fusion.FusionSettings(
        whole_rag="on",
        planning="anchor_split",
        local_rag="targeted",
        completion="gated",
        rounds=2,
        branch_mode="complementary",
        selection="fusion",
        verify=True,
        solver_limit=args.solver_limit,
        build_limit=60,
        budget="per_solve",
        local_budget=1800,
        anchors="rerank",
    )
    meta = dict(
        model=model_name,
        provider=provider.url,
        effort=effort,
        sandbox="relaxed",
        corpus_sha256=_sha(CORPUS),
        pitfalls_sha256=_sha(CORPUS.with_name("pitfalls_v3.json")),
    )

    def make_client(folder: Path):
        return ModelClient(folder, effort, model_name, api_workers=max(1, args.workers), provider=provider)

    t0 = time.monotonic()
    rep = r3_fusion.run(
        work,
        cases,
        raw_dir,
        cfg,
        index,
        make_client,
        workers=min(args.workers, max(1, len(cases))),
        metadata=meta,
    )
    if not rep.get("complete"):
        raise RuntimeError(f"R3-Fusion incomplete on {effort}/{bname}: {rep.get('errors')}")

    refs = {r["id"]: r for r in read(work / "inputs/test_set.json")}
    rows = []
    status_counts: dict[str, int] = {}
    for q in cases:
        qsrc = raw_dir / "cases" / q
        sel_res = read(qsrc / "selected/result.json")
        u = _sum_v42_case_usage(qsrc)
        st = str(sel_res.get("status") or "unknown")
        pred_obj = (sel_res.get("solver") or {}).get("objective")
        ok = bool(sel_res.get("correct"))
        elap = float(sel_res.get("solver_spent_seconds") or (sel_res.get("solver") or {}).get("wall_time") or 0.0)
        status_counts[st] = status_counts.get(st, 0) + 1
        rows.append({
            "case_id": q,
            "method": "v3_fusion",
            "status": st,
            "pred_objective": pred_obj,
            "gold_objective": refs[q].get("gold"),
            "reference_kind": refs[q].get("reference_kind", "finite_objective"),
            "correct": int(ok),
            "elapsed_seconds": round(elap, 4),
            "llm_calls": u["llm_calls"],
            "prompt_tokens": u["prompt_tokens"],
            "completion_tokens": u["completion_tokens"],
            "reasoning_tokens": u["reasoning_tokens"],
        })

    return _write_arm_outputs(
        arm_dir=arm_dir,
        method="v3_fusion",
        effort=effort,
        bname=bname,
        model_name=model_name,
        solver_limit=args.solver_limit,
        rows=rows,
        status_counts=status_counts,
        elapsed_s=time.monotonic() - t0,
        exclude_suspect_16=exclude_suspect_16,
    )


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Unified multi-model evaluator for Native No-RAG, ORLM-COPT, R3-Fusion, OptiTree, ReLoop, SAC-Opt, and AutoFormulator."
    )
    ap.add_argument("--provider", choices=("vllm", "openai", "maas", "deepseek"), default="vllm")
    ap.add_argument("--base-url", default="http://127.0.0.1:8000/v1", help="OpenAI-compatible endpoint URL (for vllm / openai)")
    ap.add_argument("--key-file", type=Path, default=None, help="Optional API key file")
    ap.add_argument("--model", required=True, help="Served model identifier (e.g. meta-llama/Llama-3.1-8B-Instruct, CardinalOperations/ORLM-LLaMA-3-8B, Qwen/Qwen3-8B)")
    ap.add_argument(
        "--methods",
        nargs="+",
        choices=SUPPORTED_METHODS,
        default=["native_no_rag", "v3_fusion"],
        help="Methods to evaluate (use `all6` for all 6 main paper methods, or include `orlm_copt` for ORLM-LLaMA-3-8B)",
    )
    ap.add_argument(
        "--suite",
        choices=("custom", "clean566", "full582", "clean666"),
        default="custom",
        help="Preset benchmark suite: clean566 (6 main benchmarks minus 16 suspect OptiBench-Sep items), full582 (unfiltered 6 main benchmarks), clean666 (clean566 + lit_hard_100)",
    )
    ap.add_argument("--benchmarks", nargs="+", choices=ALL_BENCHMARKS, default=["industryor_pure_81"])
    ap.add_argument("--exclude-suspect-16", action="store_true", help="Exclude the 16 audited suspect items when running optibench_sep (77 -> 61)")
    ap.add_argument(
        "--efforts",
        nargs="+",
        choices=("auto", "disabled", "low"),
        default=["auto"],
        help="`auto` runs `disabled` & `low` for native thinking models (e.g. Qwen3) and `disabled` for standard instruction models (e.g. Llama-3.1-8B-Instruct, ORLM-8B)",
    )
    ap.add_argument("--cases", nargs="+", default=None, help="Optional subset of case IDs for quick smoke testing")
    ap.add_argument("--workers", type=int, default=16, help="Concurrent problem/API workers")
    ap.add_argument("--solver-limit", type=int, default=3600, help="Per-solve time limit in seconds (default: 3600 = 1 hour)")
    ap.add_argument("--out-root", type=Path, required=True, help="Output root directory")
    args = ap.parse_args()

    methods: list[str] = []
    for m in args.methods:
        if m == "all6":
            for x in MAIN_6_METHODS:
                if x not in methods:
                    methods.append(x)
        elif m not in methods:
            methods.append(m)

    if args.suite == "clean566":
        benchmarks = list(MAIN_6_BENCHMARKS)
        exclude_suspect = True
    elif args.suite == "full582":
        benchmarks = list(MAIN_6_BENCHMARKS)
        exclude_suspect = False
    elif args.suite == "clean666":
        benchmarks = list(MAIN_6_BENCHMARKS) + ["lit_hard_100"]
        exclude_suspect = True
    else:
        benchmarks = list(args.benchmarks)
        exclude_suspect = bool(args.exclude_suspect_16)

    efforts: list[str] = []
    for e in args.efforts:
        if e == "auto":
            auto_list = ["disabled", "low"] if is_native_thinking_model(args.model) else ["disabled"]
            for x in auto_list:
                if x not in efforts:
                    efforts.append(x)
        elif e not in efforts:
            efforts.append(e)

    api_key = args.key_file.read_text(encoding="utf-8-sig").strip() if args.key_file else None
    base_url_arg = args.base_url if args.provider in ("vllm", "openai") else None
    args.base_url = base_url_arg

    engine = HTTPBaselineEngine(
        provider_kind=args.provider,
        base_url=base_url_arg,
        api_key=api_key,
        model_name=args.model,
        max_concurrency=max(8, args.workers * 2),
    )

    index: Index | None = None
    if "v3_fusion" in methods:
        index = Index(fields=SEARCH_FIELDS)
        _ = index.tokenizer

    out_root = args.out_root.resolve()
    out_root.mkdir(parents=True, exist_ok=True)
    summary_rows: list[dict] = []

    for eff in efforts:
        for bname in benchmarks:
            cases = select_benchmark_cases(bname, exclude_suspect_16=exclude_suspect, only_cases=args.cases)
            if not cases:
                continue
            for method in methods:
                arm_dir = out_root / method / eff / bname
                log(f"START [{method}/{eff}/{bname}] model={args.model} cases={len(cases)} solver_limit={args.solver_limit}s")
                if method in ("native_no_rag", "orlm_copt"):
                    rep = run_single_pass_arm(
                        method=method,
                        bname=bname,
                        effort=eff,
                        cases=cases,
                        arm_dir=arm_dir,
                        engine=engine,
                        workers=args.workers,
                        solver_limit=args.solver_limit,
                        exclude_suspect_16=exclude_suspect,
                    )
                elif method == "v3_fusion":
                    assert index is not None
                    rep = run_r3_fusion_arm(
                        bname=bname,
                        effort=eff,
                        cases=cases,
                        arm_dir=arm_dir,
                        args=args,
                        index=index,
                        exclude_suspect_16=exclude_suspect,
                    )
                else:
                    rep = run_ccfa_baseline_arm(
                        method=method,
                        bname=bname,
                        effort=eff,
                        cases=cases,
                        arm_dir=arm_dir,
                        engine=engine,
                        workers=args.workers,
                        solver_limit=args.solver_limit,
                        exclude_suspect_16=exclude_suspect,
                    )
                summary_rows.append({
                    "model": args.model,
                    "effort": eff,
                    "method": method,
                    "benchmark": bname,
                    "n": rep["n"],
                    "correct": rep["correct"],
                    "accuracy_pct": f"{rep['accuracy_pct']:.2f}",
                    "total_llm_calls": rep["total_llm_calls"],
                    "elapsed_seconds": rep["elapsed_seconds"],
                })

    if summary_rows:
        overall_csv = out_root / "overall_summary.csv"
        with overall_csv.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
            w.writeheader()
            w.writerows(summary_rows)
        log(f"OVERALL_SUMMARY_SAVED -> {overall_csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
