"""Transparent LP/MILP mechanism vocabulary for local retrieval."""
from functools import lru_cache
import re

RULES = {
    "one_assignment": r"exactly (?:one|1\b|once)|exact (?:single|task coverage)|\bassign\w* (?:each|every)|\bunique (?:assignment|allocation)|\bsingle (?:visit|source|assignment)|assigned once|visited once",
    "at_most_one": r"at most (?:one|1\b)|no more than one|cannot both|at most once",
    "selection": r"select(?:ed|ion|ing)? (?:exactly |at least )?(?:\d+|two|three|four|five|eight)|exactly (?:p|k|two|three|four|five|eight|\d+) (?:candidate|flight|facilities|sites|products|players)|selection count|flight count|choose exactly (?:k|p|\d+)\b",
    "link": r"(?:activation|opening|selection|indicator|visit|use|assignment|flow|setup|arc|capacity|route|load) (?:consistency|link(?:age|ing)?|definition)|only (?:on|if|when|in) (?:selected|active|opened|used)|zero unless|not selected|selection constraint",
    "availability": r"(?:supply|stock|material|worker|labou?r|land|resource|fleet) availability|supply (?:upper|limit|cap|bound)|resource cap|available supply",
    "incompatibility": r"incompatib|forbidden|prohibit|cannot be assigned|mutual exclusion|not allowed",
    "product": r"product (?:lower|upper|lineari)|lineariz\w* (?:the )?(?:binary )?product|mccormick|bilinear",
    "choice_probability": r"attraction|sblp|multinomial logit|choice probabilit|market share",
    "loss": r"spoilage|decay|evaporation|shrinkage|loss rate|loss adjusted|yield coefficient",
    "cardinality": r"cardinality|number of (?:outlets|customers|stores|jobs|selected|active|open|facilities|vehicles|machines|tasks|routes|products|stocks|employees)|at most (?:one|k|\d+) (?:of |items|machines|jobs|vehicle|facilit|store)|team workload cap|count limit|maximum count",
    "capacity": r"\bcapacit(?:y|ies)\b|resource (?:limit|availability|budget)|load limit|workload (?:limit|cap)|\bavailable (?:hours|time|labor|resource)|machine time|labor (?:hours|limit)|warehouse space|cannot exceed (?:the )?available",
    "activation": r"(?:only (?:if|when)|unless|link\w*|capacity|conditional).{0,42}(?:open(?:ed)?|used|usage|active|activation|setup|selected|built|enabled)|\b(?:opened|activated|used|installed) (?:bin|facility|capacity)|\b(?:opening|activation|on.off|binary|setup) (?:link|implication)|flow.{0,18}selected (?:edge|arc)",
    "fixed_charge": r"fixed (?:\w+ ){0,3}(?:cost|fee|charge|opening)|(?:opening|startup|start up|setup|activation|installation) (?:cost|fee|charge)",
    "transport": r"\b(?:transport\w*|shipping|shipment|delivery|freight|distribution|routing|travel) (?:\w+ ){0,3}(?:cost|expense|distance)|\b(?:cost|expense) of (?:shipping|transport|delivery)",
    "demand": r"demand.{0,16}(?:satisf|coverage|met\b|fulfil|requirement|balance)|(?:meet|cover|satisf\w*|fulfil\w*).{0,35}demand|demand at each|supply demand",
    "cover": r"(?:at least (?:one|1)|cover(?:ed|age)?|dominat\w*).{0,20}(?:once|by|each|every|set|constraint|requirement|sensor|facility)|set covering|at least one of",
    "balance": r"\b(?:flow|material|node|commodity|mass|production|supply|energy|cash|cargo|load|vehicle|traffic|network) (?:flow )?(?:conservation|balance)|(?:conservation|balance) of (?:\w+ ){0,2}flow|inflow.{0,55}outflow|outflow.{0,55}inflow|incoming.{0,35}outgoing",
    "inventory": r"\b(?:inventor(?:y|ies)|stock (?:balance|level|holding|out|capacity)|storage (?:balance|limit|capacity|level|cost)|stockpile|backlog|backorder\w*|carryover|carried forward|holding cost|stockout)",
    "initial_terminal": r"\b(?:initial|terminal|first period|final (?:period|stage|month|week|day)|end of (?:the )?(?:horizon|year)|boundary condition|horizon end)\b",
    "lag": r"\b(?:lead time|time lag|transit time|delay(?:ed)? (?:return|arrival)|return lag|repair(?:ed)? tools?|slow repair|fast repair|time shift|shipping lag|travel lag|pipeline inventory|delayed delivery|replenishment lag)\b",
    "cohort": r"cohort|dwell time|shelf life|expiry|perishab\w*|expir(?:e|ation)|age indexed|age bucket|arrival period|residence time|remaining lifetime|maximum stay|age window|age limit",
    "time_window": r"time window|release (?:date|time)|deadline|due date|earliest (?:start|arrival)|latest (?:start|finish|arrival)|must (?:finish|start) by",
    "precedence": r"preceden|predecessor|successor|must (?:be )?(?:finish|complet\w*) before|technological order|job order|after (?:the )?completion",
    "nonoverlap": r"non ?overlap|no clash|disjunctive (?:machine|schedul|ordering)|cannot overlap|no overlap|at (?:the )?same time|one (?:task|job|operation|package) at a time|not overlap|cannot be processed simultaneously|pairwise (?:separation|sequencing)",
    "makespan": r"\bmakespan|c[_ ]?max\b|maximum (?:completion|finish|processing) time|last completion",
    "route": r"\bdepot\b|visit (?:each|every)|(?:vehicle|truck|route) (?:routing|tour|return|departure|visit|path|arc)|\btour\b|routes?\b.{0,15}(?:length|distance|time)|return to (?:the )?(?:origin|warehouse|center)|visited exactly",
    "subtour": r"subtour|miller tucker|\bmtz\b|acyclic|prevent cycles|eliminat\w* cycles|no cycles|cycle elimination",
    "big_m": r"big ?m\b|\bm_big\b|\bm[12]_\w+\s*\*|\bm\s*\*?\s*\(\s*1\s*[-−]|(?:\+|[-−])\s*m\s*\*?\s*[zyx]_|large constant",
    "absolute": r"absolute (?:difference|value|deviation|distance)|manhattan|rectilinear|l1 norm|\babs_(?:le|ge)|\|[a-z][^|]{0,60}[-−]\s*[a-z][^|]{0,60}\||\|delta_",
    "overtime_slack": r"overtime|cap with overage|excess (?:capacity|release)|capacity (?:slack|overage|violation)|soft capacity",
    "piecewise": r"piecewise|sos2|convex combination|breakpoint|stepwise|tiered (?:cost|price|discount)|quantity discount",
    "ratio": r"(?:minimum|maximum|required|at least|at most|bounded) (?:\w+ ){0,2}(?:percentage|share|proportion|fraction|ratio)|\b(?:ratio|proportion|percentage|concentration|composition|mixture|blend quality|weighted average)\b|\d\s*%",
    "stochastic": r"\b(?:expected|expectation|scenario|probabilit\w*|stochastic|chance constraint|nonanticipativ\w*|recourse)\b",
    "risk": r"\bcvar\b|conditional value at risk|variance|portfolio risk|risk limit|risk measure|worst case|robust(?:ness)?\b",
    "symmetry": r"symmetry|symmetr[yic]+ breaking|interchangeable|lower indexed bins",
    "shift": r"\b(?:shift|roster|staffing|workforce|workday|consecutive (?:working |work )?(?:days|hours)|minimum rest|rest period)",
    "ramp": r"ramp (?:up|down|rate|limit)|minimum (?:up|down) time|unit commitment|minimum on time|minimum off time",
    "logic": r"\b(?:if and only if|implies|implication|either|exclusive or|conditional logic|at most one of|logical dependency|logical constraint|indicator constraint)\b",
    "budget": r"\bbudget\b|spending limit|capital limit|funds available|available capital",
    "penalty": r"penalt\w*|penaliz\w*|tardiness|lateness|shortage cost|overtime cost|unmet demand cost",
    "revenue": r"\b(?:profit\w*|revenue\w*|net income|net return|sales value|economic benefit)\b",
    "cost": r"\b(?:costs?|expenses?|expenditure|spending|fees?)\b",
    "distance": r"\b(?:distance|length of (?:the )?route|total (?:length|mileage)|miles traveled)\b",
    "nutrient": r"\b(?:nutrition\w*|nutrient\w*|calories?|protein|vitamin\w*|carbohydrates?|dietary fiber|sodium|calcium|fat|iron intake|energy intake)\b",
    "extremum": r"minimi[sz]\w* (?:the )?(?:maximum|worst|largest)|maximi[sz]\w* (?:the )?(?:minimum|smallest)|minimax|maximin|epigraph",
}
PATTERNS = {k: re.compile(v) for k, v in RULES.items()}
GENERIC = {"cost", "distance"}
WORD = re.compile(r"[a-z]{3,}")
STOP = set(
    "the this for each all subject every are from that with and iff any per over where its must "
    "one not can two has have than sum forall set such but which into under only when nonnegative "
    "integer binary continuous following let variables values".split()
)


def clean(text: str) -> str:
    return re.sub(
        r"\s+",
        " ",
        re.sub(r"(?<=[a-z])[-‐‑–](?=[a-z])", " ", text.lower().replace("≤", "<=").replace("≥", ">=")),
    )


@lru_cache(maxsize=32768)
def tags(text: str) -> frozenset[str]:
    s = clean(text)
    found = {k for k, p in PATTERNS.items() if p.search(s)}
    if re.search(
        r"(?:assign|allocat|visit|each item|coverage).{0,120}=\s*1\b|=\s*1\b.{0,85}(?:assign|allocat|visit)",
        s,
    ) and not re.search(r"[<>]=\s*1", s):
        found.add("one_assignment")
    if re.search(
        r"\b(?:assignment|capacity|demand|flow) (?:activation|linkage)|\b(?:only if|when used|used capacity|if open)\b",
        s,
    ):
        found.add("activation")
    if "nonoverlap" in found:
        found.discard("at_most_one")
    if re.search(r"\b[Mm]_\{[^}]+\}\s*\*\s*\(\s*1\s*[-−]", text):
        found.add("big_m")
    found -= GENERIC
    return frozenset(found)


def terms(text: str) -> list[str]:
    return [w for w in WORD.findall(clean(text)) if w not in STOP]


def directions(text: str) -> frozenset[str]:
    s = clean(text).replace("==", "=")
    if re.search(r"<=|>=", s):
        return frozenset(re.findall(r"<=|>=", s))
    return frozenset({"="}) if re.search(r"(?<![<>!])=\s*(?:\d|[a-zA-Z])", s) else frozenset()


def domain_only(text: str) -> bool:
    s = clean(text)
    if re.search(r"∑|Σ|sum_|forbid|bound(?:ed)? by|impli|must equal|defined as|[+]\s*\w|\bif\b|separates", text, re.I):
        return False
    if re.search(r"(?<![<>])=|(?:<=|>=)\s*(?!\s|0\b|1\b)", s):
        return False
    return bool(
        re.search(
            r"^(?:variable )?domains?\b|\b(?:integrality|integers?|binary|nonnegative|non negative|continuous|nonnegativity)\b"
            r"|∈\s*(?:[ℤℝ]|[ZR](?![a-z])|\{0,\s*1\})|in \{0,\s*1\}",
            text,
            re.I,
        )
        and not tags(text) - {"makespan"}
    )
