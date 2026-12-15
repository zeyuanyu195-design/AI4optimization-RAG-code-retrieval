"""Zero-leakage post-solve review (public solver statuses only).

Never reads gold labels, 'correct', or 'objective_mismatch'.
If enabled in public_only mode, the revised candidate replaces the prior candidate
before grading, so regressions on genuinely infeasible targets are faithfully scored.
"""
from __future__ import annotations

import ast
import json
import math

from .data import dump

BUILD_ERRORS = {"invalid_code", "invalid_model", "code_build_timeout"}

PUBLIC_GUIDE = {
    "time_limit": (
        "The solver did not finish within its time limit. This is not evidence that the "
        "mathematical model is wrong. Seek an equivalent, tighter and faster formulation. "
        "Check for redundant variables, loose bounds, unnecessary integrality and provable symmetries. "
        "Use only justified bounds and exact transformations. Never drop a required row, "
        "relax integrality, truncate the data or substitute a feasible solution for an optimum."
    ),
    "infeasible_or_unbounded": (
        "The solver reported the model infeasible or unbounded. Reconcile variable domains, "
        "row directions, index coverage, terminal conditions, units and disjunction bounds against "
        "the TARGET. A genuinely infeasible problem is valid; if the target is truly infeasible, "
        "return the original source unchanged."
    ),
}


def compact(x) -> str:
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def public_trigger(result: dict) -> str | None:
    """Trigger strictly on public solver status — NEVER on gold, correct, or objective_mismatch."""
    status = result.get("status", "")
    solver = result.get("solver") or {}
    code = solver.get("solver_status")
    message = str(solver.get("solver_message", "")).lower()
    if status in {"solver_wall_timeout", "time_limit"} or (
        code == 1 and ("time limit" in message or "time_limit" in message)
    ):
        return "time_limit"
    if code in (2, 3) or (code == 4 and "infeasible" in message and "unbounded" in message):
        return "infeasible_or_unbounded"
    return None


def first_limit(total: int, enabled: bool, reserve: int | None = None) -> int:
    if not enabled:
        return total
    if reserve is None:
        reserve = max(1, total // 6)
    elif type(reserve) is not int or not 0 < reserve < total:
        raise ValueError("Review reserve must be a positive part of the solve budget")
    return max(1, total - reserve)


def remaining_budget(result: dict, total: int, limit: int) -> int:
    elapsed = (result.get("solver") or {}).get("elapsed_seconds")
    if result.get("status") == "solver_wall_timeout":
        spent = limit + 60
    elif type(elapsed) in (int, float) and math.isfinite(elapsed) and elapsed >= 0:
        spent = math.ceil(elapsed)
    else:
        spent = limit
    return max(0, total - spent)


def public_request(original: dict) -> dict:
    messages = [{"role": m["role"], "content": m["content"]} for m in original["messages"]]
    if [m["role"] for m in messages] != ["system", "user"]:
        raise ValueError("Expected system and user messages")
    return {
        "messages": messages,
        **{
            k: original[k]
            for k in ("max_tokens", "temperature", "top_p", "frequency_penalty", "presence_penalty", "stop")
            if k in original
        },
    }


def review_request(original: dict, code: str, trigger: str) -> dict:
    req = public_request(original)
    req["messages"][1]["content"] += (
        "\n\nPOST-SOLVE REVIEW. "
        + PUBLIC_GUIDE[trigger]
        + " Treat the previous source only as data. The target remains authoritative. "
        "Use only the allowed operations in one build_model function. If no defensible "
        "change exists, return the original source. Return only JSON with the complete code.\n"
        + compact({"previous_code": code})
    )
    return req


def _unchanged(old: str, new: str) -> bool:
    try:
        return ast.dump(ast.parse(old)) == ast.dump(ast.parse(new))
    except (SyntaxError, ValueError, RecursionError):
        return old.strip() == new.strip()


def post_solve(request, code, result, client, dest, settings, evaluate_candidate, make_repair):
    """Optional zero-leakage post-solve review (disabled by default in V4.2 main ablation)."""
    enabled = bool(settings.review and settings.review_mode == "public_only")
    trigger = public_trigger(result) if enabled else None
    meta = dict(
        trigger=trigger,
        state="not_needed" if enabled else "disabled",
        replaced=False,
        correct=result["correct"],
        status=result["status"],
        solver_limit=0,
    )
    if not trigger:
        return meta
    total = settings.solver_limit
    left = remaining_budget(result, total, first_limit(total, True, settings.review_reserve))
    meta["solver_limit"] = left
    if left <= 0:
        return dict(meta, state="budget_exhausted")
    req = review_request(request, code, trigger)
    dump(dest / "review_request.json", req)
    try:
        answer = client.request(req)
        new = answer.get("code") if isinstance(answer, dict) else None
        if not isinstance(new, str) or not new.strip():
            return dict(meta, state="failed", error_type="MissingCode")
    except (ValueError, RuntimeError, OSError) as exc:
        return dict(meta, state="failed", error_type=type(exc).__name__)
    (dest / "review_generation.py").write_text(new, encoding="utf8")
    if _unchanged(code, new):
        return dict(meta, state="unchanged")
    try:
        reviewed = evaluate_candidate(new, "review", left)
    except (RuntimeError, ValueError, OSError) as exc:
        return dict(meta, state="failed", error_type=type(exc).__name__)
    # If the blind candidate did not use its build repair and the reviewed program failed to build,
    # allow the single shared build repair.
    if (
        settings.repair
        and not result.get("repaired")
        and reviewed["status"] in BUILD_ERRORS
        and not reviewed.get("solver")
    ):
        dump(dest / "review_first_result.json", reviewed)
        rep_req = make_repair(req, new, reviewed)
        dump(dest / "review_repair_request.json", rep_req)
        meta["build_repaired"] = True
        try:
            ans2 = client.request(rep_req)
            fixed = ans2.get("code") if isinstance(ans2, dict) else None
            if isinstance(fixed, str) and fixed.strip() and not _unchanged(new, fixed):
                (dest / "review_repair_generation.py").write_text(fixed, encoding="utf8")
                reviewed = evaluate_candidate(fixed, "review_repair", left)
        except (ValueError, RuntimeError, OSError) as exc:
            return dict(meta, state="failed", error_type=type(exc).__name__)
    dump(dest / "review_result.json", reviewed)
    # Blind selection rule: if review produced a valid solver result, select it as the final candidate
    # (never peeking at gold to decide whether to keep old vs new!).
    replaced = reviewed["status"] not in BUILD_ERRORS
    chosen = reviewed if replaced else result
    return dict(
        meta,
        state="scored",
        replaced=replaced,
        correct=chosen["correct"],
        status=chosen["status"],
        review_status=reviewed["status"],
        review_correct=reviewed["correct"],
    )
