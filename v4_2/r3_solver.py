"""Blind worker shared by R3 candidates. Discard the legacy evaluator's internal grade."""
from .adapter import _evaluator
from .r3_policy import observe
from .solve_review import BUILD_ERRORS

_FAILURES = BUILD_ERRORS | {"unsupported_model", "solver_wall_timeout", "solver_error"}


def _blind_score(work, qid, code, destination, *, solver_limit, build_limit):
    """Run the same isolated worker as V4.2, without reading any reference record."""
    from .data import ensure_public_inputs
    ensure_public_inputs(work)
    manifest = work / "inputs/public_input_manifests" / f"{qid}.json"
    destination.mkdir(parents=True, exist_ok=True)
    candidate = destination / "candidate.py"
    candidate.write_text(code, encoding="utf-8")
    # V3 requires a numeric argument for its internal grader. Discard that grade
    # and reconstruct all solver statuses from the worker's public observations.
    raw = _evaluator.evaluate_code(
        candidate, destination / "job", gold=0.0, solver_limit=solver_limit, build_limit=build_limit,
        input_manifest=str(manifest.resolve()) if manifest.is_file() else None,
    )
    solver = raw.get("solver")
    if solver:
        status = observe({"solver": solver}).kind
        if status == "unresolved":
            status = "solver_not_optimal"
        return {"status": status, "solver": solver}
    if raw.get("status") not in _FAILURES:
        raise ValueError("Unknown third-candidate worker outcome")
    return {key: raw[key] for key in ("status", "error", "error_type", "reason") if key in raw}
