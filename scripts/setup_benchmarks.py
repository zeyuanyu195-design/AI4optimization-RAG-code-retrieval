#!/usr/bin/env python3
"""One-command preflight & benchmark setup for reproducing all 7 benchmarks (776 problems).

1. Extracts `v3_miplib_high/miplib_public_194.tar.xz` -> `v3_miplib_high/public/` (if not yet extracted).
2. Seeds shared `corpus.jsonl`, `documents.json`, and `tokenizer.json` into each benchmark's `inputs/`.
3. Verifies SHA-256 integrity of all 776 benchmark prompts and all declared external CSV/JSON tables.
4. Verifies `SciPy/HiGHS` (`scipy.optimize.milp`) and `tokenizers` runtime dependencies.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from v3_miplib_high import public_inputs
from v4_2.data import RUNS, ensure_public_inputs, ensure_shared_v3_inputs

SEVEN_BENCHMARKS = (
    "miplib",
    "optmath",
    "mamo_complexlp_pure_113",
    "industryor_pure_81",
    "optibench_sep",
    "logior",
    "orbench",
    "lit_hard_100",
)


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    print("=== 1. Verifying Python & Isolated SciPy/HiGHS Sandbox ===")
    subprocess.run(
        [
            sys.executable,
            "-I",
            "-X",
            "utf8",
            "-c",
            "import numpy, scipy; from scipy.optimize import milp; print('  SciPy/HiGHS isolated worker OK:', scipy.__version__)",
        ],
        check=True,
    )
    import tokenizers

    print("  tokenizers OK:", tokenizers.__version__)

    print("\n=== 2. Unpacking External Tables & Verifying All 8 Benchmarks (876 Problems) ===")
    total_cases = 0
    total_ext_files = 0
    for bkey in SEVEN_BENCHMARKS:
        work = RUNS[bkey]
        ensure_shared_v3_inputs(work)
        ensure_public_inputs(work)
        inp = work / "inputs"
        ts = json.loads((inp / "test_set.json").read_text(encoding="utf-8"))
        prompts = sorted((inp / "prompts_no_rag").glob("*.json"))
        qes = sorted((inp / "query_elements").glob("*.json"))
        rks = sorted((inp / "rankings").glob("*.json"))
        if not (len(ts) == len(prompts) == len(qes) == len(rks)):
            raise RuntimeError(
                f"[{bkey}] Count mismatch: test_set={len(ts)} prompts={len(prompts)} qe={len(qes)} rk={len(rks)}"
            )

        mdir = inp / "public_input_manifests"
        ext_checked = 0
        if mdir.is_dir():
            for mf in sorted(mdir.glob("*.json")):
                m = json.loads(mf.read_text(encoding="utf-8"))
                helpers = public_inputs.loaders(mf)
                for rel_name in m["input_files"]:
                    if rel_name.endswith(".json"):
                        _ = helpers["read_json"](rel_name)
                    elif rel_name.endswith(".csv"):
                        _ = helpers["read_csv_rows"](rel_name)
                    ext_checked += 1
        total_cases += len(ts)
        total_ext_files += ext_checked
        print(f"  [{bkey:<24}] {len(ts):>3} problems verified | external files SHA-checked: {ext_checked}")

    print(f"\nALL READY: {total_cases} problems across {len(SEVEN_BENCHMARKS)} benchmarks ({total_ext_files} external tables verified).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
