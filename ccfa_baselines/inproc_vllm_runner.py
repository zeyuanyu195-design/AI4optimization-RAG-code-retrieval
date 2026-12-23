#!/usr/bin/env python3
"""Unified SenseCore H100 / MIG Qwen3-8B Evaluator for the 6-Method × 5-Benchmark (388-problem)
× 2-Thinking-Tier (`disabled` [0 thinking tokens] and `low` [strict 2560 thinking-token cap]) Suite.

Evaluated methods in `--plan goal388`:
  1. native_no_rag  : Pure single-pass Native Python Solver No-RAG (0 repair rounds)
  2. v3_fusion      : Complete R3-Fusion (--preset v3 + relaxed sandbox + verified v4_2 fixes)
  3. optitree       : Complete OptiTree (NeurIPS 2025, official ds_tree.jsonl + up to 4 debug rounds)
  4. reloop         : Complete ReLoop (NeurIPS 2026, 4-stage + L1 IIS + L2 CPT/OPT + repair)
  5. sacopt         : Complete SAC-Opt (ICML 2026, modular + 5-iter backward semantic-anchor update)
  6. autoformulator : Complete AutoFormulator (ICML 2025, online 5-stage MCTS with verbatim prompts)
"""
from __future__ import annotations

import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
import csv
from dataclasses import dataclass, field
from hashlib import sha256
import json
import os
from pathlib import Path
import queue
import random
import re
import shutil
import threading
import time
import uuid

os.environ["AI4OPT_RELAXED_SANDBOX"] = "1"
os.environ.setdefault("VLLM_WORKER_MULTIPROC_METHOD", "spawn")
os.environ.setdefault("VLLM_NO_USAGE_STATS", "1")
os.environ.setdefault("DO_NOT_TRACK", "1")

from v4_2 import adapter, r3_fusion, v3_rag
from v4_2.adapter import HTTPProvider, ModelClient
from v4_2.data import CORPUS, RUNS, dump, ensure_public_inputs, ensure_shared_v3_inputs, read
from v4_2.r3_front import SEARCH_FIELDS
from v4_2.r3_plus import _sha
from v4_2.retrieval import Index

from ccfa_baselines.common import (
    DEFAULT_ANS_MAX_TOKENS,
    LOW_THINK_MAX_TOKENS,
    SOLVER_CONCURRENCY,
    SOLVER_SLOTS,
    WAIT_EVT,
    BaselineLLMClient,
    clean_user_question,
    compact_wide_csv_preview,
    execute_script_isolated,
    grade_result,
    log,
)
from ccfa_baselines.autoformulator_runner import run_autoformulator_case
from ccfa_baselines.optimus_runner import run_optimus_case
from ccfa_baselines.optitree_runner import run_optitree_case
from ccfa_baselines.reloop_runner import run_reloop_case
from ccfa_baselines.sacopt_runner import run_sacopt_case

RUNNER_REVISION = "goal388_rev2_codex_verified"
MODEL_DIR = Path("/mnt/afs/share-folder/Qwen3-8B")
ALL_6_BENCHMARKS = (
    "optibench_sep",
    "industryor_pure_81",
    "mamo_complexlp_pure_113",
    "logior",
    "orbench",
    "optmath",
    "lit_hard_100",
)
ALL_5_BENCHMARKS = ALL_6_BENCHMARKS
FAIR_BENCHMARKS = ("logior", "orbench", "optmath")
ALL_METHODS = (
    "native_no_rag",
    "v3_rag",
    "v3_fusion",
    "optitree",
    "reloop",
    "sacopt",
    "autoformulator",
    "optimus",
)
CCFA_RUNNERS = {
    "optitree": run_optitree_case,
    "reloop": run_reloop_case,
    "sacopt": run_sacopt_case,
    "autoformulator": run_autoformulator_case,
    "optimus": run_optimus_case,
}

_PROC_TAG = f"{os.getpid()}_{uuid.uuid4().hex[:8]}"
_TMP_JOBS_V42 = Path(f"/tmp/ai4opt_hi_jobs_{_PROC_TAG}")
_TMP_WORK_ROOT = Path(f"/tmp/fair117_local_{_PROC_TAG}")
_RERANK_CACHE_LOCK = threading.Lock()
_SHARED_INIT_LOCK = threading.Lock()

_PY_FENCE_LANG_RE = re.compile(r"```([A-Za-z0-9_+-]*)[ \t]*\r?\n(.*?)```", re.DOTALL)
_PY_BLOCK_RE = re.compile(r"```(?:python)?\s*(def\s+(?:build_model|audit_model|audit_pair)\s*\(.*?)```", re.DOTALL)
_STRICT_PROMPT_SPAN_RE = re.compile(
    r"Allowed builtins: range \(at most 20000 entries per call\).*?"
    r"Standard model construction should need only list/dict comprehensions and for loops\.",
    re.DOTALL,
)
_RELAXED_PROMPT_REPLACEMENT = (
    "Standard Python 3 syntax (loops, comprehensions, helper functions, set/dict/list/string methods "
    "such as set.add() or .sort(), and pure-computation standard modules such as math, collections, "
    "itertools, re) is supported inside the isolated sandbox. Use only the provided read_csv, "
    "read_csv_rows, read_json, and parse_literal helpers for declared input files (no direct file, "
    "OS, or network access)."
)

NATIVE_NORAG_SYSTEM = """You are an operations research expert. Write a standalone, executable Python 3 script to formulate and solve the TARGET QUESTION as a mathematical optimization model (LP / MILP) and print its optimal objective value.

ENVIRONMENT & LIBRARIES:
- Python 3.12 with standard library (`csv`, `json`, `math`, `collections`, `itertools`, `re`) and pre-installed open-source packages: `numpy`, `pandas`, `scipy` (`scipy.optimize.milp`, `scipy.optimize.linprog`, `Bounds`, `LinearConstraint`), `pulp` (`pulp.PULP_CBC_CMD(msg=False)` or `pulp.HiGHS(msg=False)`), and `highspy`.
- Do NOT import commercial or uninstalled packages such as `gurobipy`, `cplex`, `cvxpy`, or `ortools`.
- Any declared input files (e.g., `./data/*.csv`, `data/*.csv`, `instance.json`, `*.csv`) exist directly in the current working directory at their declared relative paths. Read the complete files from disk rather than hardcoding preview rows; check the preview carefully to see whether row 0 is a header row or already a data row.
- Model every stated constraint and variable domain (`continuous`, `integer`, or `binary`) accurately.

OUTPUT FORMAT:
- Return ONLY JSON `{"code": "..."}` where `"code"` is the complete Python 3 script.
- When executed, your script MUST solve the model and print the final result on stdout using the exact format below:
  - If an optimal solution exists: `FINAL_OBJECTIVE: <numeric_value>` (plain float or int, no units or commas)
  - If the problem is mathematically infeasible: `FINAL_STATUS: INFEASIBLE`"""


def install_gated_evaluator() -> None:
    if getattr(adapter._evaluator.evaluate_code, "_is_fair117_gated", False):
        return
    orig_eval = adapter._evaluator.evaluate_code

    def _gated_evaluate_code(code_path, job_directory, *args, **kwargs):
        tmp_job = _TMP_JOBS_V42 / f"{os.getpid()}_{uuid.uuid4().hex}"
        tmp_job.mkdir(parents=True, exist_ok=True)
        try:
            with SOLVER_SLOTS:
                return orig_eval(code_path, tmp_job, *args, **kwargs)
        finally:
            shutil.rmtree(tmp_job, ignore_errors=True)

    _gated_evaluate_code._is_fair117_gated = True  # type: ignore[attr-defined]
    adapter._evaluator.evaluate_code = _gated_evaluate_code


install_gated_evaluator()


def shard_cases_multi(all_ids: list[str], shard_specs: list[str]) -> list[str]:
    if not shard_specs:
        raise ValueError("shard_specs cannot be empty")
    ordered = sorted(all_ids)
    picked = []
    seen = set()
    for sp in shard_specs:
        parts = sp.split("/")
        if len(parts) != 2:
            raise ValueError(f"Invalid shard spec: {sp}")
        s_idx, s_num = int(parts[0]), int(parts[1])
        if s_num <= 0 or not (0 <= s_idx < s_num):
            raise ValueError(f"Out-of-range shard spec: {sp}")
        for i, q in enumerate(ordered):
            if i % s_num == s_idx and q not in seen:
                seen.add(q)
                picked.append(q)
    return sorted(picked)


def relax_wire_content(text: str) -> str:
    relaxed = _STRICT_PROMPT_SPAN_RE.sub(_RELAXED_PROMPT_REPLACEMENT, text)
    relaxed = relaxed.replace("no imports, ", "only pure-computation standard imports (math, collections, itertools, re), ")
    return compact_wide_csv_preview(relaxed)


_ESCAPE_MAP = {'"': '"', "\\": "\\", "/": "/", "n": "\n", "r": "\r", "t": "\t"}


def _unescape_json_code(raw_inner: str) -> str:
    return re.sub(r'\\(["\\/nrt])', lambda m: _ESCAPE_MAP[m.group(1)], raw_inner).strip()


def extract_code_from_response(raw_text: str) -> str:
    s = raw_text.strip()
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
        return cand_unesc if ("\\nimport " in cand_raw or "\\nfor " in cand_raw or "\\ndef " in cand_raw) else cand_raw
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
    raise ValueError("MalformedCodeJSON")


def detect_request_kind(messages: list[dict]) -> str:
    if not messages:
        return "json"
    sys_txt = messages[0].get("content", "")
    last_tail = messages[-1].get("content", "")[-800:]
    if bool(re.search(r'\{\s*"code"\s*:', last_tail)) or (
        '"code"' in sys_txt and ("build_model" in sys_txt or "FINAL_OBJECTIVE" in sys_txt)
    ):
        return "code"
    if "Return one JSON object with exactly sets, parameters, variables, objective, constraints." in sys_txt:
        return "joint"
    return "json"


def extract_json_dict(raw_text: str, prompt_text: str, *, req_kind: str = "json") -> dict:
    s = raw_text.strip()
    is_code = (req_kind == "code") or ('"code"' in prompt_text and req_kind != "joint")
    try:
        obj = adapter._rt.parse_response(s)
        if isinstance(obj, dict) and obj:
            if is_code and isinstance(obj.get("code"), str) and obj["code"].strip():
                return {"code": obj["code"]}
            if not is_code:
                return obj
    except Exception:
        pass
    for m in re.finditer(r"```json\s*(\{.*?\})\s*```", s, flags=re.DOTALL | re.IGNORECASE):
        try:
            obj = json.loads(m.group(1))
            if isinstance(obj, dict) and obj:
                if is_code and isinstance(obj.get("code"), str) and obj["code"].strip():
                    return {"code": obj["code"]}
                if not is_code:
                    return obj
        except Exception:
            pass
    if is_code:
        py_matches = [m.group(1).strip() for m in _PY_BLOCK_RE.finditer(s) if m.group(1).strip()]
        if py_matches:
            return {"code": py_matches[-1]}
        m_wrap = re.search(r'\{\s*"code"\s*:\s*"(.*)"\s*\}', s, flags=re.DOTALL)
        if m_wrap:
            cand_raw = m_wrap.group(1).strip()
            cand_unesc = _unescape_json_code(cand_raw)
            for cand in (cand_raw, cand_unesc):
                try:
                    ast.parse(cand)
                    return {"code": cand}
                except SyntaxError:
                    pass
            chosen = cand_unesc if ("\\ndef " in cand_raw or "\\nimport " in cand_raw or "\\n    " in cand_raw) else cand_raw
            return {"code": chosen}
        m_bare = re.search(r"(def\s+(?:build_model|audit_model|audit_pair)\s*\(.*)", s, flags=re.DOTALL)
        if m_bare:
            body = re.sub(r'\s*(?:```|"\s*\})\s*$', "", m_bare.group(1)).strip()
            if body:
                return {"code": body}
    s_no_py = re.sub(r"```python.*?```", "", s, flags=re.DOTALL | re.IGNORECASE)
    for candidate_src in (s_no_py, re.sub(r",\s*([}\]])", r"\1", s_no_py)):
        dec = json.JSONDecoder()
        candidates = []
        pos = 0
        while True:
            idx = candidate_src.find("{", pos)
            if idx < 0:
                break
            try:
                obj, end_pos = dec.raw_decode(candidate_src, idx)
                if isinstance(obj, dict) and obj:
                    candidates.append((idx, end_pos - idx, obj))
                pos = max(idx + 1, end_pos)
                continue
            except Exception:
                pass
            pos = idx + 1
        if candidates:
            preferred_keys = {"code", "selected", "variables", "objective", "constraints", "verdict", "sets"}
            for _, _, c in sorted(candidates, key=lambda t: (-t[1], t[0])):
                if set(c.keys()) & preferred_keys:
                    return c
            return max(candidates, key=lambda t: t[1])[2]
    raise adapter._rt.TransientAPI("MalformedJSON")


@dataclass
class _UnifiedInferReq:
    chat_text: str
    enable_thinking: bool
    req_kind: str
    max_ans_tokens: int
    temperature: float
    top_p: float
    repetition_penalty: float
    evt: threading.Event = field(default_factory=threading.Event)
    raw_content: str = ""
    reasoning_text: str = ""
    in_tokens: int = 0
    out_tokens: int = 0
    reasoning_tokens: int = 0
    finish_reason: str = "stop"
    err: Exception | None = None


class UnifiedQwen3VllmEngine:
    """Single shared vLLM engine serving both structured JSON/code pipelines (`native_no_rag`,
    `v3_rag`, `v3_fusion`) and freeform CCF-A baseline pipelines (`optitree`, `reloop`, `sacopt`,
    `autoformulator`, `optimus`) with strictly enforced Disabled (0 thinking tokens) and Low
    (<= 2560 thinking tokens + <= answer budget tokens) generation phases.
    """

    MAX_MODEL_LEN = 36864

    def __init__(self, model_dir: Path):
        mem_mib = 80000
        try:
            import torch
            mem_mib = int(torch.cuda.get_device_properties(0).total_memory / (1024 ** 2))
        except Exception:
            pass

        from vllm import LLM, SamplingParams

        self.SamplingParams = SamplingParams
        self.model_dir = Path(model_dir)
        self._json_sp_kw: dict = {}
        self._code_sp_kw: dict = {}
        code_schema = {
            "type": "object",
            "properties": {"code": {"type": "string"}},
            "required": ["code"],
            "additionalProperties": False,
        }
        try:
            import inspect
            sig = inspect.signature(SamplingParams)
            if "structured_outputs" in sig.parameters:
                from vllm.sampling_params import StructuredOutputsParams
                self._json_sp_kw = {"structured_outputs": StructuredOutputsParams(json_object=True)}
                self._code_sp_kw = {"structured_outputs": StructuredOutputsParams(json=code_schema)}
            elif "guided_decoding" in sig.parameters:
                from vllm.sampling_params import GuidedDecodingParams
                self._json_sp_kw = {"guided_decoding": GuidedDecodingParams(json_object=True)}
                self._code_sp_kw = {"guided_decoding": GuidedDecodingParams(json=code_schema)}
        except Exception as exc:
            log(f"WARN: structured output fallback ({exc})")

        is_mig = mem_mib < 50000
        gpu_util = 0.88 if is_mig else 0.90
        self.max_seqs = 32 if is_mig else 64
        t0 = time.monotonic()
        log(
            f"Loading {model_dir} via Unified vLLM (mem_mib={mem_mib}, mig={is_mig}, "
            f"max_seqs={self.max_seqs}, low_think_cap={LOW_THINK_MAX_TOKENS}) ..."
        )
        self.llm = LLM(
            model=str(model_dir),
            trust_remote_code=True,
            dtype="bfloat16",
            max_model_len=self.MAX_MODEL_LEN,
            gpu_memory_utilization=gpu_util,
            max_num_seqs=self.max_seqs,
            disable_log_stats=True,
        )
        self.tokenizer = self.llm.get_tokenizer()
        self.eos_ids: set[int] = set()
        eos_src = getattr(self.tokenizer, "eos_token_id", None)
        if isinstance(eos_src, int):
            self.eos_ids.add(eos_src)
        elif isinstance(eos_src, (list, tuple, set)):
            self.eos_ids.update(int(x) for x in eos_src)
        im_end = self.tokenizer.convert_tokens_to_ids("<|im_end|>")
        if isinstance(im_end, int) and im_end > 0:
            self.eos_ids.add(im_end)
        self.eos_list = sorted(self.eos_ids)

        think_end_id = self.tokenizer.convert_tokens_to_ids("</think>")
        self.think_end_ids = sorted(self.eos_ids | ({int(think_end_id)} if isinstance(think_end_id, int) and think_end_id > 0 else set()))
        think_start_id = self.tokenizer.convert_tokens_to_ids("<think>")
        self.forbid_think_ids = [[int(think_start_id)]] if isinstance(think_start_id, int) and think_start_id > 0 else None

        log(f"Unified vLLM Qwen3-8B ready in {time.monotonic() - t0:.1f}s")

        self._q: queue.Queue[_UnifiedInferReq] = queue.Queue()
        self._stop = False
        self._worker = threading.Thread(target=self._loop, daemon=True)
        self._worker.start()

    def _schema_kw_for(self, req_kind: str) -> dict:
        if req_kind == "freeform":
            return {}
        return self._code_sp_kw if req_kind == "code" else self._json_sp_kw

    def _ans_budget_for(self, req: _UnifiedInferReq) -> int:
        if req.req_kind == "freeform":
            return req.max_ans_tokens
        return 4096 if req.req_kind == "code" else 3072

    def _bound_prompt(self, text: str, reserve_new_tokens: int) -> str:
        max_in = max(4096, self.MAX_MODEL_LEN - reserve_new_tokens - 128)
        ids = self.tokenizer.encode(text, add_special_tokens=False)
        if len(ids) <= max_in:
            return text
        head_keep = min(2048, max_in // 4)
        tail_keep = max_in - head_keep
        kept_ids = ids[:head_keep] + ids[-tail_keep:]
        return self.tokenizer.decode(kept_ids, skip_special_tokens=False)

    def _make_ans_sp(self, req: _UnifiedInferReq, ans_toks: int):
        SP = self.SamplingParams
        extra = dict(self._schema_kw_for(req.req_kind))
        if self.forbid_think_ids:
            extra["bad_words_token_ids"] = self.forbid_think_ids
        try:
            return SP(
                temperature=float(req.temperature),
                top_p=float(req.top_p),
                top_k=20,
                repetition_penalty=float(req.repetition_penalty),
                max_tokens=ans_toks,
                stop_token_ids=self.eos_list,
                **extra,
            )
        except TypeError:
            extra.pop("bad_words_token_ids", None)
            return SP(
                temperature=float(req.temperature),
                top_p=float(req.top_p),
                top_k=20,
                repetition_penalty=float(req.repetition_penalty),
                max_tokens=ans_toks,
                stop_token_ids=self.eos_list,
                **extra,
            )

    def _safe_generate(self, prompts: list[str], sp_list: list):
        try:
            return self.llm.generate(prompts, sp_list, use_tqdm=False)
        except Exception:
            if len(prompts) <= 1:
                raise
            outs = []
            for p, sp in zip(prompts, sp_list):
                outs.extend(self.llm.generate([p], [sp], use_tqdm=False))
            return outs

    def submit(
        self,
        messages: list[dict],
        *,
        enable_thinking: bool,
        req_kind: str = "freeform",
        max_ans_tokens: int = DEFAULT_ANS_MAX_TOKENS,
        temperature: float | None = None,
        top_p: float | None = None,
        repetition_penalty: float | None = None,
    ) -> _UnifiedInferReq:
        if not enable_thinking:
            temp = 0.70 if temperature is None else float(temperature)
            tp = 0.80 if top_p is None else float(top_p)
            rp = 1.05 if repetition_penalty is None else float(repetition_penalty)
        else:
            temp = 0.60 if temperature is None else float(temperature)
            tp = 0.95 if top_p is None else float(top_p)
            rp = 1.03 if repetition_penalty is None else float(repetition_penalty)

        ans_toks = max_ans_tokens if req_kind == "freeform" else (4096 if req_kind == "code" else 3072)
        reserve = ans_toks if not enable_thinking else (LOW_THINK_MAX_TOKENS + ans_toks)
        txt = self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True, enable_thinking=enable_thinking
        )
        req = _UnifiedInferReq(
            chat_text=self._bound_prompt(txt, reserve),
            enable_thinking=enable_thinking,
            req_kind=req_kind,
            max_ans_tokens=max_ans_tokens,
            temperature=temp,
            top_p=tp,
            repetition_penalty=rp,
        )
        self._q.put(req)
        if not req.evt.wait(timeout=900):
            raise TimeoutError("Unified vLLM inference request timed out after 900s")
        if req.err is not None:
            raise req.err
        return req

    def _process_group(self, batch: list[_UnifiedInferReq]) -> None:
        SP = self.SamplingParams
        dis_idxs = [i for i, r in enumerate(batch) if not r.enable_thinking]
        low_idxs = [i for i, r in enumerate(batch) if r.enable_thinking]

        if dis_idxs:
            d_prompts = [batch[i].chat_text for i in dis_idxs]
            d_sps = [self._make_ans_sp(batch[i], self._ans_budget_for(batch[i])) for i in dis_idxs]
            d_outs = self._safe_generate(d_prompts, d_sps)
            for k, i in enumerate(dis_idxs):
                req = batch[i]
                ro = d_outs[k]
                comp = ro.outputs[0]
                decoded = comp.text
                if "<think>" in decoded or "</think>" in decoded:
                    raise RuntimeError("Thinking delimiter emitted in disabled mode")
                req.in_tokens = len(ro.prompt_token_ids)
                req.out_tokens = len(comp.token_ids)
                req.reasoning_tokens = 0
                req.reasoning_text = ""
                req.raw_content = decoded.strip()
                req.finish_reason = comp.finish_reason or "stop"
                req.evt.set()

        if low_idxs:
            # Phase 1: Strictly cap reasoning generation to LOW_THINK_MAX_TOKENS (2560) stopping at </think>
            t_prompts = [batch[i].chat_text for i in low_idxs]
            t_sps = [
                SP(
                    temperature=float(batch[i].temperature),
                    top_p=float(batch[i].top_p),
                    top_k=20,
                    repetition_penalty=float(batch[i].repetition_penalty),
                    max_tokens=LOW_THINK_MAX_TOKENS,
                    stop=["</think>"],
                    stop_token_ids=self.think_end_ids,
                )
                for i in low_idxs
            ]
            t_outs = self._safe_generate(t_prompts, t_sps)

            # Phase 2: Generate answer using prefix-cached reasoning + identical guided schema / request params (fixes C05, M15, M16, M17)
            a_prompts: list[str] = []
            a_sps = []
            think_records: list[tuple[str, int, int]] = []
            for k, i in enumerate(low_idxs):
                req = batch[i]
                ro = t_outs[k]
                in_len = len(ro.prompt_token_ids)
                comp_t = ro.outputs[0]
                raw_t = comp_t.text
                if "</think>" in raw_t:
                    raw_t = raw_t.split("</think>", 1)[0]
                think_clean = re.sub(r"^\s*<think>\s*", "", raw_t).strip()
                r_toks = len(comp_t.token_ids)
                ans_toks = self._ans_budget_for(req)
                chat_open = "" if req.chat_text.rstrip().endswith("<think>") else "<think>\n"
                prefix = self._bound_prompt(
                    req.chat_text + chat_open + think_clean + "\n</think>\n\n",
                    ans_toks,
                )
                a_prompts.append(prefix)
                a_sps.append(self._make_ans_sp(req, ans_toks))
                think_records.append((think_clean, in_len, r_toks))

            a_outs = self._safe_generate(a_prompts, a_sps)
            for k, i in enumerate(low_idxs):
                req = batch[i]
                think_clean, in_len, r_toks = think_records[k]
                comp_a = a_outs[k].outputs[0]
                ans_txt = comp_a.text.strip()
                if "</think>" in ans_txt:
                    ans_txt = ans_txt.split("</think>", 1)[-1].strip()
                req.in_tokens = in_len
                req.reasoning_tokens = r_toks
                req.out_tokens = r_toks + len(comp_a.token_ids)
                req.reasoning_text = think_clean
                req.raw_content = ans_txt
                req.finish_reason = comp_a.finish_reason or "stop"
                req.evt.set()

    def _loop(self) -> None:
        pending: list[_UnifiedInferReq] = []
        while not self._stop:
            if not pending:
                try:
                    pending.append(self._q.get(timeout=0.5))
                except queue.Empty:
                    continue
                deadline = time.monotonic() + 0.055
                while time.monotonic() < deadline and len(pending) < self.max_seqs:
                    try:
                        pending.append(self._q.get_nowait())
                    except queue.Empty:
                        WAIT_EVT.wait(0.008)
            else:
                while len(pending) < self.max_seqs:
                    try:
                        pending.append(self._q.get_nowait())
                    except queue.Empty:
                        break
            chosen = pending[: self.max_seqs]
            pending = pending[self.max_seqs :]
            try:
                self._process_group(chosen)
            except Exception as exc:
                for r in chosen:
                    if not r.evt.is_set():
                        r.err = exc
                        r.evt.set()


class InProcessQwen3Provider(HTTPProvider):
    def __init__(self, engine: UnifiedQwen3VllmEngine):
        super().__init__(
            "local-h100-fair117://Qwen/Qwen3-8B",
            key="sk-local-h100-qwen3-8b-fair117",
            pace_seconds=0.0,
            max_attempts=4,
        )
        self.engine = engine

    def call_api(self, wire: dict, key: str) -> dict:
        enable_thinking = bool((wire.get("chat_template_kwargs") or {}).get("enable_thinking", False))
        base_messages = wire["messages"]
        prompt_joined = "\n".join(m.get("content", "") for m in base_messages)
        req_kind = detect_request_kind(base_messages)

        acc_ptoks = 0
        acc_ctoks = 0
        acc_rtoks = 0

        for n in range(self.max_attempts):
            msgs = [dict(m) for m in base_messages]
            if not enable_thinking:
                temp, top_p, rep_pen = min(0.88, 0.70 + 0.06 * n), 0.80, 1.05
            else:
                temp, top_p, rep_pen = min(0.88, 0.60 + 0.06 * n), 0.95, 1.03
            if n >= 1:
                msgs[-1] = dict(msgs[-1])
                msgs[-1]["content"] += (
                    "\n\nIMPORTANT: Return ONLY a single valid, concise, properly-escaped JSON object "
                    "matching the requested schema (no markdown fences, no redundant repetition)."
                )
            detail = "UNKNOWN"
            try:
                res = self.engine.submit(
                    msgs,
                    enable_thinking=enable_thinking,
                    req_kind=req_kind,
                    temperature=temp,
                    top_p=top_p,
                    repetition_penalty=rep_pen,
                )
                acc_ptoks += res.in_tokens
                acc_ctoks += res.out_tokens
                acc_rtoks += res.reasoning_tokens
                if not enable_thinking and res.reasoning_tokens > 0:
                    raise RuntimeError("Unexpected reasoning tokens in disabled mode")
                if res.finish_reason == "length" and n < self.max_attempts - 1:
                    raise adapter._rt.TransientAPI("OutputLengthTruncated")
                parsed_dict = extract_json_dict(res.raw_content, prompt_joined, req_kind=req_kind)
                return {
                    "id": "qwen3-8b-" + uuid.uuid4().hex[:12],
                    "object": "chat.completion",
                    "model": self.engine.model_dir.name,
                    "choices": [
                        {
                            "index": 0,
                            "finish_reason": "stop",
                            "raw_finish_reason": res.finish_reason or "stop",
                            "message": {
                                "role": "assistant",
                                "content": json.dumps(parsed_dict, ensure_ascii=False),
                                "reasoning_content": res.reasoning_text,
                            },
                        }
                    ],
                    "usage": {
                        "prompt_tokens": acc_ptoks,
                        "completion_tokens": acc_ctoks,
                        "total_tokens": acc_ptoks + acc_ctoks,
                        "completion_tokens_details": {
                            "reasoning_tokens": acc_rtoks,
                        },
                    },
                }
            except Exception as exc:
                detail = f"{type(exc).__name__}:{exc}"
            log(
                f"qwen3_retry attempt={n+1}/{self.max_attempts} "
                f"effort={'low' if enable_thinking else 'disabled'} kind={req_kind} detail={detail[:180]}"
            )
            if n == self.max_attempts - 1:
                raise RuntimeError(detail)
            WAIT_EVT.wait(0.1 + random.random() * 0.2)
        raise RuntimeError("Qwen3 retries exhausted")


class QwenRelaxedClient(ModelClient):
    def _payload(self, req: dict) -> dict:
        compacted_req = dict(req)
        compacted_req["messages"] = [
            {"role": m["role"], "content": relax_wire_content(m["content"])}
            for m in req["messages"]
        ]
        wire = super()._payload(compacted_req)
        wire["chat_template_kwargs"] = {"enable_thinking": self.effort != "disabled"}
        return wire


def _sum_case_usage(case_dir: Path) -> dict[str, int]:
    """Read v4.2 `api_usage.jsonl` ledgers (and fallback `response.json` if present) accurately (fixes C06)."""
    ptoks = 0
    ctoks = 0
    rtoks = 0
    calls = 0
    usage_files = list(case_dir.rglob("api_usage.jsonl"))
    if usage_files:
        for ufp in usage_files:
            try:
                with ufp.open("r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        ev = json.loads(line)
                        if ev.get("cache_hit"):
                            continue
                        u = ev.get("usage") or {}
                        ptoks += int(u.get("prompt_tokens", 0))
                        ctoks += int(u.get("completion_tokens", 0))
                        rtoks += int((u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0))
                        calls += 1
            except Exception:
                pass
    else:
        for resp_fp in case_dir.rglob("response.json"):
            try:
                d = read(resp_fp)
                u = d.get("usage") or {}
                ptoks += int(u.get("prompt_tokens", 0))
                ctoks += int(u.get("completion_tokens", 0))
                rtoks += int((u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0))
                calls += 1
            except Exception:
                pass
    return {
        "llm_calls": calls,
        "prompt_tokens": ptoks,
        "completion_tokens": ctoks,
        "reasoning_tokens": rtoks,
    }


def _resolve_arm_dir(afs_out_base: Path, method: str, effort: str, bname: str, stag: str, only_cases: list[str] | None) -> Path:
    base_arm = (afs_out_base / method / effort / bname / f"{method}_{stag}").resolve()
    if only_cases is not None:
        digest = sha256(",".join(sorted(only_cases)).encode("utf-8")).hexdigest()[:8]
        return base_arm / "reruns" / f"subset_{digest}"
    return base_arm


def _check_already_done(
    afs_arm_dir: Path,
    *,
    method: str,
    effort: str,
    bname: str,
    shard_specs: list[str],
    cases: list[str],
    solver_limit: int,
    only_cases: list[str] | None,
) -> dict | None:
    """Strict manifest + exact case_id verification before skipping an already-completed shard (fixes C07)."""
    if only_cases is not None:
        return None
    sp = afs_arm_dir / "summary.json"
    cp = afs_arm_dir / "scores.csv"
    if not sp.is_file() or not cp.is_file():
        return None
    try:
        prev = read(sp)
        if prev.get("complete") is not True:
            return None
        if (
            prev.get("method") != method
            or prev.get("effort") != effort
            or prev.get("benchmark") != bname
            or prev.get("n") != len(cases)
            or sorted(prev.get("shard_specs") or []) != sorted(shard_specs)
            or int(prev.get("solver_limit", solver_limit)) != int(solver_limit)
        ):
            return None
        with cp.open("r", encoding="utf-8-sig", newline="") as f:
            csv_ids = [r["case_id"].strip() for r in csv.DictReader(f)]
        if len(csv_ids) != len(set(csv_ids)) or sorted(csv_ids) != sorted(cases):
            return None
        log(f"SKIP_ALREADY_DONE [{afs_arm_dir}] correct={prev.get('correct')}/{prev.get('n')}")
        return prev
    except Exception:
        return None


def _write_standardized_shard_outputs(
    *,
    afs_arm_dir: Path,
    method: str,
    effort: str,
    bname: str,
    shard_specs: list[str],
    stag: str,
    solver_limit: int,
    model_name: str,
    rows: list[dict],
    status_counts: dict[str, int],
    elapsed_s: float,
    extra_meta: dict | None = None,
) -> dict:
    """Atomically publish scores.csv first, then summary.json completion manifest last (fixes M23)."""
    afs_arm_dir.mkdir(parents=True, exist_ok=True)
    tmp_csv = afs_arm_dir / f"scores.csv.tmp.{uuid.uuid4().hex}"
    with tmp_csv.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp_csv, afs_arm_dir / "scores.csv")

    summary = {
        "complete": True,
        "runner_revision": RUNNER_REVISION,
        "method": method,
        "model": model_name,
        "effort": effort,
        "thinking_limit": 0 if effort == "disabled" else LOW_THINK_MAX_TOKENS,
        "solver_limit": solver_limit,
        "benchmark": bname,
        "shard_specs": list(shard_specs),
        "stag": stag,
        "case_ids_sha256": sha256(",".join(sorted(r["case_id"] for r in rows)).encode("utf-8")).hexdigest(),
        "n": len(rows),
        "correct": sum(int(r["correct"]) for r in rows),
        "status_counts": status_counts,
        "total_llm_calls": sum(int(r["llm_calls"]) for r in rows),
        "total_prompt_tokens": sum(int(r["prompt_tokens"]) for r in rows),
        "total_completion_tokens": sum(int(r["completion_tokens"]) for r in rows),
        "total_reasoning_tokens": sum(int(r["reasoning_tokens"]) for r in rows),
        "elapsed_seconds": round(elapsed_s, 2),
    }
    if extra_meta:
        summary.update(extra_meta)
    tmp_sum = afs_arm_dir / f"summary.json.tmp.{uuid.uuid4().hex}"
    tmp_sum.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp_sum, afs_arm_dir / "summary.json")
    log(
        f"BENCH_DONE [{method}/{effort}/{bname}/{stag}] correct={summary['correct']}/{summary['n']} "
        f"calls={summary['total_llm_calls']} statuses={status_counts} elapsed={summary['elapsed_seconds']}s"
    )
    return summary


def run_native_norag_shard(
    *,
    bname: str,
    effort: str,
    cases: list[str],
    shard_specs: list[str],
    stag: str,
    afs_out_base: Path,
    engine: UnifiedQwen3VllmEngine,
    solver_limit: int,
    only_cases: list[str] | None,
) -> dict:
    method = "native_no_rag"
    afs_arm_dir = _resolve_arm_dir(afs_out_base, method, effort, bname, stag, only_cases)
    done = _check_already_done(
        afs_arm_dir, method=method, effort=effort, bname=bname,
        shard_specs=shard_specs, cases=cases, solver_limit=solver_limit, only_cases=only_cases,
    )
    if done is not None:
        return done

    work = RUNS[bname]
    enable_thinking = effort != "disabled"
    sys_msg = NATIVE_NORAG_SYSTEM

    t0 = time.monotonic()
    gen_records: dict[str, tuple[str | None, dict[str, int], str | None]] = {}

    def gen_one(q: str):
        raw_prompt = read(work / "inputs/prompts_no_rag" / f"{q}.json")
        user_q = clean_user_question(raw_prompt["messages"][1]["content"])
        base_msgs = [{"role": "system", "content": sys_msg}, {"role": "user", "content": user_q}]
        ptoks = ctoks = rtoks = calls = 0
        for n in range(4):
            msgs = [dict(m) for m in base_msgs]
            if not enable_thinking:
                temp, tp, rp = min(0.88, 0.70 + 0.06 * n), 0.80, 1.05
            else:
                temp, tp, rp = min(0.88, 0.60 + 0.06 * n), 0.95, 1.03
            if n >= 1:
                msgs[-1]["content"] += (
                    '\n\nIMPORTANT: Return ONLY valid JSON `{"code": "..."}` '
                    "containing the complete Python 3 script."
                )
            try:
                res = engine.submit(
                    msgs,
                    enable_thinking=enable_thinking,
                    req_kind="code",
                    temperature=temp,
                    top_p=tp,
                    repetition_penalty=rp,
                )
                if not enable_thinking and res.reasoning_tokens > 0:
                    raise RuntimeError("Unexpected reasoning tokens in disabled mode")
                ptoks += res.in_tokens
                ctoks += res.out_tokens
                rtoks += res.reasoning_tokens
                calls += 1
                code = extract_code_from_response(res.raw_content)
                return q, (
                    code,
                    {
                        "llm_calls": calls,
                        "prompt_tokens": ptoks,
                        "completion_tokens": ctoks,
                        "reasoning_tokens": rtoks,
                    },
                    None,
                )
            except Exception as exc:
                if n == 3:
                    return q, (
                        None,
                        {
                            "llm_calls": calls,
                            "prompt_tokens": ptoks,
                            "completion_tokens": ctoks,
                            "reasoning_tokens": rtoks,
                        },
                        str(exc)[:500],
                    )
                WAIT_EVT.wait(0.1)
        return q, (None, {"llm_calls": calls, "prompt_tokens": 0, "completion_tokens": 0, "reasoning_tokens": 0}, "exhausted")

    with ThreadPoolExecutor(max_workers=min(44, max(1, len(cases)))) as pool:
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
    cases_dir = afs_arm_dir / "cases"
    if cases_dir.exists():
        shutil.rmtree(cases_dir, ignore_errors=True)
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

    return _write_standardized_shard_outputs(
        afs_arm_dir=afs_arm_dir,
        method=method,
        effort=effort,
        bname=bname,
        shard_specs=shard_specs,
        stag=stag,
        solver_limit=solver_limit,
        model_name=engine.model_dir.name,
        rows=rows,
        status_counts=status_counts,
        elapsed_s=time.monotonic() - t0,
    )


def run_v42_arm_shard(
    *,
    method: str,
    bname: str,
    effort: str,
    cases: list[str],
    shard_specs: list[str],
    stag: str,
    afs_out_base: Path,
    provider: InProcessQwen3Provider,
    index: Index,
    solver_limit: int,
    only_cases: list[str] | None,
) -> dict:
    assert method in ("v3_rag", "v3_fusion")
    afs_arm_dir = _resolve_arm_dir(afs_out_base, method, effort, bname, stag, only_cases)
    done = _check_already_done(
        afs_arm_dir, method=method, effort=effort, bname=bname,
        shard_specs=shard_specs, cases=cases, solver_limit=solver_limit, only_cases=only_cases,
    )
    if done is not None:
        return done

    work = RUNS[bname]
    with _SHARED_INIT_LOCK:
        ensure_shared_v3_inputs(work)
        ensure_public_inputs(work)

    corpus_sha = _sha(CORPUS)
    cache_ver_key = f"{provider.engine.model_dir.name}_t{LOW_THINK_MAX_TOKENS}_{corpus_sha[:12]}"
    rerank_cache_dir = (afs_out_base / "_rerank_cache" / cache_ver_key / effort / bname).resolve()
    rerank_cache_dir.mkdir(parents=True, exist_ok=True)

    tmp_arm = _TMP_WORK_ROOT / method / effort / bname / f"{method}_{stag}"
    if tmp_arm.exists():
        shutil.rmtree(tmp_arm, ignore_errors=True)

    def make_client(folder: Path):
        if folder.name == "rerank":
            q = folder.parent.name
            cached_rk = rerank_cache_dir / q / "reranked.json"
            dst_rk = folder.parent / "reranked.json"
            with _RERANK_CACHE_LOCK:
                if cached_rk.is_file() and not dst_rk.is_file():
                    try:
                        parsed_rk = read(cached_rk)
                        if isinstance(parsed_rk, dict) and "selected" in parsed_rk:
                            folder.parent.mkdir(parents=True, exist_ok=True)
                            tmp_cp = dst_rk.with_name(f"reranked.json.tmp.{uuid.uuid4().hex}")
                            shutil.copy2(cached_rk, tmp_cp)
                            os.replace(tmp_cp, dst_rk)
                    except Exception:
                        pass
        return QwenRelaxedClient(folder, effort, provider.engine.model_dir.name, api_workers=1, provider=provider)

    def clean_unfrozen(arm_dir: Path) -> None:
        cdir = arm_dir / "cases"
        if not cdir.is_dir():
            return
        for qd in list(cdir.iterdir()):
            if qd.is_dir() and not (qd / "frozen.json").is_file():
                shutil.rmtree(qd, ignore_errors=True)

    worker_cap = min(44, max(1, len(cases)))
    meta_base = dict(
        model=provider.engine.model_dir.name,
        provider=provider.url,
        effort=effort,
        sandbox="relaxed_v3_goal388_rev2",
        low_think_cap=LOW_THINK_MAX_TOKENS,
        corpus_sha256=corpus_sha,
    )

    t0 = time.monotonic()
    try:
        if method == "v3_rag":
            cfg = v3_rag.V3RagSettings(
                solver_limit=solver_limit,
                build_limit=60,
                budget="per_solve",
                anchors="rerank",
                single_pass_only=True,
            )
            for att in range(1, 4):
                clean_unfrozen(tmp_arm)
                rep = v3_rag.run(work, cases, tmp_arm, cfg, index, make_client, workers=worker_cap, metadata=meta_base)
                if rep.get("complete"):
                    break
                log(f"RETRY [{method}/{effort}/{bname}/{stag}] pass={att} errors={rep.get('errors')}")
        else:
            meta_fu = dict(**meta_base, pitfalls_sha256=_sha(CORPUS.with_name("pitfalls_v3.json")))
            cfg = r3_fusion.FusionSettings(
                whole_rag="on",
                planning="anchor_split",
                local_rag="targeted",
                completion="gated",
                rounds=2,
                branch_mode="complementary",
                selection="fusion",
                verify=True,
                solver_limit=solver_limit,
                build_limit=60,
                budget="per_solve",
                local_budget=1800,
                anchors="rerank",
            )
            for att in range(1, 6):
                clean_unfrozen(tmp_arm)
                rep = r3_fusion.run(work, cases, tmp_arm, cfg, index, make_client, workers=worker_cap, metadata=meta_fu)
                if rep.get("complete"):
                    break
                log(f"RETRY [{method}/{effort}/{bname}/{stag}] pass={att} errors={rep.get('errors')}")

        if not rep.get("complete"):
            raise RuntimeError(f"{method} failed on {effort}/{bname}/{stag}: {rep.get('errors')}")

        # Atomically publish validated reranked.json into versioned _rerank_cache (fixes H22)
        for q in cases:
            rk_src = tmp_arm / "cases" / q / "reranked.json"
            rk_dst = rerank_cache_dir / q / "reranked.json"
            if rk_src.is_file() and not rk_dst.is_file():
                with _RERANK_CACHE_LOCK:
                    if not rk_dst.is_file():
                        rk_dst.parent.mkdir(parents=True, exist_ok=True)
                        tmp_rk = rk_dst.with_name(f"reranked.json.tmp.{uuid.uuid4().hex}")
                        shutil.copy2(rk_src, tmp_rk)
                        os.replace(tmp_rk, rk_dst)

        refs = {r["id"]: r for r in read(work / "inputs/test_set.json")}
        rows = []
        status_counts: dict[str, int] = {}
        cases_compact = afs_arm_dir / "cases_compact"
        if cases_compact.exists():
            shutil.rmtree(cases_compact, ignore_errors=True)

        for q in cases:
            qsrc = tmp_arm / "cases" / q
            u = _sum_case_usage(qsrc)
            if method == "v3_rag":
                gen_init = read(qsrc / "generation_result.json")
                sel_res = read(qsrc / "selected/result.json")
                assert not sel_res.get("build_repaired"), f"Unexpected repair in single_pass_only v3_rag for {q}"
                st = str(gen_init.get("status") or "unknown")
                pred_obj = (gen_init.get("solver") or {}).get("objective")
                ok = bool(sel_res.get("correct"))
                elap = float(sel_res.get("solver_spent_seconds") or 0.0)
            else:
                sel_res = read(qsrc / "selected/result.json")
                st = str(sel_res.get("status") or "unknown")
                pred_obj = (sel_res.get("solver") or {}).get("objective")
                ok = bool(sel_res.get("correct"))
                elap = float(sel_res.get("solver_spent_seconds") or (sel_res.get("solver") or {}).get("wall_time") or 0.0)

            status_counts[st] = status_counts.get(st, 0) + 1
            rows.append({
                "case_id": q,
                "method": method,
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

            qdst = cases_compact / q
            qdst.mkdir(parents=True, exist_ok=True)
            dump(qdst / "usage_summary.json", u)
            for rel_keep in (
                "frozen.json",
                "reranked.json",
                "steps.json",
                "plan.json",
                "generation.py",
                "generation_result.json",
                "pair/decision.json",
                "selected/public.json",
                "selected/result.json",
                "selected/generation.py",
            ):
                fp = qsrc / rel_keep
                if fp.is_file():
                    (qdst / rel_keep).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(fp, qdst / rel_keep)

        extra_meta = {}
        if method == "v3_fusion":
            extra_meta = {
                "ns_init_correct": rep.get("ns_init_correct"),
                "ns_correct": rep.get("ns_correct"),
                "r2_correct": rep.get("r2_correct"),
            }
        return _write_standardized_shard_outputs(
            afs_arm_dir=afs_arm_dir,
            method=method,
            effort=effort,
            bname=bname,
            shard_specs=shard_specs,
            stag=stag,
            solver_limit=solver_limit,
            model_name=provider.engine.model_dir.name,
            rows=rows,
            status_counts=status_counts,
            elapsed_s=time.monotonic() - t0,
            extra_meta=extra_meta,
        )
    finally:
        shutil.rmtree(tmp_arm, ignore_errors=True)


def run_ccfa_arm_shard(
    *,
    method: str,
    bname: str,
    effort: str,
    cases: list[str],
    shard_specs: list[str],
    stag: str,
    afs_out_base: Path,
    engine: UnifiedQwen3VllmEngine,
    solver_limit: int,
    only_cases: list[str] | None,
) -> dict:
    afs_arm_dir = _resolve_arm_dir(afs_out_base, method, effort, bname, stag, only_cases)
    done = _check_already_done(
        afs_arm_dir, method=method, effort=effort, bname=bname,
        shard_specs=shard_specs, cases=cases, solver_limit=solver_limit, only_cases=only_cases,
    )
    if done is not None:
        return done

    work = RUNS[bname]
    tmp_arm_dir = _TMP_WORK_ROOT / method / effort / bname / f"{method}_{stag}"
    if tmp_arm_dir.exists():
        shutil.rmtree(tmp_arm_dir, ignore_errors=True)
    (tmp_arm_dir / "cases").mkdir(parents=True, exist_ok=True)

    runner_fn = CCFA_RUNNERS[method]
    t0 = time.monotonic()
    try:
        def process_one(q: str) -> tuple[str, dict]:
            cdir = tmp_arm_dir / "cases" / q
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
            return q, rec

        # Bound outer workers to 14 for AutoFormulator (since each node samples 8 candidates in parallel = 112 in-flight)
        outer_cap = 14 if method == "autoformulator" else 44
        max_pool = min(outer_cap, max(1, len(cases)))
        with ThreadPoolExecutor(max_workers=max_pool) as pool:
            for _ in pool.map(process_one, cases):
                pass

        refs = {r["id"]: r for r in read(work / "inputs/test_set.json")}
        rows = []
        status_counts: dict[str, int] = {}
        for q in cases:
            pub = read(tmp_arm_dir / "cases" / q / "public_result.json")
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

        afs_cases = afs_arm_dir / "cases"
        if afs_cases.exists():
            shutil.rmtree(afs_cases, ignore_errors=True)
        afs_arm_dir.mkdir(parents=True, exist_ok=True)
        shutil.copytree(tmp_arm_dir / "cases", afs_cases)

        return _write_standardized_shard_outputs(
            afs_arm_dir=afs_arm_dir,
            method=method,
            effort=effort,
            bname=bname,
            shard_specs=shard_specs,
            stag=stag,
            solver_limit=solver_limit,
            model_name=engine.model_dir.name,
            rows=rows,
            status_counts=status_counts,
            elapsed_s=time.monotonic() - t0,
        )
    finally:
        shutil.rmtree(tmp_arm_dir, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--plan",
        choices=("custom", "goal388", "optmath194", "goal582", "lithard100"),
        default="goal582",
        help=(
            "goal582 runs the complete remaining cells of the 6-method × 6-benchmark (582-problem) matrix "
            "including optmath (194); lithard100 runs requested methods on lit_hard_100 across disabled & low."
        ),
    )
    ap.add_argument("--methods", nargs="+", choices=ALL_METHODS, default=[
        "native_no_rag", "v3_fusion", "optitree", "reloop", "sacopt", "autoformulator"
    ])
    ap.add_argument("--shards", nargs="+", default=["0/4", "1/4"])
    ap.add_argument("--shard-tag", default="s1")
    ap.add_argument("--efforts", nargs="+", choices=("disabled", "low"), default=["disabled", "low"])
    ap.add_argument("--benchmarks", nargs="+", choices=ALL_5_BENCHMARKS, default=list(FAIR_BENCHMARKS))
    ap.add_argument("--cases", nargs="+", default=None)
    ap.add_argument("--solver-limit", type=int, default=120)
    ap.add_argument("--out-root", type=Path, default=Path("outputs_qwen3_8b_goal388"))
    ap.add_argument("--model-dir", type=Path, default=MODEL_DIR)
    args = ap.parse_args()

    if args.plan == "goal388":
        schedule_phases = [
            (
                ("logior", "orbench"),
                ("native_no_rag", "v3_fusion", "optitree", "reloop", "sacopt", "autoformulator"),
            ),
            (
                ("optibench_sep", "industryor_pure_81", "mamo_complexlp_pure_113"),
                ("autoformulator",),
            ),
        ]
    elif args.plan == "optmath194":
        schedule_phases = [
            (
                ("optmath",),
                ("native_no_rag", "v3_fusion", "optitree", "reloop", "sacopt", "autoformulator"),
            ),
        ]
    elif args.plan == "goal582":
        schedule_phases = [
            (
                ("logior", "orbench", "optmath"),
                ("native_no_rag", "v3_fusion", "optitree", "reloop", "sacopt", "autoformulator"),
            ),
            (
                ("optibench_sep", "industryor_pure_81", "mamo_complexlp_pure_113"),
                ("autoformulator",),
            ),
        ]
    elif args.plan == "lithard100":
        schedule_phases = [
            (
                ("lit_hard_100",),
                tuple(args.methods),
            ),
        ]
    else:
        schedule_phases = [(tuple(args.benchmarks), tuple(args.methods))]

    needs_index = any(m in ("v3_rag", "v3_fusion") for _, p_methods in schedule_phases for m in p_methods)
    index: Index | None = None
    if needs_index:
        index = Index(fields=SEARCH_FIELDS)
        _ = index.tokenizer

    engine = UnifiedQwen3VllmEngine(args.model_dir)
    provider = InProcessQwen3Provider(engine)

    afs_out = args.out_root.resolve()
    afs_out.mkdir(parents=True, exist_ok=True)
    stag = args.shard_tag

    t0 = time.monotonic()
    progress: dict[str, dict] = {}
    executed_cells = 0

    try:
        for phase_benches, phase_methods in schedule_phases:
            for eff in args.efforts:
                for bname in phase_benches:
                    work = RUNS[bname]
                    all_ids = sorted(p.stem for p in (work / "inputs/prompts_no_rag").glob("*.json"))
                    if args.cases is not None:
                        only_set = set(args.cases)
                        cases = [q for q in all_ids if q in only_set]
                    else:
                        cases = shard_cases_multi(all_ids, list(args.shards))
                    if not cases:
                        continue

                    for method in phase_methods:
                        executed_cells += 1
                        log(f"SHARD_START [{method}/{eff}/{bname}/{stag}] cases={len(cases)}/{len(all_ids)}")
                        if method == "native_no_rag":
                            rep = run_native_norag_shard(
                                bname=bname,
                                effort=eff,
                                cases=cases,
                                shard_specs=list(args.shards),
                                stag=stag,
                                afs_out_base=afs_out,
                                engine=engine,
                                solver_limit=args.solver_limit,
                                only_cases=args.cases,
                            )
                        elif method in ("v3_rag", "v3_fusion"):
                            assert index is not None
                            rep = run_v42_arm_shard(
                                method=method,
                                bname=bname,
                                effort=eff,
                                cases=cases,
                                shard_specs=list(args.shards),
                                stag=stag,
                                afs_out_base=afs_out,
                                provider=provider,
                                index=index,
                                solver_limit=args.solver_limit,
                                only_cases=args.cases,
                            )
                        else:
                            rep = run_ccfa_arm_shard(
                                method=method,
                                bname=bname,
                                effort=eff,
                                cases=cases,
                                shard_specs=list(args.shards),
                                stag=stag,
                                afs_out_base=afs_out,
                                engine=engine,
                                solver_limit=args.solver_limit,
                                only_cases=args.cases,
                            )
                        progress.setdefault(method, {}).setdefault(eff, {})[bname] = {
                            "n": rep["n"],
                            "correct": rep["correct"],
                            "status_counts": rep["status_counts"],
                            "total_llm_calls": rep.get("total_llm_calls", 0),
                            "elapsed_seconds": rep.get("elapsed_seconds", 0.0),
                        }
                        dump(
                            afs_out / f"status_{stag}.json",
                            {
                                "runner_revision": RUNNER_REVISION,
                                "stag": stag,
                                "plan": args.plan,
                                "shards": list(args.shards),
                                "elapsed_minutes": round((time.monotonic() - t0) / 60.0, 2),
                                "updated_utc": time.strftime("%FT%TZ", time.gmtime()),
                                "progress": progress,
                            },
                        )

        if executed_cells == 0:
            raise ValueError("No benchmark cells matched requested shards / cases")

        done_suffix = f"{args.plan}_{stag}" if args.plan != "goal388" else stag
        if args.cases is None:
            dump(
                afs_out / f"done_{done_suffix}.json",
                {
                    "runner_revision": RUNNER_REVISION,
                    "stag": stag,
                    "plan": args.plan,
                    "shards": list(args.shards),
                    "complete": True,
                    "executed_cells": executed_cells,
                    "elapsed_minutes": round((time.monotonic() - t0) / 60.0, 2),
                    "progress": progress,
                },
            )
        log(f"ALL_SHARDS_DONE [{done_suffix}] cells={executed_cells} elapsed_minutes={(time.monotonic() - t0) / 60.0:.2f}")
        return 0
    finally:
        shutil.rmtree(_TMP_WORK_ROOT, ignore_errors=True)
        shutil.rmtree(_TMP_JOBS_V42, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
