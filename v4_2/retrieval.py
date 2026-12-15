"""V4.2 retrieval: anchor1 / hybrid deduplication, additive blank semantic fallback, content-hash cache."""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cached_property, lru_cache
import hashlib
import json
import math
import re

from .data import ROOT, corpus
from .mechanisms import directions, domain_only, tags, terms

FIELDS = ("objective", "constraints")
SENSITIVE = {
    "nonoverlap",
    "absolute",
    "big_m",
    "piecewise",
    "subtour",
    "product",
    "precedence",
    "lag",
    "inventory",
    "cohort",
}
SPECIAL = {
    "cardinality": "Distinguish counts from quantities. Derive activation and per-group caps from the target.",
    "one_assignment": "Check exactly-one vs at-most-one, whether splitting is allowed and which index is summed.",
    "fixed_charge": "Charge once per activation. Distinguish shipment volume from assignment times demand.",
    "activation": "Bind the target capacity to the correct activation variable. Do not assume interchangeable sites.",
    "lag": "Check the first eligible return period and the last-period boundary.",
    "absolute": "An epigraph alone cannot enforce a minimum absolute distance.",
    "nonoverlap": "Keep both precedence branches and test each direction independently.",
    "big_m": "Derive a finite target bound per row. Never transfer the source M.",
}


def compact(x) -> str:
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def text_key(field: str, text: str) -> str:
    return field + ":" + hashlib.sha256(text.strip().encode("utf-8")).hexdigest()[:24]


def _domains(text):
    kinds = set(re.findall(r"\b(binary|integer|continuous)\b", text.lower()))
    if re.search(r"\{\s*0\s*,\s*1\s*\}", text):
        kinds.add("binary")
    return kinds


@dataclass(frozen=True)
class Card:
    case: str
    group: str
    source: str
    field: str
    line: int
    text: str
    labels: frozenset
    signs: frozenset


def cards_for(items: list[dict], fields=FIELDS) -> list[Card]:
    return [
        Card(
            row["case_id"],
            row["group_id"],
            row["source_dataset"],
            field,
            pos,
            s.strip(),
            tags(s),
            directions(s),
        )
        for row in items
        for field in fields
        for pos, s in enumerate(row["five_elements"][field].splitlines(), 1)
        if s.strip()
    ]


def compatible(text: str, card: Card) -> bool:
    if card.field == "objective":
        def sense(s):
            m = re.search(r"\b(min|max)(?:imi[sz]\w*)?\b", s.lower())
            return m[1] if m else None

        a, b = sense(text), sense(card.text)
        return not (a and b and a != b)
    if {"nonoverlap", "big_m"} <= (tags(text) & card.labels):
        return True
    a, b = directions(text), card.signs
    return not a or not b or bool(a & b)


def _parts(text: str, separators: str):
    start, stack = 0, []
    pairs = {"(": ")", "[": "]", "{": "}"}
    for i, ch in enumerate(text):
        if ch in pairs:
            stack.append(pairs[ch])
        elif stack and ch == stack[-1]:
            stack.pop()
        elif not stack and ch in separators:
            yield text[start:i].strip()
            start = i + 1
    yield text[start:].strip()


def _comma_spacing(text: str) -> str:
    return re.sub(r"\s*,\s*", ",", text)


@lru_cache(maxsize=8192)
def _symbols(declaration: str) -> tuple[str, ...]:
    symbols = []
    for clause in _parts(declaration, ";"):
        header = next(_parts(clause, ":"))
        for item in _parts(header, ","):
            item = re.sub(r"^(?:and|or)\s+", "", item, flags=re.I)
            for term in re.split(r"\s+and\s+", item):
                term = re.sub(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)\s*(?:<=|>=|≤|≥)\s*", "", term)
                name = next(_parts(term, " \t=∈<>≤≥"))
                if not name or name.lower() in {"and", "or", "with", "for", "the", "of", "to", "from", "each", "per", "all"}:
                    continue
                if (name[0], name[-1]) in {("(", ")"), ("[", "]")}:
                    symbols.extend(_parts(name[1:-1], ","))
                elif name[0].isalpha() or name[0] == "_":
                    symbols.append(name)
    return tuple(_comma_spacing(s) for s in symbols if s)


def excerpt(card: Card, fields: dict, source_tags: set[str]) -> dict:
    lines = fields[card.field].splitlines()
    companion = []
    joint = card.labels & SENSITIVE
    if joint:
        for i, s in enumerate(lines, 1):
            if i != card.line and joint & tags(s):
                companion.append(s)
    focus = _comma_spacing(" ".join([card.text, *companion]))
    selected = {}
    for k in ("variables", "parameters"):
        definitions = []
        for declaration in fields[k].splitlines():
            names = _symbols(declaration)
            if any(sym and re.search(r"(?<!\w)" + re.escape(sym) + r"(?!\w)", focus) for sym in names):
                definitions.append(declaration)
        if not definitions and k == "variables":
            definitions = fields[k].splitlines()[:4]
        selected[k] = definitions
    if "symmetry" not in source_tags:
        companion = [s for s in companion if "symmetry" not in tags(s)]
    return dict(
        case_id=card.case,
        field=card.field,
        line=card.line,
        fragment=card.text,
        related=companion,
        **selected,
    )


_SUM = re.compile(r"∑|Σ|(?i:\bsum(?:\b|_))")
_FOR = r"(?i:for\s+(?:each|every|all))\s+([a-zA-Z])(?:\s*(?:in\b|∈)\s*[a-zA-Z]\w*)?"
_UNIT_SUM = re.compile(
    r"(?:∑|Σ|(?i:sum))_?\{\s*([a-zA-Z])\s*(?:in\b|∈)\s*[a-zA-Z]+(?:_([a-zA-Z]))?\s*\}"
    r"\s*[a-zA-Z][a-zA-Z0-9]*_(\{[a-zA-Z](?:\s*,\s*[a-zA-Z])?\}|[a-zA-Z](?:,?[a-zA-Z])?)"
    r"\s*(=|<=|>=)\s*1\.?"
)


def _unit_sum(text: str, *, reference: bool = False):
    text = text.strip().replace("≤", "<=").replace("≥", ">=")
    prefix = re.match(_FOR + r"\s*[:,]\s*", text)
    if prefix:
        text = text[prefix.end() :]
    elif reference:
        text = re.sub(r"^[A-Za-z]+(?:[ -][A-Za-z]+)*:\s*", "", text)
    suffix = re.search(r"\s+" + _FOR + r"\.?$", text)
    if suffix:
        if prefix:
            return None
        text = text[: suffix.start()]
    row = _UNIT_SUM.fullmatch(text)
    if not row:
        return None
    bound, domain_index, indices, sense = row.groups()
    indices = re.sub(r"[{},\s]", "", indices)
    if indices.count(bound) != 1:
        return None
    free = indices.replace(bound, "")
    if domain_index and domain_index != free:
        return None
    qualifier = prefix or suffix
    if qualifier and qualifier[1] != free:
        return None
    return sense, len(indices), indices.index(bound), bool(domain_index)


class Index:
    def __init__(self, items=None, dense=None, precomputed: dict | None = None, *, fields=FIELDS):
        items = corpus() if items is None else items
        self.parents = {x["case_id"]: x for x in items}
        if precomputed and fields != FIELDS:
            raise ValueError("Precomputed rows require the original card ordering")
        self.cards = cards_for(items, fields)
        self.dense = dense
        self.precomputed = precomputed or {}
        self.vectors = None if dense is None else dense.vectors([c.text for c in self.cards])
        self.postings: dict[str, list[tuple[int, int]]] = defaultdict(list)
        self.by_field: dict[str, list[int]] = defaultdict(list)
        lengths = []
        for idx, c in enumerate(self.cards):
            freq = Counter(terms(c.text))
            lengths.append(sum(freq.values()))
            self.by_field[c.field].append(idx)
            for word, n in freq.items():
                self.postings[word].append((idx, n))
        avg = sum(lengths) / max(len(lengths), 1)
        self.norm = [1.5 * (0.25 + 0.75 * l / max(avg, 1)) for l in lengths]

    def bm25(self, text: str) -> Counter:
        scores: Counter = Counter()
        for word in sorted(set(terms(text))):
            hits = self.postings.get(word, ())
            weight = math.log((len(self.cards) + 1) / (len(hits) + 0.5))
            for idx, tf in hits:
                scores[idx] += weight * tf * 2.5 / (tf + self.norm[idx])
        return scores

    def _search_one(
        self,
        task: dict,
        dense_row,
        accepted: set[str],
        pool: set[str],
        allowed: set[str] | None,
        per_task: int,
        exclude_sources: tuple[str, ...],
        semantic_threshold: float | None,
    ) -> dict:
        text, field = task["text"], task["field"]
        want = tags(text)
        row = dict(task_id=task["id"], field=field, text=text, labels=sorted(want), hits=[])
        if field == "constraints" and domain_only(text):
            row["reason"] = "domain_in_symbol_table"
            return row

        scores = self.bm25(text)
        ids = [
            idx
            for idx in self.by_field[field]
            if (allowed is None or self.cards[idx].case in allowed)
            and self.cards[idx].source not in exclude_sources
        ]
        sparse = sorted((i for i in ids if scores[i] > 0), key=lambda i: -scores[i])
        ranks = [{idx: r for r, idx in enumerate(sparse, 1)}]
        if dense_row is not None:
            ranks.append({idx: r for r, idx in enumerate(sorted(ids, key=lambda i: -float(dense_row[i])), 1)})

        preferred = []
        fallback = []
        words = set(terms(text))
        signs = directions(text)
        domains = _domains(text) if field == "variables" else set()
        for idx in ids:
            c = self.cards[idx]
            same_domain = False
            if domains:
                other = _domains(c.text)
                same_domain = bool(domains & other)
                if other and not same_domain:
                    continue
            common = c.labels & want
            dest = preferred
            if not common:
                if want or (not same_domain and scores[idx] < 7):
                    continue
                shared = len(set(terms(c.text)) & words)
                # A variable name is often short. Require a shared domain AND
                # two content words, including a modeling role, for a short match.
                same_role = (same_domain and shared >= 2 and
                             bool(words & set(terms(c.text)) & {
                                 "assignment", "allocation", "flow", "inventory", "activation",
                                 "selection", "production", "opening", "quantity", "shipment",
                                 "capacity", "duration", "schedule", "start", "purchase",
                             }))
                if not same_role and scores[idx] < 7:
                    continue
                if shared < 3 and not same_role:
                    if not (
                        shared == 2
                        and field == "constraints"
                        and c.case in accepted
                        and not c.labels
                        and len(signs) == 1
                        and signs == c.signs
                        and _SUM.search(text)
                        and _SUM.search(c.text)
                    ):
                        continue
                    dest = fallback
            if "nonoverlap" in want and "big_m" in want and not {"big_m", "nonoverlap"} <= common:
                continue
            if not compatible(text, c) or ("symmetry" in c.labels and "symmetry" not in want):
                continue
            rrf = sum(61 / (60 + rank[idx]) for rank in ranks if idx in rank) / len(ranks)
            prior = 0.22 if c.case in accepted else (0.07 if c.case in pool else 0)
            overlap = len(common) / max(1, len(want))
            explicit = 0.12 if c.field == "constraints" and c.signs else 0
            structure = 0.10 if "cardinality" in common and re.search(r"for all|∀", c.text) else 0
            score = overlap + 0.36 * rrf + prior + explicit + structure - 0.06 * len(c.labels - want)
            dest.append((score, idx, common))

        if not preferred and len(fallback) == 1:
            preferred = fallback

        formula = None
        if not preferred and not fallback and not want and field == "constraints" and task.get("source") in ("proposed", "revised"):
            formula = _unit_sum(text)
            if formula:
                for idx in ids:
                    c = self.cards[idx]
                    if c.case in accepted and not c.labels and _unit_sum(c.text, reference=True) == formula:
                        preferred.append((0.34, idx, frozenset()))

        groups = set()
        for score, idx, common in sorted(preferred, key=lambda x: (-x[0], x[1])):
            c = self.cards[idx]
            if c.group in groups:
                continue
            groups.add(c.group)
            match_type = "lexical_only" if not common else ("all_labels" if want <= c.labels else "some_labels")
            hit = dict(
                index=idx,
                case_id=c.case,
                line=c.line,
                match=match_type,
                matched=sorted(common),
                missing=sorted(want - c.labels),
                score=round(score, 5),
                scope="accepted" if c.case in accepted else ("pool" if c.case in pool else "library"),
                ranks=[r.get(idx) for r in ranks],
            )
            if preferred is fallback:
                hit["evidence"] = "accepted_sum_same_direction"
            if formula:
                hit.update(match="unit_sum_only", evidence="accepted_unit_sum")
            row["hits"].append(hit)
            if len(groups) == per_task:
                break

        # Additive-only semantic fallback strictly on blanks (preserves all existing lexical & label hits).
        if not row["hits"] and dense_row is not None and semantic_threshold is not None:
            best = None
            for idx in ids:
                sim = float(dense_row[idx])
                if sim < semantic_threshold:
                    continue
                c = self.cards[idx]
                if not compatible(text, c) or ("symmetry" in c.labels and "symmetry" not in want):
                    continue
                if best is None or sim > best[0]:
                    best = (sim, idx)
            if best is not None:
                sim, idx = best
                c = self.cards[idx]
                row["hits"].append(
                    dict(
                        index=idx,
                        case_id=c.case,
                        line=c.line,
                        match="semantic_fallback",
                        evidence="dense_blank_fallback",
                        matched=[],
                        missing=sorted(want),
                        score=round(sim, 5),
                        scope="accepted" if c.case in accepted else ("pool" if c.case in pool else "library"),
                        ranks=[r.get(idx) for r in ranks],
                    )
                )

        if not row["hits"]:
            row["reason"] = "no_supported_match"
        return row

    def search(
        self,
        tasks: list[dict],
        choice: dict,
        scope: str = "library",
        per_task: int = 1,
        exclude_sources: tuple[str, ...] = (),
        semantic_threshold: float | None = 0.68,
    ) -> list[dict]:
        accepted = set(choice.get("accepted_ids", []))
        pool = set(choice.get("candidate_ids", [])) | accepted
        allowed = {"parents": accepted, "pool": pool, "library": None}[scope]
        if per_task < 1:
            raise ValueError("per_task must be positive")

        dense_matrix = None
        if self.dense is not None and tasks:
            dense_matrix = self.dense.vectors([t["text"].strip() for t in tasks]) @ self.vectors.T

        matches = []
        for pos, task in enumerate(tasks):
            key = text_key(task["field"], task["text"])
            # Content-hashed precomputed lookup (works across joint/split and survives revisions of other tasks).
            if (
                dense_matrix is None
                and scope == "library"
                and not exclude_sources
                and key in self.precomputed
            ):
                cached = json.loads(json.dumps(self.precomputed[key]))
                row = dict(
                    task_id=task["id"],
                    field=task["field"],
                    text=task["text"],
                    labels=cached["labels"],
                    hits=[],
                )
                if "reason" in cached and not cached["hits"]:
                    row["reason"] = cached["reason"]
                for h in cached["hits"]:
                    if h.get("match") == "semantic_fallback":
                        if semantic_threshold is None or h.get("score", 0) < semantic_threshold:
                            continue
                    c = self.cards[h["index"]]
                    if (c.case, c.line, c.field) != (h["case_id"], h["line"], task["field"]):
                        raise ValueError("Invalid precomputed dense hit")
                    row["hits"].append(h)
                    if len(row["hits"]) >= per_task:
                        break
                if not row["hits"] and "reason" not in row:
                    row["reason"] = "no_supported_match"
                matches.append(row)
                continue

            dense_row = None if dense_matrix is None else dense_matrix[pos]
            matches.append(
                self._search_one(
                    task,
                    dense_row,
                    accepted,
                    pool,
                    allowed,
                    per_task,
                    exclude_sources,
                    semantic_threshold,
                )
            )
        return matches

    @cached_property
    def tokenizer(self):
        from tokenizers import Tokenizer

        tk = Tokenizer.from_file(str(ROOT / "v3_miplib_high/inputs/tokenizer.json"))
        tk.no_truncation()
        return tk

    def tokens(self, text: str) -> int:
        return len(self.tokenizer.encode(text, add_special_tokens=False).ids) if text else 0

    def pack(
        self,
        matches: list[dict],
        choice: dict,
        style: str = "hybrid",
        budget: int = 12288,
        max_local: int = 6,
    ) -> dict:
        if style not in {"none", "whole", "anchor1", "local", "hybrid"} or budget < 0:
            raise ValueError("Invalid reference style or budget")
        items = []
        used = set()
        anchor_cases = set()
        anchor_sources = []

        def add(item: dict) -> bool:
            if self.tokens(compact(items + [item])) > budget:
                return False
            items.append(item)
            return True

        if style in ("whole", "anchor1", "hybrid"):
            raw_ctx = choice.get("context") or "[]"
            examples = json.loads(raw_ctx) if isinstance(raw_ctx, str) else raw_ctx
            for example in examples:
                ref = {k: example[k] for k in ("case_id", "problem", "mathematical_model", "code") if k in example}
                if add(ref):
                    cid = ref.get("case_id", "")
                    if cid:
                        anchor_cases.add(cid)
                        parent = self.parents.get(cid)
                        if parent:
                            anchor_sources.append(parent["source_dataset"])
                    if style in ("anchor1", "hybrid"):
                        break

        local_count = 0
        if style in ("local", "hybrid"):
            # Prioritize tasks with sensitive mechanisms / explicit tags before semantic fallbacks
            def row_priority(r: dict):
                if not r["hits"]:
                    return (9, r["task_id"])
                h0 = r["hits"][0]
                is_sens = bool(set(r.get("labels", [])) & SENSITIVE)
                tier = 0 if (is_sens and h0["match"] in ("all_labels", "some_labels")) else (
                    1 if h0["match"] in ("all_labels", "some_labels") else (
                        2 if h0["match"] in ("lexical_only", "unit_sum_only") else 3
                    )
                )
                return (tier, -h0.get("score", 0.0), r["task_id"])

            ordered_matches = sorted(matches, key=row_priority)
            max_hits = max((len(r["hits"]) for r in ordered_matches), default=0)
            for n in range(max_hits):
                for row in ordered_matches:
                    if local_count >= max_local:
                        break
                    if n >= len(row["hits"]):
                        continue
                    hit = row["hits"][n]
                    c = self.cards[hit["index"]]
                    # In hybrid mode, skip local fragments from the exact same case already packed as full anchor.
                    if style == "hybrid" and c.case in anchor_cases:
                        hit["packed"] = False
                        hit["skipped_reason"] = "covered_by_anchor"
                        continue
                    item = excerpt(c, self.parents[c.case]["five_elements"], set(row["labels"]))
                    checks = [SPECIAL[k] for k in row["labels"] if k in SPECIAL]
                    if hit.get("evidence") == "accepted_sum_same_direction":
                        checks.append(
                            "Weak lexical match. Verify summation domain and term signs directly from the target."
                        )
                    elif hit.get("evidence") == "accepted_unit_sum":
                        checks.append(
                            "Only unweighted sum structure matches. Verify variable domains and index sets."
                        )
                    elif hit.get("match") == "semantic_fallback":
                        checks.append(
                            "Semantic fallback match. Verify mathematical equivalence directly against the target."
                        )
                    item.update(task=row["task_id"], match=hit["match"], missing=hit["missing"], check=checks)
                    hit["packed"] = add(item)
                    if hit["packed"]:
                        used.add(row["task_id"])
                        local_count += 1

        context = compact(items) if items else ""
        return dict(
            context=context,
            tokens_bge=self.tokens(context),
            budget_bge=budget,
            style=style,
            anchor_cases=sorted(anchor_cases),
            anchor_sources=anchor_sources,
            local_packed=local_count,
            packed_tasks=sorted(used),
            matches=matches,
        )
