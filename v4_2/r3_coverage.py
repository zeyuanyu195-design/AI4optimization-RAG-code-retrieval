"""Conservative coverage checks for an existing R3 whole-case context.

Only positive evidence from one field in one anchor can suppress retrieval.
An unrecognized task is a cache miss. No labels, solver results or target
answers enter this decision. Neither the context nor its index is modified.
"""
from __future__ import annotations

import re
import unicodedata

from .mechanisms import domain_only, tags, terms
from .r3_split import _examples


def _norm(text: str) -> str:
    # Keep case and subscripts significant in mathematical copies.
    text = unicodedata.normalize("NFC", text).replace("≤", "<=").replace("≥", ">=")
    text = text.replace("−", "-").replace("∑", "sum").replace("Σ", "sum").replace("∈", " in ")
    return " ".join(text.strip().rstrip(".。").split())


_DOMAIN = re.compile(r"\b(?:binary|integer|continuous)\b|\{\s*0\s*,\s*1\s*\}", re.I)
_BINARY = re.compile(r"\bbinary\b|\{\s*0\s*,\s*1\s*\}", re.I)
_PAIR = r"([a-zA-Z]\w*?)_(?:\{([a-zA-Z]),?\s*([a-zA-Z])\}|([a-zA-Z])([a-zA-Z]))(?!\w)"
_SENSE = re.compile(r"\b(min|max)(?:imi[zs](?:e|ing|ation))?\b", re.I)
_MAKESPAN = re.compile(
    r"min(?:imi[sz]e)? (?:the )?(?:(?:project|overall|schedule|job|completion) )*"
    r"(?:makespan|maximum (?:job )?completion time|latest completion time)(?: (?:ms|c_?max))?", re.I)
_ENTITY = r"(?:order|job|task|operation|item|object|module|worker|employee|customer|client|patient|student)"
_RESOURCE = r"(?:machine(?: tool)?|station|workstation|bin|box|slot|shift|facility|agent|server|room|mode)"
_ASSIGNMENT = re.compile(
    rf"(?:assign (?:each|every) {_ENTITY} to|(?:each|every) {_ENTITY} (?:is|must be|shall be) assigned to) "
    rf"(exactly|at most|at least) (?:one|1) {_RESOURCE}", re.I)
_DECISION = re.compile(
    rf"binary (?:decision (?:variables? )?for )?(?:assigning (?:each )?{_ENTITY} to (?:a )?{_RESOURCE}|"
    rf"{_ENTITY}(?:[- ]to[- ]|[- ]){_RESOURCE} assignment(?:s| variables?)?)", re.I)
_ROLES = re.compile(rf"\b{_ENTITY} ([a-z]) (?:is )?assigned to {_RESOURCE} ([a-z])\b", re.I)
_UNIT = re.compile(
    r"sum_(?:\{([a-zA-Z])(?: in [a-zA-Z]\w*|=[a-zA-Z]\w*)?\}(?:\^\{[a-zA-Z]\w*\})?|([a-zA-Z]))"
    r"\s*" + _PAIR + r"\s*(=|<=|>=)\s*1(?=$| (?:for (?:all|every|each)\b|and sum_)|[:,;])")


def _pair(match, start):
    return (match[start], match[start + 1] or match[start + 3], match[start + 2] or match[start + 4])


def _assignment_variables(line):
    """Require an explicit binary pair with the object and resource names tied to its indices."""
    pair = re.match(_PAIR, line)
    roles = _ROLES.search(line)
    if not pair or not roles or not _BINARY.search(line):
        return None
    if re.search(r"\b(?:integer|continuous|unless|also|and|or|except|fixed|only|when|optional)\b", line, re.I):
        return None
    var, i, j = _pair(pair, 1)
    if i == j or {i, j} != set(roles.groups()):
        return None
    return (var, i, j), roles[2]


def _assignment_row(line, pairs, sense):
    # A weighted sum, transpose, conditional row, entitlement to skip or a
    # disjunction with another bound does not establish the same mechanism.
    if re.search(r"\b(?:if|unless|except|either|or|optional|when|conditional|only|selected|active)\b", line, re.I):
        return False
    expr = line.rsplit(": ", 1)[-1] if ": sum" in line else line
    match = _UNIT.match(expr)
    if match is None or match[8] != sense:
        return False
    var = _pair(match, 3)
    bound = match[1] or match[2]
    if pairs.get(var) != bound:
        return False
    # A subset or unquantified example cannot prove a universal assignment.
    tail = expr[match.end():]
    scope = re.fullmatch(r" for (?:each|all|every) ([a-zA-Z])(?: in [a-zA-Z]\w*)?", tail)
    return bool(scope and scope[1] == (var[1] if bound == var[2] else var[2]))


def _literal(field, text):
    """A copied formula can cover a task. A bare topic such as 'capacity' cannot."""
    if field == "variables":
        return _DOMAIN.search(text) and re.search(r"[:=]|\bin\s*\{", text)
    if field == "objective":
        return len({m[1].lower() for m in _SENSE.finditer(text)}) == 1 and re.search(
            r"\bsum(?:_|\b)|[+*=]|\b(?:fixed charge|shipping cost|transportation cost)\b", text, re.I)
    return re.search(r"(?<![<>!])=|<=|>=", text) and re.search(r"[A-Za-z]", text)


def _lines(elements, field):
    raw = elements.get(field)
    if isinstance(raw, str):
        raw = raw.splitlines()
    if not isinstance(raw, list):
        return []
    return [_norm(v) for v in raw if isinstance(v, str) and v.strip()]


def coverage(field: str, text: str, anchors: list[dict], parents: dict) -> dict:
    """Return a reproducible skip decision. A miss always leaves retrieval enabled."""
    if field not in ("variables", "objective", "constraints"):
        return {"covered": False, "reason": "unsupported_field"}
    if not isinstance(text, str) or not text.strip() or len(text) > 4096:
        return {"covered": False, "reason": "invalid_task"}
    if not anchors:
        return {"covered": False, "reason": "no_anchor"}
    target = _norm(text)
    literal = _literal(field, target)
    decision = field == "variables" and _DECISION.fullmatch(target)
    makespan = field == "objective" and _MAKESPAN.fullmatch(target)
    assignment = field == "constraints" and _ASSIGNMENT.fullmatch(target)
    if not (literal or decision or makespan or assignment):
        return {"covered": False, "reason": "unproven_mechanism"}

    for anchor in anchors:
        if not isinstance(anchor, dict) or not isinstance(anchor.get("case_id"), str):
            continue
        cid = anchor["case_id"]
        source = parents.get(cid) if isinstance(parents, dict) else None
        if not isinstance(source, dict) or source.get("case_id", cid) != cid:
            continue
        # A partial model inside a shortened prompt cannot be credited for the
        # complete model in the index. Never read the problem's labels or code.
        model = anchor.get("mathematical_model")
        elements = source.get("five_elements")
        if not isinstance(model, str) or not model.strip() or not isinstance(elements, dict):
            continue
        if source.get("mathematical_model") != model:
            continue
        # A long or unsafe field can be dropped when text is projected for the
        # current split call, even though the final whole prompt remains intact.
        if not _examples([{"field": "whole", "case_id": cid, "five_elements": elements}], field):
            continue
        lines = _lines(elements, field)
        if field == "objective" and len(lines) != 1:
            continue
        pairs = {}
        if assignment:
            for row in _lines(elements, "variables"):
                if parsed := _assignment_variables(row):
                    pairs[parsed[0]] = parsed[1]
        for number, line in enumerate(lines, 1):
            if literal and target == line:
                reason = "same_field_formula"
            elif makespan and _MAKESPAN.fullmatch(line):
                reason = "minimize_makespan"
            elif decision and _assignment_variables(line):
                reason = "binary_pair_assignment"
            elif assignment and _assignment_row(line, pairs, {
                    "exactly": "=", "at most": "<=", "at least": ">="}[assignment[1].lower()]):
                reason = "binary_assignment_" + assignment[1].lower().replace(" ", "_") + "_one"
            else:
                continue
            return {"covered": True, "reason": reason, "case_id": cid, "line": number}
    return {"covered": False, "reason": "no_confirmed_match"}


_SPECIAL_VAR_OBJ_TAGS = frozenset({
    "extremum", "absolute", "piecewise", "product", "choice_probability", "risk", "stochastic", "makespan",
})

# Non-trivial MILP linearization / structural idioms where a targeted local fragment provides genuine formula value
# when absent from the retrieved whole-case anchors (as opposed to standard linear sum/capacity/assignment rows).
_STRUCTURAL_CONSTR_TAGS = frozenset({
    "big_m", "nonoverlap", "subtour", "piecewise", "extremum", "absolute", "makespan",
    "product", "ratio", "fixed_charge", "precedence", "time_window", "initial_terminal",
    "stochastic", "risk", "choice_probability", "incompatibility", "logic", "overtime_slack",
})


def mechanism_coverage(field: str, text: str, anchors: list[dict], parents: dict) -> dict:
    """Mechanism-level whole-case coverage check to avoid diluting strong whole-case anchors with redundant fragments.

    A sub-task is covered when intact present whole-case anchors already implement its non-trivial
    LP/MILP linearization mechanisms (from mechanisms.tags). Local retrieval triggers ONLY when:
    1. No valid whole-case anchor exists, or
    2. The sub-task requires a structural MILP mechanism tag absent from all accepted whole-case anchors, or
    3. None of the sub-task's mechanism tags appear anywhere in the accepted whole-case anchors AND lexical overlap < 15%.
    """
    exact = coverage(field, text, anchors, parents)
    if exact["covered"] or exact["reason"] in ("unsupported_field", "invalid_task", "no_anchor"):
        return exact

    valid_anchors: list[tuple[str, str]] = []
    for anchor in anchors:
        if not isinstance(anchor, dict) or not isinstance(anchor.get("case_id"), str):
            continue
        cid = anchor["case_id"]
        source = parents.get(cid) if isinstance(parents, dict) else None
        if not isinstance(source, dict) or source.get("case_id", cid) != cid:
            continue
        model = anchor.get("mathematical_model")
        elements = source.get("five_elements")
        if not isinstance(model, str) or not model.strip() or not isinstance(elements, dict):
            continue
        if source.get("mathematical_model") != model:
            continue
        desc = source.get("description") if isinstance(source.get("description"), str) else ""
        all_elem = "\n".join("\n".join(_lines(elements, f)) for f in ("variables", "objective", "constraints"))
        valid_anchors.append((cid, f"{desc}\n{all_elem}\n{model}"))

    if not valid_anchors:
        return {"covered": False, "reason": "no_valid_anchor"}

    top_cid = valid_anchors[0][0]
    task_tags = tags(text)
    all_anchor_tags: set[str] = set()
    tag_witness: dict[str, str] = {}
    all_anchor_terms: set[str] = set()
    for cid, blob in valid_anchors:
        atags = tags(blob)
        for tg in atags:
            tag_witness.setdefault(tg, cid)
        all_anchor_tags.update(atags)
        all_anchor_terms.update(terms(blob))

    if field in ("variables", "objective"):
        missing_special = (task_tags & _SPECIAL_VAR_OBJ_TAGS) - all_anchor_tags
        if missing_special:
            return {"covered": False, "reason": "uncovered_special_" + sorted(missing_special)[0]}
        return {"covered": True, "reason": "anchor_field_idiom_covered", "case_id": top_cid}

    # field == "constraints"
    if domain_only(text):
        return {"covered": True, "reason": "anchor_domain_covered", "case_id": top_cid}
    if task_tags:
        missing_structural = (task_tags & _STRUCTURAL_CONSTR_TAGS) - all_anchor_tags
        if missing_structural:
            return {"covered": False, "reason": "uncovered_mechanism_" + sorted(missing_structural)[0]}
        shared_tags = task_tags & all_anchor_tags
        if shared_tags:
            first_tag = sorted(shared_tags)[0]
            return {"covered": True, "reason": "anchor_mechanism_covered", "case_id": tag_witness.get(first_tag, top_cid)}

    t_terms = set(terms(text))
    if not t_terms:
        return {"covered": True, "reason": "anchor_generic_covered", "case_id": top_cid}
    overlap = len(t_terms & all_anchor_terms) / len(t_terms)
    if overlap >= 0.15:
        return {"covered": True, "reason": "anchor_lexical_covered", "case_id": top_cid}
    if task_tags:
        missing_any = sorted(task_tags - all_anchor_tags)
        if missing_any:
            return {"covered": False, "reason": "uncovered_mechanism_" + missing_any[0]}
    return {"covered": False, "reason": "low_anchor_overlap"}
