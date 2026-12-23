from __future__ import annotations

import ast
from dataclasses import dataclass, field
from hashlib import sha256
import json
import math
import os
from pathlib import Path, PurePosixPath
import queue
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import uuid

from v4_2.data import read

LOW_THINK_MAX_TOKENS = 2560
DEFAULT_ANS_MAX_TOKENS = 4096

CONTAINER_CORES = max(4, int(os.environ.get("SENSECORE_CPU_CORES", "22")))
SOLVER_CONCURRENCY = max(4, min(18, CONTAINER_CORES - 2))
SOLVER_SLOTS = threading.BoundedSemaphore(SOLVER_CONCURRENCY)
TMP_JOBS_ROOT = Path("/tmp/ccfa_exec_jobs")
WAIT_EVT = threading.Event()

_PREVIEW_RE = re.compile(
    r"(?m)^Exact CSV headers and up to three input rows \(examples only; code must read ALL rows\):\s*"
)
_PY_FENCE_LANG_RE = re.compile(r"```([A-Za-z0-9_+-]*)[ \t]*\r?\n(.*?)```", re.DOTALL)
_PY_FENCE_ANY_RE = re.compile(r"```(?:python)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)

HELPER_LAUNCHER = '''import ast as _ast, builtins as _bi, csv as _csv, json as _json, runpy as _runpy

def _read_csv_rows(_p):
    with open(_p, "r", encoding="utf-8-sig", newline="") as _f:
        return list(_csv.reader(_f))

def _read_csv(_p):
    _rows = _read_csv_rows(_p)
    if not _rows:
        return []
    _hdr = _rows[0]
    _out = []
    for _idx, _r in enumerate(_rows[1:], start=1):
        if not _r and len(_hdr) > 0:
            continue
        if len(_r) != len(_hdr):
            raise ValueError(f"{_p}: row {_idx} has {len(_r)} columns, expected {len(_hdr)}")
        _out.append(dict(zip(_hdr, _r)))
    return _out

def _read_json(_p):
    with open(_p, "r", encoding="utf-8-sig") as _f:
        return _json.load(_f)

def _parse_literal(_s):
    return _ast.literal_eval(str(_s).strip())

_bi.read_csv_rows = _read_csv_rows
_bi.read_csv = _read_csv
_bi.read_json = _read_json
_bi.parse_literal = _parse_literal

_runpy.run_path("__solve_case__.py", run_name="__main__")
'''


def log(*args) -> None:
    print(time.strftime("%FT%TZ", time.gmtime()), *args, flush=True)


def _sha_file(p: Path) -> str:
    return sha256(p.read_bytes()).hexdigest()


def compact_wide_csv_preview(text: str) -> str:
    if len(text) <= 60_000:
        return text
    marker = _PREVIEW_RE.search(text)
    if not marker:
        return text
    try:
        previews, end_idx = json.JSONDecoder().raw_decode(text[marker.end():])
    except ValueError:
        return text
    if not isinstance(previews, dict) or not previews:
        return text
    cols = {}
    for name, data in previews.items():
        if not isinstance(data, dict):
            return text
        header = data.get("header")
        if not isinstance(header, list):
            return text
        cols[name] = header if len(header) <= 20 else {
            "column_count": len(header),
            "first_columns": header[:8],
            "last_columns": header[-3:],
        }
    replacement = "CSV schema overview (examples omitted, use all rows):\n" + json.dumps(
        cols, ensure_ascii=False, separators=(",", ":")
    )
    return text[:marker.start()] + replacement + text[marker.end() + end_idx:]


def clean_user_question(text: str) -> str:
    cleaned = text.replace(
        "code MUST read full files via the specified loader",
        "code MUST read full files from disk",
    )
    return compact_wide_csv_preview(cleaned)


def has_public_inputs(work: Path, qid: str) -> bool:
    mf_path = work / "inputs/public_input_manifests" / f"{qid}.json"
    if not mf_path.is_file():
        return False
    manifest = read(mf_path)
    return bool(manifest.get("input_files"))


def resolve_public_root(work: Path, qid: str, manifest: dict) -> Path:
    raw_root = str(manifest["public_root"])
    parts = PurePosixPath(raw_root.replace("\\", "/")).parts
    candidates = [
        work / "public" / qid,
        work / "benchmark/public" / qid,
    ]
    for k in (2, 3):
        if len(parts) >= k:
            candidates.append(work / Path(*parts[-k:]))
    candidates.append(Path(raw_root))
    for cand in candidates:
        if cand.is_dir():
            return cand.resolve()
    raise FileNotFoundError(f"Cannot resolve public_root for {qid}: {raw_root}")


def stage_public_inputs(work: Path, qid: str, job_dir: Path) -> list[str]:
    mf_path = work / "inputs/public_input_manifests" / f"{qid}.json"
    if not mf_path.is_file():
        return []
    manifest = read(mf_path)
    if not manifest.get("input_files"):
        return []
    pub_root = resolve_public_root(work, qid, manifest)
    staged: list[str] = []
    for rel_str, expected_sha in manifest["input_files"].items():
        rel = PurePosixPath(rel_str)
        if rel.is_absolute() or ".." in rel.parts:
            raise ValueError(f"Invalid manifest path: {rel_str}")
        src = (pub_root / Path(*rel.parts)).resolve()
        try:
            src.relative_to(pub_root)
        except ValueError as exc:
            raise ValueError(f"Escaped public_root for {qid}:{rel_str}") from exc
        if not src.is_file() or _sha_file(src) != expected_sha:
            raise ValueError(f"Public input hash mismatch for {qid}:{rel_str}")
        dst = (job_dir / Path(*rel.parts)).resolve()
        try:
            dst.relative_to(job_dir.resolve())
        except ValueError as exc:
            raise ValueError(f"Invalid job destination path: {rel_str}") from exc
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        staged.append(str(rel))
    return staged


def extract_python_code_fence(text: str) -> str:
    if not text:
        return ""
    py_blocks: list[str] = []
    unlabeled_blocks: list[str] = []
    for m in _PY_FENCE_LANG_RE.finditer(text):
        lang = (m.group(1) or "").strip().lower()
        body = (m.group(2) or "").strip()
        if not body:
            continue
        if lang in ("python", "py", "python3"):
            py_blocks.append(body)
        elif lang == "" and not body.lstrip().startswith("{"):
            unlabeled_blocks.append(body)
    if py_blocks:
        return py_blocks[-1]
    if unlabeled_blocks:
        return unlabeled_blocks[-1]
    fallback = [m.group(1).strip() for m in _PY_FENCE_ANY_RE.finditer(text) if m.group(1).strip()]
    for b in reversed(fallback):
        if not b.lstrip().startswith("{"):
            return b
    return text.strip()


_NUM_PAT = r"([-+]?(?:\d+(?:,\d{3})*(?:\.\d+)?|\.\d+)(?:[eE][-+]?\d+)?)"
_FINAL_OBJ_LINE_RE = re.compile(rf"(?im)^\s*FINAL_OBJECTIVE\s*[:=]\s*\$?\s*{_NUM_PAT}\s*$")
_FINAL_OBJ_INLINE_RE = re.compile(rf"(?i)\bFINAL_OBJECTIVE\s*[:=]\s*\$?\s*{_NUM_PAT}(?!\s*[/0-9A-Za-z_])")
_FINAL_INF_RE = re.compile(r"(?im)^\s*FINAL_STATUS\s*[:=]\s*INFEASIBLE\s*$")
_FINAL_STATUS_CODE_RE = re.compile(r"(?im)^\s*FINAL_STATUS_CODE\s*[:=]\s*(\d+)\s*$")
_RELOOP_STATUS_RE = re.compile(r"(?im)^\s*status\s*[:=]\s*(\d+)\s*$")
_RELOOP_OBJ_RE = re.compile(rf"(?im)^\s*objective\s*[:=]\s*\$?\s*{_NUM_PAT}\s*$")
_GRB_OPT_OBJ_RE = re.compile(rf"Optimal objective\s+{_NUM_PAT}")
_GRB_BEST_OBJ_RE = re.compile(rf"Best objective\s+{_NUM_PAT}\s*,")
_GRB_INF_BANNER_RE = re.compile(r"(?im)^(?:Model is infeasible|Infeasible model)\s*$")
# Separate Model status numeric code `3` from Objective Value text so `3.0` / `3.75` / `3,000` is NEVER matched as infeasible (fixes C03)
_MODEL_STATUS_INF_RE = re.compile(r"(?im)^\s*Model\s+status\s*[:=]\s*(?:3|infeasible)\s*$")
_OPTVAL_INF_RE = re.compile(
    r"(?im)^\s*(?:Optimal\s+)?Objective\s+Value\s*[:=]\s*(?:infeasible|No\s+Best\s+Solution)\s*$"
)
_OPTVAL_NUM_RE = re.compile(
    rf"(?im)^\s*(?:Optimal\s+Objective\s+Value|Objective\s+Value|Total\s+(?:cost|profit|distance|revenue|value|time)|Optimal\s+(?:value|cost|profit|revenue|solution))\s*[:=]\s*\$?\s*{_NUM_PAT}(?!\s*[/])\s*$"
)
_OPTVAL_NUM_INLINE_RE = re.compile(
    rf"(?i)\b(?:Optimal\s+Objective\s+Value|Objective\s+Value)\s*[:=]\s*\$?\s*{_NUM_PAT}(?!\s*[/0-9A-Za-z_])"
)
_LABELED_OBJ_RE = re.compile(
    rf"(?i)(?:optimal|minimum|maximum|min|max|final|best)\s+"
    rf"(?:objective(?:\s+value)?|value|cost|profit|revenue|earnings|result|total|solution(?:\s+value)?)"
    rf"[^0-9\n+-]{{0,25}}\$?\s*{_NUM_PAT}(?!\s*[/0-9A-Za-z_])"
)
_LABELED_INF_RE = re.compile(
    r"(?i)\b(?:status\s*[:=]\s*infeasible|problem\s+is\s+infeasible|model\s+is\s+infeasible|no\s+feasible\s+solution|infeasible\s+problem)\b"
)
_BARE_NUM_RE = re.compile(rf"^\s*\$?\s*{_NUM_PAT}\s*$")

_SOLVER_BANNER_PREFIXES = (
    "restricted license",
    "academic license",
    "set parameter",
    "gurobi optimizer",
    "cpu model:",
    "thread count:",
    "optimize a model",
    "model fingerprint:",
    "variable types:",
    "coefficient statistics:",
    "matrix range",
    "objective range",
    "bounds range",
    "rhs range",
    "found heuristic",
    "presolve ",
    "presolved:",
    "root relaxation:",
    "nodes    |",
    "expl unexpl",
    "cutting planes:",
    "gomory:",
    "mircut:",
    "flowcover:",
    "zero-half:",
    "rlt:",
    "relax-and-lift:",
    "explored ",
    "thread count ",
    "best objective ",
    "optimal solution found",
    "solution count ",
    "timecost",
    "welcome to the cbc",
    "version:",
    "build date:",
    "command line -",
    "at line ",
    "continuous objective value",
    "optimal objective ",
    "result - ",
    "total time (cpu seconds):",
    "cbc0",
    "clp0",
    "coin0",
    "running highs",
    "copyright (c)",
    "presolving model",
)


def _strip_solver_banner_lines(stdout: str) -> str:
    kept = []
    for ln in stdout.splitlines():
        low = ln.strip().lower()
        if not low:
            continue
        if any(low.startswith(pref) for pref in _SOLVER_BANNER_PREFIXES):
            continue
        if re.match(r"^[H*\s]*\d+\s+\d+\s+", ln):
            continue
        kept.append(ln)
    return "\n".join(kept)


def parse_any_solver_stdout(stdout: str) -> tuple[str, float | None]:
    """Unified objective/infeasibility parser across Gurobi, AutoFormulator, ReLoop, OptiTree, SAC-Opt, PuLP, SciPy."""
    if not stdout or not stdout.strip():
        return "no_output", None

    # 1. Explicit protocol tags (Native / AutoFormulator / SAC-Opt)
    if _FINAL_INF_RE.search(stdout):
        return "infeasible", None
    sc_matches = list(_FINAL_STATUS_CODE_RE.finditer(stdout))
    obj_matches = list(_FINAL_OBJ_LINE_RE.finditer(stdout)) or list(_FINAL_OBJ_INLINE_RE.finditer(stdout))
    if obj_matches:
        val = float(obj_matches[-1].group(1).replace(",", ""))
        if math.isfinite(val):
            return "optimal", val
    if sc_matches:
        code_num = int(sc_matches[-1].group(1))
        if code_num == 3:
            return "infeasible", None
        return f"gurobi_status_{code_num}", None

    if _OPTVAL_INF_RE.search(stdout) or _MODEL_STATUS_INF_RE.search(stdout):
        return "infeasible", None

    rl_st = list(_RELOOP_STATUS_RE.finditer(stdout))
    rl_ob = list(_RELOOP_OBJ_RE.finditer(stdout))
    if rl_st:
        code_num = int(rl_st[-1].group(1))
        if code_num == 3:
            return "infeasible", None
        if code_num == 2 and rl_ob:
            val = float(rl_ob[-1].group(1).replace(",", ""))
            if math.isfinite(val):
                return "optimal", val
        if code_num not in (2, 3):
            return f"gurobi_status_{code_num}", None
    elif rl_ob:
        val = float(rl_ob[-1].group(1).replace(",", ""))
        if math.isfinite(val):
            return "optimal", val

    optval_matches = list(_OPTVAL_NUM_RE.finditer(stdout)) or list(_OPTVAL_NUM_INLINE_RE.finditer(stdout))
    if optval_matches:
        val = float(optval_matches[-1].group(1).replace(",", ""))
        if math.isfinite(val):
            return "optimal", val

    # 2. Gurobi native stdout banner (when OutputFlag=1, e.g. OptiTree)
    grb_opt = list(_GRB_OPT_OBJ_RE.finditer(stdout))
    if grb_opt:
        val = float(grb_opt[-1].group(1).replace(",", ""))
        if math.isfinite(val):
            return "optimal", val
    if _GRB_INF_BANNER_RE.search(stdout):
        return "infeasible", None
    grb_best = list(_GRB_BEST_OBJ_RE.finditer(stdout))
    if grb_best and "Optimal solution found" in stdout:
        val = float(grb_best[-1].group(1).replace(",", ""))
        if math.isfinite(val):
            return "optimal", val

    # 3. Cleaned script user stdout (with Gurobi/CBC/HiGHS banners stripped)
    cleaned = _strip_solver_banner_lines(stdout)
    if not cleaned:
        return "unparsed_output", None

    if _LABELED_INF_RE.search(cleaned):
        return "infeasible", None
    lab_matches = list(_LABELED_OBJ_RE.finditer(cleaned))
    if lab_matches:
        val = float(lab_matches[-1].group(1).replace(",", ""))
        if math.isfinite(val):
            return "optimal", val

    non_empty = [ln.strip() for ln in cleaned.splitlines() if ln.strip()]
    for ln in reversed(non_empty[-3:]):
        if ln.lower() == "infeasible":
            return "infeasible", None
        m = _BARE_NUM_RE.match(ln)
        if m:
            val = float(m.group(1).replace(",", ""))
            if math.isfinite(val):
                return "optimal", val

    return "unparsed_output", None


def clean_solver_env(job_dir: Path) -> dict[str, str]:
    solver_py = os.environ.get("NATIVE_SOLVER_PYTHON") or sys.executable
    solver_bin = str(Path(solver_py).parent)
    env = {
        "PATH": solver_bin + os.pathsep + os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
        "HOME": str(job_dir),
        "TMPDIR": str(job_dir),
        "TEMP": str(job_dir),
        "TMP": str(job_dir),
        "PYTHONUNBUFFERED": "1",
        "OMP_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "NUMEXPR_NUM_THREADS": "1",
    }
    if os.name == "nt":
        for k in ("SYSTEMROOT", "WINDIR", "COMSPEC"):
            if os.environ.get(k):
                env[k] = os.environ[k]
    return env


def run_isolated_python_subprocess(
    job_dir: Path,
    script_entry: str,
    *,
    timeout: int,
    extra_env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run Python in a dedicated process group so timeouts terminate all solver descendants cleanly (fixes H24)."""
    solver_py = os.environ.get("NATIVE_SOLVER_PYTHON") or sys.executable
    env = clean_solver_env(job_dir)
    if extra_env:
        env.update(extra_env)
    argv = [solver_py, "-I", "-B", "-X", "utf8", script_entry]
    popen_kw: dict = dict(
        cwd=str(job_dir),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if os.name != "nt":
        popen_kw["start_new_session"] = True
    with SOLVER_SLOTS:
        proc = subprocess.Popen(argv, **popen_kw)
        try:
            out_s, err_s = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            if os.name != "nt":
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            else:
                proc.kill()
            try:
                proc.communicate(timeout=5)
            except Exception:
                pass
            raise
    return subprocess.CompletedProcess(argv, proc.returncode, out_s or "", err_s or "")


_RESERVED_JOB_FILES = {"__solve_case__.py", "__launcher__.py"}


def execute_script_isolated(
    work: Path,
    qid: str,
    code: str,
    *,
    timeout: int = 120,
    extra_files: dict[str, str] | None = None,
) -> dict:
    """Execute Python solver code inside an isolated ephemeral directory with staged public inputs."""
    job_dir = (TMP_JOBS_ROOT / f"{os.getpid()}_{uuid.uuid4().hex}").resolve()
    job_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()
    try:
        staged_rels = set(stage_public_inputs(work, qid, job_dir))
        if extra_files:
            for rel_name, content in extra_files.items():
                rel = PurePosixPath(rel_name)
                if rel.is_absolute() or ".." in rel.parts or rel.name in _RESERVED_JOB_FILES or str(rel) in staged_rels:
                    raise ValueError(f"Illegal or colliding extra_file path: {rel_name}")
                fp = (job_dir / Path(*rel.parts)).resolve()
                fp.relative_to(job_dir)
                fp.parent.mkdir(parents=True, exist_ok=True)
                fp.write_text(content, encoding="utf-8")
        (job_dir / "__solve_case__.py").write_text(code + "\n", encoding="utf-8")
        launcher_fp = job_dir / "__launcher__.py"
        launcher_fp.write_text(HELPER_LAUNCHER, encoding="utf-8")

        proc = run_isolated_python_subprocess(job_dir, launcher_fp.name, timeout=timeout)
        elapsed = round(time.monotonic() - t0, 4)
        stdout_full = proc.stdout or ""
        stderr_full = proc.stderr or ""

        typed_sol: dict | None = None
        if (job_dir / "output_solution.json").is_file():
            try:
                cand = json.loads((job_dir / "output_solution.json").read_text(encoding="utf-8"))
                if isinstance(cand, dict):
                    typed_sol = cand
            except Exception:
                typed_sol = None

        if proc.returncode != 0:
            return {
                "status": "runtime_error",
                "returncode": proc.returncode,
                "objective": None,
                "elapsed_seconds": elapsed,
                "stdout": stdout_full[-4000:],
                "stderr": stderr_full[-2500:],
            }

        # Prefer typed output_solution.json when present (eliminates C04 numeric status-code ambiguity)
        if typed_sol is not None and isinstance(typed_sol.get("status"), str):
            ts = typed_sol["status"].strip().lower()
            if ts == "optimal" and typed_sol.get("objective") is not None:
                v = float(typed_sol["objective"])
                if math.isfinite(v):
                    return {
                        "status": "optimal",
                        "returncode": 0,
                        "objective": v,
                        "elapsed_seconds": elapsed,
                        "stdout": stdout_full[-4000:],
                        "stderr": stderr_full[-2000:],
                    }
            elif ts == "infeasible":
                return {
                    "status": "infeasible",
                    "returncode": 0,
                    "objective": None,
                    "elapsed_seconds": elapsed,
                    "stdout": stdout_full[-4000:],
                    "stderr": stderr_full[-2000:],
                }
            else:
                return {
                    "status": ts or "unresolved",
                    "returncode": 0,
                    "objective": None,
                    "elapsed_seconds": elapsed,
                    "stdout": stdout_full[-4000:],
                    "stderr": stderr_full[-2000:],
                }

        pred_kind, pred_obj = parse_any_solver_stdout(stdout_full)
        return {
            "status": pred_kind,
            "returncode": 0,
            "objective": pred_obj,
            "elapsed_seconds": elapsed,
            "stdout": stdout_full[-4000:],
            "stderr": stderr_full[-2000:],
        }
    except subprocess.TimeoutExpired:
        return {
            "status": "solver_timeout",
            "returncode": -1,
            "objective": None,
            "elapsed_seconds": round(time.monotonic() - t0, 4),
            "stdout": "",
            "stderr": f"Timed out after {timeout}s",
        }
    except Exception as exc:
        return {
            "status": "runner_error",
            "returncode": -2,
            "objective": None,
            "elapsed_seconds": round(time.monotonic() - t0, 4),
            "stdout": "",
            "stderr": f"{type(exc).__name__}: {exc}",
        }
    finally:
        shutil.rmtree(job_dir, ignore_errors=True)


def grade_result(exec_res: dict, ref_item: dict) -> bool:
    kind = ref_item.get("reference_kind") or "finite_objective"
    if kind not in ("finite_objective", "infeasible"):
        raise ValueError(f"Unsupported reference_kind: {kind}")
    if kind == "infeasible":
        return exec_res.get("status") == "infeasible"
    if exec_res.get("status") != "optimal" or exec_res.get("objective") is None:
        return False
    raw_pred = exec_res["objective"]
    raw_gold = ref_item.get("gold")
    if isinstance(raw_pred, bool) or isinstance(raw_gold, bool) or raw_gold is None:
        return False
    pred = float(raw_pred)
    gold = float(raw_gold)
    if not math.isfinite(gold):
        raise ValueError(f"Non-finite gold objective in reference: {raw_gold}")
    return math.isfinite(pred) and abs(pred - gold) <= max(0.01, 1e-6 * abs(gold))


@dataclass
class _InferReq:
    chat_text: str
    enable_thinking: bool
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


class VllmFreeformQwen3Engine:
    """High-throughput continuous-batching vLLM engine for Qwen3-8B enforcing strict Disabled
    (0 thinking tokens) and Low (<= 2560 thinking tokens + <= max_ans_tokens answer tokens) parity.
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
        is_mig = mem_mib < 50000
        gpu_util = 0.88 if is_mig else 0.90
        self.max_seqs = 32 if is_mig else 64
        t0 = time.monotonic()
        log(
            f"Loading {model_dir} via vLLM (mem_mib={mem_mib}, mig={is_mig}, "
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

        log(f"vLLM Qwen3-8B ready in {time.monotonic() - t0:.1f}s")

        self._q: queue.Queue[_InferReq] = queue.Queue()
        self._stop = False
        self._worker = threading.Thread(target=self._loop, daemon=True)
        self._worker.start()

    def _bound_prompt(self, text: str, reserve_new_tokens: int) -> str:
        max_in = max(4096, self.MAX_MODEL_LEN - reserve_new_tokens - 128)
        ids = self.tokenizer.encode(text, add_special_tokens=False)
        if len(ids) <= max_in:
            return text
        # Preserve head (system message + framing) and tail (target question + generation prefix)
        head_keep = min(2048, max_in // 4)
        tail_keep = max_in - head_keep
        kept_ids = ids[:head_keep] + ids[-tail_keep:]
        return self.tokenizer.decode(kept_ids, skip_special_tokens=False)

    def submit(
        self,
        messages: list[dict],
        *,
        enable_thinking: bool,
        max_ans_tokens: int = DEFAULT_ANS_MAX_TOKENS,
        temperature: float | None = None,
        top_p: float | None = None,
        repetition_penalty: float | None = None,
    ) -> _InferReq:
        if not enable_thinking:
            temp = 0.70 if temperature is None else float(temperature)
            tp = 0.80 if top_p is None else float(top_p)
            rp = 1.05 if repetition_penalty is None else float(repetition_penalty)
            reserve = max_ans_tokens
        else:
            temp = 0.60 if temperature is None else float(temperature)
            tp = 0.95 if top_p is None else float(top_p)
            rp = 1.03 if repetition_penalty is None else float(repetition_penalty)
            reserve = LOW_THINK_MAX_TOKENS + max_ans_tokens

        txt = self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True, enable_thinking=enable_thinking
        )
        req = _InferReq(
            chat_text=self._bound_prompt(txt, reserve),
            enable_thinking=enable_thinking,
            max_ans_tokens=max_ans_tokens,
            temperature=temp,
            top_p=tp,
            repetition_penalty=rp,
        )
        self._q.put(req)
        if not req.evt.wait(timeout=900):
            raise TimeoutError("vLLM inference request timed out after 900s")
        if req.err is not None:
            raise req.err
        return req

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

    def _process_group(self, batch: list[_InferReq]) -> None:
        SP = self.SamplingParams
        dis_idxs = [i for i, r in enumerate(batch) if not r.enable_thinking]
        low_idxs = [i for i, r in enumerate(batch) if r.enable_thinking]

        if dis_idxs:
            d_prompts = [batch[i].chat_text for i in dis_idxs]
            d_sps = []
            for i in dis_idxs:
                r = batch[i]
                kw: dict = {}
                if self.forbid_think_ids:
                    kw["bad_words_token_ids"] = self.forbid_think_ids
                try:
                    d_sps.append(
                        SP(
                            temperature=float(r.temperature),
                            top_p=float(r.top_p),
                            top_k=20,
                            repetition_penalty=float(r.repetition_penalty),
                            max_tokens=r.max_ans_tokens,
                            stop_token_ids=self.eos_list,
                            **kw,
                        )
                    )
                except TypeError:
                    d_sps.append(
                        SP(
                            temperature=float(r.temperature),
                            top_p=float(r.top_p),
                            top_k=20,
                            repetition_penalty=float(r.repetition_penalty),
                            max_tokens=r.max_ans_tokens,
                            stop_token_ids=self.eos_list,
                        )
                    )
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
                chat_open = "" if req.chat_text.rstrip().endswith("<think>") else "<think>\n"
                prefix = self._bound_prompt(
                    req.chat_text + chat_open + think_clean + "\n</think>\n\n",
                    req.max_ans_tokens,
                )
                a_prompts.append(prefix)
                kw: dict = {}
                if self.forbid_think_ids:
                    kw["bad_words_token_ids"] = self.forbid_think_ids
                try:
                    a_sps.append(
                        SP(
                            temperature=float(req.temperature),
                            top_p=float(req.top_p),
                            top_k=20,
                            repetition_penalty=float(req.repetition_penalty),
                            max_tokens=req.max_ans_tokens,
                            stop_token_ids=self.eos_list,
                            **kw,
                        )
                    )
                except TypeError:
                    a_sps.append(
                        SP(
                            temperature=float(req.temperature),
                            top_p=float(req.top_p),
                            top_k=20,
                            repetition_penalty=float(req.repetition_penalty),
                            max_tokens=req.max_ans_tokens,
                            stop_token_ids=self.eos_list,
                        )
                    )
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
        pending: list[_InferReq] = []
        while not self._stop:
            if not pending:
                try:
                    pending.append(self._q.get(timeout=0.5))
                except queue.Empty:
                    continue
                deadline = time.monotonic() + 0.050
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
            chosen = pending[:self.max_seqs]
            pending = pending[self.max_seqs:]
            try:
                self._process_group(chosen)
            except Exception as exc:
                for r in chosen:
                    if not r.evt.is_set():
                        r.err = exc
                        r.evt.set()


class BaselineLLMClient:
    """Per-case usage-tracking LLM client bridging CCF-A baseline pipelines to Qwen3 vLLM engine."""

    def __init__(self, engine, effort: str):
        self.engine = engine
        self.effort = effort
        self.enable_thinking = effort != "disabled"
        self.prompt_tokens = 0
        self.completion_tokens = 0
        self.reasoning_tokens = 0
        self.llm_calls = 0
        self._lock = threading.Lock()

    def chat(
        self,
        messages: list[dict],
        *,
        max_ans_tokens: int = DEFAULT_ANS_MAX_TOKENS,
        temperature: float | None = None,
    ) -> str:
        res = self.engine.submit(
            messages,
            enable_thinking=self.enable_thinking,
            max_ans_tokens=max_ans_tokens,
            temperature=temperature,
        )
        if not self.enable_thinking and res.reasoning_tokens > 0:
            raise RuntimeError("Unexpected reasoning tokens in disabled mode")
        with self._lock:
            self.prompt_tokens += res.in_tokens
            self.completion_tokens += res.out_tokens
            self.reasoning_tokens += res.reasoning_tokens
            self.llm_calls += 1
        return res.raw_content

    def generate(
        self,
        prompt: str,
        system: str | None = None,
        temperature: float | None = None,
        max_ans_tokens: int = DEFAULT_ANS_MAX_TOKENS,
    ) -> str:
        msgs: list[dict] = []
        if system:
            msgs.append({"role": "system", "content": system})
        msgs.append({"role": "user", "content": prompt})
        return self.chat(msgs, max_ans_tokens=max_ans_tokens, temperature=temperature)

    def usage_dict(self) -> dict:
        return {
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "reasoning_tokens": self.reasoning_tokens,
            "llm_calls": self.llm_calls,
        }
