"""Public solver observations shared by the R3 branches, selector and evidence checks."""
from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Observation:
    kind: str = "unresolved"
    objective: float | None = None
    seconds: float | None = 0.0


def _number(value):
    return type(value) in (float, int) and math.isfinite(value)


def observe(record: dict) -> Observation:
    """Only the public worker timeout and allowlisted solver fields influence routing."""
    s = record.get("solver") or {}
    elapsed = s.get("elapsed_seconds", None if s else 0.0)
    if record.get("status") == "solver_wall_timeout" or not _number(elapsed) or elapsed < 0:
        elapsed = None
    obj = s.get("objective")
    if (s.get("optimal") is True and s.get("solver_status") == 0
            and s.get("vector_valid") is True and _number(obj)):
        return Observation("optimal", float(obj), elapsed)
    if s.get("solver_status") == 2 and not s.get("optimal"):
        return Observation("infeasible", None, elapsed)
    return Observation(seconds=elapsed)


def agrees(a: Observation, b: Observation) -> bool:
    if a.kind != b.kind or a.kind == "unresolved":
        return False
    if a.kind == "infeasible":
        return True
    x, y = a.objective, b.objective
    return abs(x - y) <= max(0.01, 1e-6 * max(abs(x), abs(y)))
