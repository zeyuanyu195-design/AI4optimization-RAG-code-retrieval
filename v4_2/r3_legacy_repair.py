"""Public build repair prompts for R3. No reference answers or driver state."""
from __future__ import annotations

import os

from .solve_review import BUILD_ERRORS, public_request


def build_repair_request(base: dict, code: str, result: dict) -> dict:
    """Historical V3 first repair and NS syntax fix."""
    if result["status"] not in BUILD_ERRORS:
        raise ValueError("Expected a public build error")
    error = str(result.get("error") or result.get("reason") or result["status"])
    req = public_request(base)
    req["messages"][1]["content"] += (
        "\n\nYour previous attempt returned code that failed with:\nERROR:\n"
        + error[:1200] + "\n\nPREVIOUS CODE:\n" + code[:12000]
        + '\n\nReturn ONLY the corrected JSON {"code": "..."}, fixing the reported error.'
    )
    return req


def compact_build_repair_request(base: dict, code: str, result: dict, *, build_limit: int) -> dict:
    """Reproduce the Round 2 compact repair instructions without its driver or disk lookups."""
    status = result["status"]
    if status not in BUILD_ERRORS:
        raise ValueError("Compact recovery requires a public build error")
    err = str(result.get("error") or result.get("reason") or status)
    req = public_request(base)
    if os.environ.get("AI4OPT_RELAXED_SANDBOX") == "1":
        rule1 = (
            "1. DATA PARSING & INPUT HELPERS: Use `int(round(float(val)))` when parsing integer strings that may have `.0`, "
            "and use `read_csv_rows` (instead of `read_csv`) on headerless or ragged/variable-length CSV tables.\n"
        )
    else:
        rule1 = (
            "1. STRICT SANDBOX WHITELIST: NEVER call `.sort()` (use `arr = sorted(arr)`), "
            "`set.add()` (use `dict` keys `seen[k] = 1`), `.lower()` / `.upper()`, "
            "`int('1.0')` (use `int(round(float(val)))` when parsing integer strings that may have `.0`), "
            "or `read_csv` on ragged/variable-length rows (use `read_csv_rows` for ragged tables)!\n"
        )
    req["messages"][1]["content"] += (
        f"\n\nYour previous attempt failed during model construction/validation with `{status}`:\n"
        f"ERROR: {err[:1000]}\n\n"
        f"PREVIOUS CODE:\n{code[:13000]}\n\n"
        "TARGETED FIX INSTRUCTIONS:\n"
        + rule1
        + f"2. STRICT MODEL SIZE & BUILD SPEED (`<= 20,000` variables, `<= 100,000` constraints, `<= {build_limit}s` build): "
        "If your previous code hit `Model size limit` or `code_build_timeout`, avoid full Cartesian-product variables! "
        "Only create variables for valid/admissible pairs present in the input tables, aggregate symmetric or flow "
        "variables where exact, or use a compact polynomial-size formulation that fits strictly within 20,000 variables "
        "and 100,000 constraints.\n"
        'Return ONLY JSON `{"code": "..."}`.'
    )
    return req
