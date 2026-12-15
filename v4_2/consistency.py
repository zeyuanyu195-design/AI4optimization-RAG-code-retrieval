"""Generic mathematical consistency checks for proposed plan edits.

Strictly benchmark-agnostic: no dataset-specific CSV paths, column names or family heuristics.
Only checks explicit variable bound intersections and scalar linear interval feasibility.
"""
from __future__ import annotations

from fractions import Fraction
import re


class Conflict(ValueError):
    """A model-derived restriction conflicts with an existing explicit bound."""


_VAR = r"[A-Za-z][A-Za-z0-9_]*(?:\{[a-zA-Z0-9_,]+\})?"
_NUM = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d{1,3})?"
_BOUND = re.compile(rf"({_VAR})\s*(<=|>=|=|≤|≥)\s*({_NUM})")
_BOX = re.compile(rf"({_VAR})\s*(?:∈|\bin)\s*\[\s*({_NUM})\s*,\s*({_NUM})\s*\]")
_BINARY = re.compile(
    rf"(?:binary\s+({_VAR})|({_VAR})\s*(?::\s*)?"
    rf"(?:\bbinary|(?:∈|\bin)\s*\{{\s*0\s*,\s*1\s*\}}))",
    re.I,
)
_INTERVAL = re.compile(rf"({_NUM})\s*(?:<=|≤)\s*({_VAR})\s*(?:<=|≤)\s*({_NUM})")
_TERM = re.compile(rf"\s*([+-]?)\s*(?:({_NUM})\s*[*·]\s*)?({_VAR})\s*")
_ROW = re.compile(rf"([^<>=]+)(<=|>=|=)\s*({_NUM})")


def _bounds(row: dict):
    text = row["text"].strip().rstrip(".")
    if row["field"] == "variables":
        head = re.split(r":\s*(?!binary\b|\s)", text, maxsplit=1, flags=re.I)[0].rstrip()
        binary = _BINARY.fullmatch(head)
        if binary:
            return binary[1] or binary[2], Fraction(0), Fraction(1)
        box = _BOX.fullmatch(head)
        if box:
            return box[1], Fraction(box[2]), Fraction(box[3])
    if row["field"] in {"variables", "constraints"}:
        interval = _INTERVAL.fullmatch(text)
        if interval:
            return interval[2], Fraction(interval[1]), Fraction(interval[3])
        match = _BOUND.fullmatch(text)
        if match:
            x, op, n = match.groups()
            lo = Fraction(n) if op in {">=", "≥", "="} else None
            hi = Fraction(n) if op in {"<=", "≤", "="} else None
            return x, lo, hi
    return None


def _literal(row: dict) -> bool:
    def normalize(s: str) -> str:
        return (
            re.sub(
                r"\s*([=<>≤≥−+\-*,{}])\s*",
                r"\1",
                s.replace("−", "-").replace("≥", ">=").replace("≤", "<="),
            )
            .strip()
            .rstrip(".")
        )

    text = normalize(row["text"])
    return bool(
        text
        and re.search(
            r"(?<![\w+*/·\-=<>])" + re.escape(text) + r"(?![\w+*/·\-=<>]|\.\d)",
            normalize(row.get("evidence", "")),
        )
    )


def _impossible_sum(text: str, bounds: dict[str, tuple[Fraction | None, Fraction | None]]) -> bool:
    """Exact interval test for explicit scalar linear rows."""
    s = text.strip().rstrip(".").replace("−", "-").replace("≤", "<=").replace("≥", ">=")
    row = _ROW.fullmatch(s)
    if not row:
        return False
    lhs, op, rhs = row.groups()
    coeff: dict[str, Fraction] = {}
    pos = 0
    while pos < len(lhs):
        term = _TERM.match(lhs, pos)
        if not term or (pos and not term[1]):
            return False
        sign, factor, x = term.groups()
        if x not in bounds:
            return False
        coeff[x] = coeff.get(x, Fraction(0)) + (-1 if sign == "-" else 1) * Fraction(factor or "1")
        pos = term.end()
    low = Fraction(0)
    high = Fraction(0)
    for x, a in coeff.items():
        lo, hi = bounds[x]
        if lo is None or hi is None or lo > hi:
            return False
        low += min(a * lo, a * hi)
        high += max(a * lo, a * hi)
    rhs_val = Fraction(rhs)
    return (op in ("=", "<=") and low > rhs_val) or (op in ("=", ">=") and high < rhs_val)


def validate_edits(patch: dict, touched_ids: list[str]) -> None:
    """Reject inferred bound/interval contradictions without overriding literal target statements."""
    if not touched_ids:
        return
    original: dict[str, tuple[Fraction | None, Fraction | None]] = {}
    rows = patch["symbols"] + patch["tasks"]
    touched = set(touched_ids)
    # Process existing / literal items before inferred edits.
    for row in sorted(rows, key=lambda r: r["id"] in touched and not _literal(r)):
        is_new = row["id"] in touched
        explicit = is_new and _literal(row)
        values = _bounds(row)
        if not values:
            continue
        x, lo, hi = values
        low, high = original.get(x, (None, None))
        lower = max((v for v in (lo, low) if v is not None), default=None)
        upper = min((v for v in (hi, high) if v is not None), default=None)
        if (
            is_new
            and not explicit
            and lower is not None
            and upper is not None
            and lower > upper
            and (low is None or high is None or low <= high)
        ):
            raise Conflict(
                f"Inferred bounds on {x} have empty intersection. Check the sign and variable domain."
            )
        original[x] = (lower, upper)
    for row in rows:
        if (
            row["id"] in touched
            and row["field"] == "constraints"
            and not _literal(row)
            and _impossible_sum(row["text"], original)
        ):
            raise Conflict(
                f"Inferred linear row {row['id']} cannot hold within the declared bounds. "
                "Recheck coefficients, signs and units."
            )
