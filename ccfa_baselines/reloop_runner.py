"""ReLoop (NeurIPS 2026, Lian et al.) reproduction runner on SenseCore Qwen3-8B.

Executes the official vendored `reloop` package (`ReLoopPipeline`: 4-stage structured
generation + L1 execution & Gurobi IIS/UnbdRay regeneration + L2 CPT/OPT parameter
perturbation behavioral verification + regression-guarded repair), wiring subprocess
execution to `NATIVE_SOLVER_PYTHON` (`gurobipy` + staged public CSV/JSON inputs)
and certifying final status strictly via a clean unperturbed solve of `final_code`.
"""
from __future__ import annotations

import base64
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid

from .common import (
    HELPER_LAUNCHER,
    TMP_JOBS_ROOT,
    BaselineLLMClient,
    has_public_inputs,
    parse_any_solver_stdout,
    run_isolated_python_subprocess,
    stage_public_inputs,
)

_VENDOR_RELOOP = str(Path(__file__).resolve().parent / "vendor_reloop")
if _VENDOR_RELOOP not in sys.path:
    sys.path.insert(0, _VENDOR_RELOOP)

from reloop import ReLoopPipeline  # noqa: E402
from reloop.executor import _IIS_DIAGNOSTICS_INLINE, CodeExecutor  # noqa: E402
from reloop.prompts import CHAIN_OF_THOUGHT_PROMPT, CHAIN_OF_THOUGHT_SYSTEM  # noqa: E402

EXTERNAL_FILE_NOTE = (
    "\n\nNote: Any declared input CSV/JSON files exist directly in the current working directory "
    "at their declared relative paths; read the complete files from disk rather than hardcoding preview rows."
)


class _IsolatedJobDirReLoopExecutor(CodeExecutor):
    """Drop-in `CodeExecutor` subclass that runs ReLoop's wrapper (including inline Gurobi IIS &
    UnbdRay diagnostics and `data` base64 injection) inside an isolated ephemeral `job_dir`
    with staged `public_inputs`, process-group cleanup, and `NATIVE_SOLVER_PYTHON`.
    """

    def __init__(self, work: Path, qid: str, timeout: int = 90):
        super().__init__(timeout=timeout)
        self.work = work
        self.qid = qid

    def execute(self, code: str, data: dict) -> dict:
        job_dir = (TMP_JOBS_ROOT / f"rl_{os.getpid()}_{uuid.uuid4().hex}").resolve()
        job_dir.mkdir(parents=True, exist_ok=True)
        try:
            stage_public_inputs(self.work, self.qid, job_dir)
            data_b64 = base64.b64encode(json.dumps(data or {}).encode("utf-8")).decode("ascii")
            code_b64 = base64.b64encode(code.encode("utf-8")).decode("ascii")
            wrapper = (
                "import sys, json, base64, traceback\n"
                + f'data = json.loads(base64.b64decode("{data_b64}").decode("utf-8"))\n'
                + f'_reloop_code = base64.b64decode("{code_b64}").decode("utf-8")\n'
                + "_reloop_err = None\n"
                + "_reloop_exit = None\n"
                + "try:\n"
                + "    exec(_reloop_code, globals())\n"
                + "except SystemExit as _se:\n"
                + "    _reloop_exit = _se.code\n"
                + "except Exception as _e:\n"
                + "    _reloop_err = _e\n"
                + "    traceback.print_exc()\n"
                + _IIS_DIAGNOSTICS_INLINE
                + "\nif _reloop_exit is not None:\n"
                + "    sys.exit(_reloop_exit)\n"
                + "if _reloop_err is not None:\n"
                + "    sys.exit(1)\n"
            )
            (job_dir / "__solve_case__.py").write_text(wrapper, encoding="utf-8")
            launcher_fp = job_dir / "__launcher__.py"
            launcher_fp.write_text(HELPER_LAUNCHER, encoding="utf-8")

            proc = run_isolated_python_subprocess(job_dir, launcher_fp.name, timeout=self.timeout)
            parsed = self._parse_output(proc)
            if proc.returncode == 0 and parsed.get("status") is None:
                p_kind, p_val = parse_any_solver_stdout(proc.stdout or "")
                if p_kind == "optimal" and p_val is not None:
                    parsed["status"] = "OPTIMAL"
                    parsed["objective"] = p_val
                elif p_kind == "infeasible":
                    parsed["status"] = "INFEASIBLE"
            return parsed
        except subprocess.TimeoutExpired:
            return {
                "exit_code": -1,
                "status": "TIMEOUT",
                "objective": None,
                "stdout": "",
                "stderr": f"Timed out after {self.timeout}s",
                "error": "Solver timeout",
            }
        except Exception as exc:
            return {
                "exit_code": -1,
                "status": "ERROR",
                "objective": None,
                "stdout": "",
                "stderr": str(exc),
                "error": str(exc),
            }
        finally:
            shutil.rmtree(job_dir, ignore_errors=True)


def run_reloop_case(
    work: Path,
    qid: str,
    user_question: str,
    llm: BaselineLLMClient,
    *,
    solver_limit: int = 90,
) -> dict:
    t0 = time.monotonic()
    ext_files = has_public_inputs(work, qid)
    prob_desc = user_question + (EXTERNAL_FILE_NOTE if ext_files else "")

    # Disable in-memory CPT data perturbation when data lives in external CSV/JSON files (fixes H30)
    pipeline = ReLoopPipeline(
        llm,
        max_repair_iterations=3,
        max_regeneration_attempts=3,
        enable_cpt=not ext_files,
        use_structured_generation=True,
        verbose=False,
    )
    iso_exec = _IsolatedJobDirReLoopExecutor(work, qid, timeout=solver_limit)
    pipeline.verifier.executor = iso_exec

    if ext_files:
        def _cot_external_only(problem_description: str, data=None) -> str:
            prompt = CHAIN_OF_THOUGHT_PROMPT.format(problem_description=problem_description)
            prompt = prompt.replace(
                "1. Define ALL data within your code (extract numbers from the problem description above)",
                "1. Read declared CSV/JSON input files from the current working directory (do NOT hardcode preview rows) and define any inline scalar parameters from the problem description",
            )
            resp = llm.generate(prompt, system=CHAIN_OF_THOUGHT_SYSTEM)
            code = pipeline.generator._extract_code(resp)
            if not code or not code.strip():
                raise ValueError("Chain-of-Thought generation produced no code block")
            return code

        orig_regen = pipeline.generator.regenerate

        def _regen_external(problem_description: str, failed_code: str, error_message: str, data=None) -> str:
            enriched_err = (
                f"{error_message}\nReminder: Read all declared CSV/JSON files from the current working directory "
                "rather than hardcoding preview rows."
            )
            return orig_regen(
                problem_description=problem_description,
                failed_code=failed_code,
                error_message=enriched_err,
                data=data,
            )

        pipeline.generator._generate_chain_of_thought = _cot_external_only
        pipeline.generator.regenerate = _regen_external

    res = pipeline.run(prob_desc, data={})
    rep = res.final_report
    final_code = (res.final_code or "").strip()
    active_data = pipeline.generator.extracted_data if (not ext_files and pipeline.generator.extracted_data) else {}

    # Certify final status & objective strictly from one clean unperturbed solve of `final_code` (fixes H27, H28)
    final_status = "runtime_error" if not final_code else "failed_verification"
    final_obj: float | None = None
    final_stdout = ""
    final_stderr = ""
    if final_code:
        cert = iso_exec.execute(final_code, active_data)
        final_stdout = str(cert.get("stdout") or "")
        final_stderr = str(cert.get("stderr") or "")
        if cert.get("exit_code") == 0 and cert.get("status") == "OPTIMAL" and cert.get("objective") is not None:
            final_status = "optimal"
            final_obj = float(cert["objective"])
        elif cert.get("exit_code") == 0 and cert.get("status") == "INFEASIBLE":
            final_status = "infeasible"
            final_obj = None
        elif cert.get("status") == "TIMEOUT" or cert.get("status") == "TIME_LIMIT":
            final_status = "solver_timeout"

    saved_code = final_code
    if saved_code and active_data:
        data_json_str = json.dumps(active_data, ensure_ascii=False)
        saved_code = f"import json as _rl_json\ndata = _rl_json.loads({data_json_str!r})\n\n" + saved_code

    return {
        "case_id": qid,
        "method": "reloop",
        "status": final_status,
        "returncode": 0 if final_status in ("optimal", "infeasible") else 1,
        "objective": final_obj,
        "elapsed_seconds": round(time.monotonic() - t0, 4),
        "stdout": final_stdout[-4000:],
        "stderr": final_stderr[-2000:],
        "code": saved_code,
        "meta": {
            "reloop_report_status": rep.status if rep else "NONE",
            "iterations": res.iterations,
            "regeneration_count": res.regeneration_count,
            "improved": res.improved,
            "l1_checkpoint_obj": res.l1_checkpoint_obj,
        },
        "usage": llm.usage_dict(),
    }
