"""AutoFormulator (ICML 2025, Astorga et al., `jumpynitro/AutoFormulator`) reproduction runner
on SenseCore Qwen3-8B.

Implements AutoFormulator's online Monte-Carlo Tree Search (MCTS) over the 5-stage hierarchical
mathematical-programming formulation space using verbatim upstream prompts (`prompts.py`):
  depth 1: `parameters`             (`INST_PARAMETERS`, full-dict mode/completeness selection)
  depth 2: `decision_variables`     (`INST_DV`, LLM conceptual grouping `INST_GROUP_DV` + `INST_RANK`)
  depth 3: `objective`              (`INST_OBJ`, Gurobi `setObjective` partial check + algebraic canonicalization + `INST_RANK`)
  depth 4: `equality_constraints`   (`INST_EQ_CONST`, Gurobi partial check + boundary index support + canonicalization + `INST_RANK`)
  depth 5: `inequality_constraints` (`INST_INEQ_CONST`, full Gurobi solve + canonicalization + `INST_RANK`)
with UCT selection (`r0` local ranking prior + `Q/N` terminal `INST_SCORE_FINAL` backpropagation,
`lambda_cte=0.5`, `w_exp=1.0`), distinct effective rollout accounting, and strictly blind top-1
terminal selection (`terminal_scores` primary, zero `ground_truth` access).

External CSV/JSON benchmarks (`OptiBench-Sep`, `OR-Bench`) use a safe, schema-validated JSON
parameter file (`af_params.json`, max 16 MB, zero `pickle` deserialization).
"""
from __future__ import annotations

import ast
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import io
import json
import keyword
import math
import os
from pathlib import Path
import re
import shutil
import time
import tokenize
import uuid

from .common import (
    HELPER_LAUNCHER,
    TMP_JOBS_ROOT,
    BaselineLLMClient,
    execute_script_isolated,
    extract_python_code_fence,
    has_public_inputs,
    run_isolated_python_subprocess,
    stage_public_inputs,
)

AF_SYSTEM = "You are an optimization modeling expert."
MAX_PARAM_JSON_BYTES = 16 * 1024 * 1024

_RESERVED_PARAM_NAMES = set(keyword.kwlist) | {
    "Model",
    "GRB",
    "quicksum",
    "np",
    "numpy",
    "math",
    "json",
    "os",
    "sys",
    "gpy_model",
    "all_const",
    "objective",
    "_AFVarDict",
    "_af_decode_obj",
    "_af_params",
    "_af_boundary_open",
    "sum",
    "min",
    "max",
    "len",
    "range",
    "abs",
    "round",
    "int",
    "float",
    "str",
    "list",
    "dict",
    "tuple",
    "set",
    "zip",
    "enumerate",
    "any",
    "all",
}

# Character-for-character verbatim prompts from jumpynitro/AutoFormulator/prompts.py
TEMPLATE_PROBLEM = \
"""
I have a problem in operational research:
  
------ 
###PROBLEM DESCRIPTION###
------

I have the following formalization:

formalization_dict = {
'parameters': {},
'decision_variables': {},
'objective': {},
'equality_constraints': {},
'inequality_constraints': {},
}
"""

INST_PARAMETERS = \
"You are an optimization modeling expert." \
" Complete formalization_dict based on the problem description," \
" you should complete the 'parameters' field, which consists of assigning constants to descriptive variable names."\
""" Only complete 'parameters' and nothing else. Follow these guidelines:

1. Your primary responsibility is to define all the parameters from the problem description that will later be used to define decision variables, the objective, and constraints (both equality and inequality).
2. You may include additional parameters in a format suitable for facilitating the subsequent tasks of defining decision variables, the objective function, and constraints.
3. For parameters that involve multiple indices (e.g., x[i] or x[i,j]), use the most appropriate data structure, such as lists, dictionaries, or dictionaries with tuple keys, to represent them.
4. For each parameter, include a clear, descriptive comment explaining its meaning.
5. Ensure that the parameter names (keys) are descriptive and intuitive.

Return only the python dictionary update (i.e.,  formalization_dict['parameters'] = ...) following the described requirements.
"""

INST_DV = \
"You are an optimization modeling expert."\
" Complete only the 'decision_variables' field within the 'formalization_dict' based on the provided problem description."\
""" Ensure the decision_variables comprehensively cover all essential elements to accurately model the optimization problem.

Each key-value pair in the dictionary must adhere to the following structure:

<key>: {
    'description': <description>,
    'type': <type>,
    'iteration_space': <space>
}

The structure should meet these requirements:
1. Each <key> represents a decision variable that will later be used to implement the objective, equality, and inequality constraints in a Python program.
2. Replace <key> with a symbolic name representing the decision variable. Ensure that each <key> represents a distinct decision variable with a unique symbolic name.
3. Replace <description> with a detailed explanation of the role of the decision variable in the optimization model.
4. Replace <type> with a string representing the Gurobi variable type (e.g., GRB.INTEGER), as this will be used to create the variable via Gurobi's addVar function.
5. If the decision variable is indexed, replace <space> with a string representing Python for-loop using list comprehension syntax to represent the index space. For this, assume direct access to these parameter variables (i.e., avoid using parameters[variables] syntax).
6. If the variable is not indexed, set <space> to None. 
7. If the variable is indexed, do not write the index in the symbol (do not put the index when writting <key>).
8. You are encouraged to create decision variables that are general. If two decision variables represent the same concept write them as on key, creating an appropriate iteration space.

Return only the Python dictionary update (i.e.,  formalization_dict['decision_variables'] = {...}) following the described requirements.
"""

INST_OBJ = \
"You are an optimization modeling expert."\
" Complete only the 'objective' field within the 'formalization_dict' based on the provided problem description." \
""" Do not complete any other fields. Follow these requirements:

1) Write the objective function mathematically using decision variables.
2) Preface the key-value pair with a Python comment explaining the rationale behind the objective. DO NOT make a commentary inside the mathematical description. 
3) Use parameter-defined variables instead of hard-coded values. Assume direct access to these parameter variables (i.e., avoid using parameters[variables] syntax).
4) The dictionary key must be 'min' or 'max', reflecting the nature of the objective (minimization or maximization).
5) The dictionary value must be a string representation of the objective function based on the problem description, written in valid Python syntax.

Return only the Python dictionary update (i.e.,  formalization_dict['objective'] = {"max": ...} or formalization_dict['objective'] = {"min": ...}) following the described requirements.
"""

INST_EQ_CONST = \
"You are an optimization modeling expert." \
" Complete the formalization_dict by filling in the equality_constraints field based on the problem description and the decision variables provided."\
" These constraints include border constraints, initialization, and equality constraints derived from the problem description."\
""" Do not complete the "inequality_constraints" field. Follow these requirements:

1. Descriptive constraints: Each key in the dictionary should represent a unique, clearly named constraint, with the value being a string that describes the corresponding mathematical equality using "==".
2. Parameter Variables: Use parameter-defined variables instead of hard-coded values. Assume direct access to these parameter variables (i.e., avoid using parameters[variables] syntax).
3. Indexed Variables: For indexed decision variables, indicate the index within brackets (e.g., x[i]).
4. Handling Multiple Constraints: For similar constraints that repeat across indices or variables, use Python for loops and list comprehensions for efficient representation.
5. String mathematical description: Note, the value (mathematical description) should be a single string. DO NOT use .join() or anything else. Even if it represents multiple constraints using a for loop.
6. No Inequality Constraints: Only define equality constraints. Inequality constraints will be handled separately by a subsequent expert. 
7. Comments: Include a Python comment before each key-value pair, explaining the rationale behind the constraint.

Return only the Python dictionary update (i.e.,  formalization_dict['equality_constraints'] = {...}) following these requirements.
Important: If the problem contains only inequality constraints and no equality constraints, return: formalization_dict['equality_constraints'] = {None: None}. This will signal the need to focus on inequality constraints in subsequent modeling steps.
"""

INST_INEQ_CONST = \
"You are an optimization modeling expert." \
" Complete the formalization_dict by adding the inequality_constraints field based on the problem description." \
""" Follow these requirements:

1. Descriptive constraints: Each key in the dictionary should represent a unique, clearly named constraint, with the value being a string that describes the corresponding mathematical inequality.
2. Parameter Variables: Use parameter-defined variables instead of hard-coded values. Assume direct access to these parameter variables (i.e., avoid using parameters[variables] syntax).
3. Indexed Variables: For indexed decision variables, indicate the index within brackets (e.g., x[i]).
4. Handling Multiple Constraints: For similar constraints that repeat across indices or variables, use Python for loops and list comprehensions for efficient representation.
5. String mathematical description: Note, the value (mathematical description) should be a single string without using join or anything else. Even if it represents multiple constraints using a for loop.
6. Inequality Constraints Only: Include only inequality constraints. Exclude any constraints already covered under equality_constraints.
7. Comments: Include a Python comment before each key-value pair, explaining the rationale behind the constraint.

Return only the Python dictionary update (i.e.,  formalization_dict['inequality_constraints'] = {...}) following these requirements.
Important: Think carefully of inequalities constraint that are not explicit in the problem description that should be considered. If after thinking you conclude the problem contains only equality constraints and no inequality constraints, return: formalization_dict['inequality_constraints'] = {None: None}.
"""

INST_RANK = \
"""
I have a problem in operational research:
  
------ 
###PROBLEM DESCRIPTION###
------

I have the following formalization:

formalization_dict = {
'parameters': {},
'decision_variables': {},
'objective': {},
'equality_constraints': {},
'inequality_constraints': {},
}

You are an expert in optimization modeling. Using the formalization_dict as your current progress, you are tasked with selecting the optimal #VARIABLE# from the provided options.

Please follow these steps:
1. Evaluate the Fit: Determine how well each potential #VARIABLE# reflects the mathematical description in the problem description.
2. Analyze Carefully: Assess each #VARIABLE based on its alignment with the problem description and mathematical formalization.
3. Rank the Options: Rank the variables from best to worst, prioritizing accuracy respect to the problem description.

Present your rankings in the following format:

###
rank = {
1: solution_1,
...,
n: solution_n}
###

Where:
- solution_1 represents the best #VARIABLE#.
- solution_n represents the least suitable #VARIABLE#.

Important: Think carefully STEP BY STEP about your ranking decision. Then conclude by listing the solutions in string format as structured above.

Here are the possible solutions:

solutions = {}
"""

INST_GROUP_DV = \
"""
I have a problem in operational research:
  
------ 
###PROBLEM DESCRIPTION###
------

I have the following formalization:

formalization_dict = {
'parameters': {},
'decision_variables': {},
'objective': {},
'equality_constraints': {},
'inequality_constraints': {},
}

-Objective:
As an expert in optimization modeling, your role is to evaluate multiple sets of decision variables provided for an operations research problem. You are responsible for determining if two or more sets of decision variables should be grouped together based on their equivalency from an optimization perspective.

-Task Breakdown:
Your grouping decision is critical for assisting a subsequent optimization expert, who will define the objective function, equality constraints, and inequality constraints for each group. To facilitate this process, follow these precise guidelines:

-Equivalency Criteria:
1. Same Objectives and Constraints: Two sets of decision variables should be group together if they result in the definition of the same objective function, equality constraints, and inequality constraints, even if the variable names differ.
2. Conceptual Equivalency: Variable sets should be group together if, despite having different variable names, they define the same underlying concepts that ultimately lead to identical objectives and constraints (both equality and inequality).
3. Non-Equivalency Conditions: Two sets of decision variables should not be grouped toguether if they lead to differences in any of the following: Objective function, Equality constraints, Inequality constraints.
4. Naming Convention Irrelevance: The names of the decision variables are irrelevant for grouping purposes. Only the functional impact of the variables on the objective function and constraints should be considered. If two sets of variables lead to the same results, group them together, even if the names differ.

By following these guidelines, you will help ensure that decision variable sets are clearly classified for the next expert in the process.

Please list your clusters as follows:

###
groups = {
1: group_1,
...,
n: group_n}
###

Where group_i is a python list containing the names (string) of all the set of decision variables that are equivalent. One set of decision variables can only belong to one group. The list should consider at least one element. 
Important: Think carefully STEP BY STEP about your grouping decision, then conclude your assessment using the structured format provided above.

Here are the current solutions:

solutions = {}
"""

INST_SCORE_FINAL = \
"""
I have a problem in operational research:
  
------ 
###PROBLEM DESCRIPTION###
------

You are provided with one potential solution to an operational research problem implemented in Python using Gurobipy:

possible_solution = {}

As an expert in optimization modeling, your task is to evaluate and rank these solutions. Please present your rankings in the following format:

###
score = {
"possible_solution": THIS_SCORE}
###

THIS_SCORE represents a score ranging from 1 to 100, where 100 indicates a perfect solution. To determine the score, evaluate the solution based on the following criteria:

1- Constraint Satisfaction: Evaluate how effectively the solution satisfies all constraints specified in the problem description.
2- Decision Variable Definition: Assess the appropriateness of the decision variables selected, considering their relevance to modeling the optimization problem.
3- Objective Alignment: Determine how closely the solution aligns with the stated objectives of the problem.

Once you have evaluated the solution, conclude your assessment using the structured format provided above.

"""

# Separate documented adaptation prompt used ONLY when external CSV/JSON input files exist on disk
INST_PARAMETERS_EXTERNAL = """You are an optimization modeling expert. Complete `formalization_dict['parameters']` for the problem description above by writing a standalone Python 3 script that reads all declared CSV/JSON input files from the current working directory (do NOT hardcode preview rows; read complete files from disk) and builds a dictionary `params` mapping descriptive Python identifier names (do NOT use Python keywords or Gurobi names like `Model`, `GRB`, `quicksum`, `sum`, `min`, `max`) to pure Python data values (ints, floats, strings, lists, or dicts; if you use tuple keys in a dict, either use nested dicts/lists or encode tuple-keyed dicts via the helper `_encode_json(params)` below).

At the end of your script, save `params` as `af_params.json`:
```python
import json

def _encode_json(obj):
    if isinstance(obj, dict):
        if any(isinstance(k, tuple) for k in obj):
            return {"__tuple_dict__": [[_encode_json(list(k)) if isinstance(k, tuple) else _encode_json(k), _encode_json(v)] for k, v in obj.items()]}
        return {str(k): _encode_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_encode_json(x) for x in obj]
    if hasattr(obj, "tolist"):
        return _encode_json(obj.tolist())
    return obj

# ... read all required CSV/JSON files and build params = {...} ...
with open("af_params.json", "w", encoding="utf-8") as f:
    json.dump(_encode_json(params), f, allow_nan=False)
```
Return ONLY one ```python ... ``` block."""

DICT_STR = {
    1: "parameters",
    2: "decision_variables",
    3: "objective",
    4: "equality_constraints",
    5: "inequality_constraints",
}
DICT_PROMPT = {
    1: INST_PARAMETERS,
    2: INST_DV,
    3: INST_OBJ,
    4: INST_EQ_CONST,
    5: INST_INEQ_CONST,
}
ALL_STEPS_ORDER = (
    "parameters",
    "decision_variables",
    "objective",
    "equality_constraints",
    "inequality_constraints",
)
EXECUTABLE_STEPS = {"objective", "equality_constraints", "inequality_constraints"}


def _is_none_sentinel(d) -> bool:
    if not isinstance(d, dict) or len(d) != 1:
        return False
    k, v = next(iter(d.items()))
    return (k is None and v is None) or (k == "None" and v in (None, "None"))


def _decode_af_json_tree(obj, depth: int = 0):
    if depth > 12:
        raise ValueError("Parameter nesting too deep")
    if isinstance(obj, dict):
        if set(obj.keys()) == {"__tuple_dict__"} and isinstance(obj["__tuple_dict__"], list):
            out = {}
            for pair in obj["__tuple_dict__"]:
                if not isinstance(pair, list) or len(pair) != 2:
                    raise ValueError("Invalid __tuple_dict__ entry")
                raw_k, raw_v = pair
                dec_k = _decode_af_json_tree(raw_k, depth + 1)
                if isinstance(dec_k, list):
                    dec_k = tuple(dec_k)
                out[dec_k] = _decode_af_json_tree(raw_v, depth + 1)
            return out
        out_d = {}
        for k, v in obj.items():
            ks = str(k)
            if isinstance(k, str) and re.fullmatch(r"-?\d+", ks):
                # Preserve string key as-is unless top-level dict
                pass
            out_d[k] = _decode_af_json_tree(v, depth + 1)
        return out_d
    if isinstance(obj, list):
        return [_decode_af_json_tree(x, depth + 1) for x in obj]
    if isinstance(obj, float) and not math.isfinite(obj):
        raise ValueError("Non-finite float in parameter JSON")
    return obj


def _summarize_param_value(val, max_items: int = 8) -> str:
    if isinstance(val, (int, float, bool)) or val is None:
        return repr(val)
    if isinstance(val, str):
        return repr(val if len(val) <= 80 else val[:77] + "...")
    if isinstance(val, (list, tuple)):
        if len(val) <= max_items and len(repr(val)) <= 220:
            return repr(val)
        head = ", ".join(_summarize_param_value(x, 4) for x in val[:3])
        return f"[{head}, ... (len={len(val)})]"
    if isinstance(val, dict):
        if len(val) <= max_items and len(repr(val)) <= 240:
            return repr(val)
        items = list(val.items())[:3]
        head = ", ".join(f"{repr(k)}: {_summarize_param_value(v, 3)}" for k, v in items)
        return f"{{{head}, ... (len={len(val)})}}"
    return repr(val)[:120]


def _format_params_for_prompt(params_dict: dict, is_external: bool) -> str:
    if not is_external:
        raw = repr(params_dict)
        if len(raw) <= 6000:
            return raw
    lines = ["{"]
    for k, v in params_dict.items():
        lines.append(f"    {repr(k)}: {_summarize_param_value(v)},")
    lines.append("}")
    return "\n".join(lines)


def _render_formalization_block(form_str: dict[str, str]) -> str:
    lines = ["formalization_dict = {"]
    for st in ALL_STEPS_ORDER:
        val_txt = form_str.get(st, "{}")
        lines.append(f"'{st}': {val_txt},")
    lines.append("}")
    return "\n".join(lines)


def _render_template_with_form(template_str: str, problem_str: str, form_str: dict[str, str], extra_subs: dict[str, str] | None = None) -> str:
    """Single-pass safe prompt renderer preventing placeholder re-substitution bugs (fixes M01)."""
    empty_block = (
        "formalization_dict = {\n"
        "'parameters': {},\n"
        "'decision_variables': {},\n"
        "'objective': {},\n"
        "'equality_constraints': {},\n"
        "'inequality_constraints': {},\n"
        "}"
    )
    rendered_form = _render_formalization_block(form_str)
    subs = {
        "###PROBLEM DESCRIPTION###": problem_str,
        empty_block: rendered_form,
    }
    if extra_subs:
        subs.update(extra_subs)
    pattern = re.compile("|".join(re.escape(k) for k in sorted(subs.keys(), key=len, reverse=True)))
    return pattern.sub(lambda m: subs[m.group(0)], template_str)


def _strip_comments_tokenize(code_str: str) -> str:
    """Remove Python `#` comments safely via `tokenize` without touching `#` inside string literals (fixes M02)."""
    try:
        out_tokens = []
        tok_gen = tokenize.generate_tokens(io.StringIO(code_str).readline)
        for tok_type, tok_str, start, end, line in tok_gen:
            if tok_type == tokenize.COMMENT:
                continue
            out_tokens.append((tok_type, tok_str, start, end, line))
        return tokenize.untokenize(out_tokens)
    except Exception:
        return code_str


def _quote_bare_grb_tokens(src: str) -> str:
    return re.sub(
        r"(?<![A-Za-z0-9_'\"])(-?\s*GRB\.(?:CONTINUOUS|INTEGER|BINARY|INFINITY))(?![A-Za-z0-9_'\"])",
        lambda m: repr(re.sub(r"\s+", "", m.group(1))),
        src,
    )


def _extract_dict_block(s: str, step: str) -> str:
    """Extract dictionary assigned to `formalization_dict['<step>']` using AST/tokenize, rejecting wrong-stage assignments (fixes H11, M02)."""
    if not s:
        return ""
    cleaned = extract_python_code_fence(s) if "```" in s else s
    patched = _quote_bare_grb_tokens(cleaned)
    no_comm = _strip_comments_tokenize(patched)

    # 1. Try full AST parse to locate exact `formalization_dict[step] = {...}`
    try:
        tree = ast.parse(no_comm)
        matched_rhs: list[str] = []
        wrong_stage_seen = False
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for tgt in node.targets:
                    if (
                        isinstance(tgt, ast.Subscript)
                        and isinstance(tgt.value, ast.Name)
                        and tgt.value.id == "formalization_dict"
                    ):
                        sl = tgt.slice
                        key_val = sl.value if isinstance(sl, ast.Constant) else None
                        if key_val == step:
                            seg = ast.get_source_segment(no_comm, node.value) or ast.unparse(node.value)
                            matched_rhs.append(seg.strip())
                        elif isinstance(key_val, str) and key_val in ALL_STEPS_ORDER:
                            wrong_stage_seen = True
            elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Dict):
                seg = ast.get_source_segment(no_comm, node.value) or ast.unparse(node.value)
                matched_rhs.append(seg.strip())
        if matched_rhs:
            return matched_rhs[-1]
        if wrong_stage_seen:
            return ""
    except Exception:
        pass

    # 2. If another stage is explicitly assigned and target stage is absent, reject (fixes H11)
    exact_pat = rf"formalization_dict\[\s*['\"]{re.escape(step)}['\"]\s*\]\s*=\s*\{{"
    any_stage_pat = r"formalization_dict\[\s*['\"]([A-Za-z_]+)['\"]\s*\]\s*="
    stage_hits = re.findall(any_stage_pat, no_comm)
    if stage_hits and step not in stage_hits:
        return ""

    last_block = ""
    for m in re.finditer(exact_pat, no_comm):
        start = m.end() - 1
        depth = 0
        in_str: str | None = None
        esc = False
        for pos in range(start, len(no_comm)):
            ch = no_comm[pos]
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == in_str:
                    in_str = None
                continue
            if ch in ("'", '"'):
                in_str = ch
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    last_block = no_comm[start : pos + 1]
                    break
    if last_block:
        return last_block.strip()

    if not stage_hits:
        first = no_comm.find("{")
        last = no_comm.rfind("}")
        if first != -1 and last > first:
            return no_comm[first : last + 1].strip()
    return ""


def _bounded_range(*args) -> list[int]:
    r = range(*args)
    if len(r) > 200_000:
        raise ValueError("Range exceeds 200000 limit")
    return list(r)


def _safe_eval_dict(dict_str: str, step: str, params_env: dict | None = None) -> dict:
    if not dict_str or len(dict_str) > 200_000:
        return {}
    patched = _strip_comments_tokenize(_quote_bare_grb_tokens(dict_str))
    try:
        obj = ast.literal_eval(patched)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass

    # Bounded arithmetic/container evaluation for parameters step (fixes H14)
    if step == "parameters":
        safe_builtins = {
            "range": _bounded_range,
            "len": len,
            "min": min,
            "max": max,
            "sum": sum,
            "abs": abs,
            "round": round,
            "int": int,
            "float": float,
            "str": str,
            "list": list,
            "dict": dict,
            "tuple": tuple,
            "set": set,
            "zip": lambda *a: list(zip(*a)),
            "enumerate": lambda *a: list(enumerate(*a)),
            "True": True,
            "False": False,
            "None": None,
        }
        try:
            tree = ast.parse(patched, mode="eval")
            node_count = 0
            for node in ast.walk(tree):
                node_count += 1
                if node_count > 10_000:
                    return {}
                if isinstance(node, (ast.Import, ast.ImportFrom, ast.Attribute, ast.Lambda)):
                    return {}
                if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
                    if isinstance(node.right, ast.Constant) and isinstance(node.right.value, (int, float)) and abs(node.right.value) > 64:
                        return {}
                if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
                    for side in (node.left, node.right):
                        if isinstance(side, ast.Constant) and isinstance(side.value, int) and abs(side.value) > 200_000:
                            return {}
                if isinstance(node, ast.Call):
                    if not isinstance(node.func, ast.Name) or node.func.id not in safe_builtins:
                        return {}
            val = eval(compile(tree, "<af_params>", "eval"), {"__builtins__": safe_builtins}, dict(params_env or {}))
            if isinstance(val, dict):
                return val
        except Exception:
            return {}
    return {}


def _parse_bound_expr(val) -> str | None:
    if val is None:
        return None
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        if math.isinf(val):
            return "-GRB.INFINITY" if val < 0 else "GRB.INFINITY"
        if math.isfinite(val):
            return repr(val)
        return None
    if isinstance(val, str):
        s = val.strip()
        if s in ("", "None", "null"):
            return None
        if s in ("-GRB.INFINITY", "-inf", "-float('inf')", 'float("-inf")'):
            return "-GRB.INFINITY"
        if s in ("GRB.INFINITY", "inf", "+inf", "float('inf')", 'float("inf")'):
            return "GRB.INFINITY"
        try:
            num = float(s)
            if math.isinf(num):
                return "-GRB.INFINITY" if num < 0 else "GRB.INFINITY"
            if math.isfinite(num):
                return repr(num)
        except ValueError:
            pass
    return None


def _parse_and_validate_constraint_expr(expr_raw: str, step: str) -> list[str]:
    """Parse a constraint string as Python AST, validate outer comparison operators independently
    of inner generator filters or keyword args, and emit valid `gpy_model.addConstr(...)` list
    expressions (fixes H07 and H08).
    """
    s = re.sub(r'parameters\[[\'"](.*?)[\'"]\]', r"\1", expr_raw.strip())
    s = _strip_comments_tokenize(s).strip()
    if not s:
        return []

    parsed_node = None
    # Try parsing directly (handles Compare, ListComp `[c for ...]`, GeneratorExp `(c for ...)`)
    try:
        t0 = ast.parse(s, mode="eval").body
        if isinstance(t0, (ast.Compare, ast.ListComp, ast.GeneratorExp)):
            parsed_node = t0
    except SyntaxError:
        parsed_node = None

    # If unbracketed comprehension `lhs == rhs for i in I if ...` or single `=` outside `==`:
    if parsed_node is None:
        try:
            t1 = ast.parse(f"[{s}]", mode="eval").body
            if isinstance(t1, ast.ListComp):
                parsed_node = t1
        except SyntaxError:
            # Check if top-level single `=` was used for equality constraint (e.g. `x[i] = 1 for i in I`)
            if step == "equality_constraints":
                # Only patch single `=` outside parentheses/brackets by tokenizing
                try:
                    toks = list(tokenize.generate_tokens(io.StringIO(s).readline))
                    paren_depth = 0
                    rebuilt = []
                    changed = False
                    for tt, ts, st_p, en_p, ln in toks:
                        if tt == tokenize.OP and ts in ("(", "[", "{"):
                            paren_depth += 1
                        elif tt == tokenize.OP and ts in (")", "]", "}"):
                            paren_depth = max(0, paren_depth - 1)
                        elif tt == tokenize.OP and ts == "=" and paren_depth == 0:
                            ts = "=="
                            changed = True
                        rebuilt.append((tt, ts))
                    if changed:
                        s_eq = tokenize.untokenize(rebuilt).strip()
                        t2 = ast.parse(f"[{s_eq}]", mode="eval").body
                        if isinstance(t2, ast.ListComp):
                            parsed_node = t2
                except Exception:
                    parsed_node = None

    if parsed_node is None:
        return []

    if isinstance(parsed_node, (ast.ListComp, ast.GeneratorExp)):
        comp_elt = parsed_node.elt
        generators = parsed_node.generators
    elif isinstance(parsed_node, ast.Compare):
        comp_elt = parsed_node
        generators = []
    else:
        return []

    if not isinstance(comp_elt, ast.Compare) or not comp_elt.ops or len(comp_elt.ops) != len(comp_elt.comparators):
        return []

    gen_suffix = ""
    if generators:
        clauses = []
        for g in generators:
            c = f"for {ast.unparse(g.target)} in ({ast.unparse(g.iter)})"
            for if_n in g.ifs:
                c += f" if ({ast.unparse(if_n)})"
            clauses.append(c)
        gen_suffix = " " + " ".join(clauses)

    atomic_constrs: list[str] = []
    operands = [comp_elt.left, *comp_elt.comparators]
    for op_node, lhs_node, rhs_node in zip(comp_elt.ops, operands[:-1], operands[1:]):
        lhs_s = f"({ast.unparse(lhs_node)})"
        rhs_s = f"({ast.unparse(rhs_node)})"
        if step == "equality_constraints":
            if not isinstance(op_node, ast.Eq):
                return []
            cmp_s = f"{lhs_s} == {rhs_s}"
        else:
            if isinstance(op_node, ast.LtE):
                cmp_s = f"{lhs_s} <= {rhs_s}"
            elif isinstance(op_node, ast.GtE):
                cmp_s = f"{lhs_s} >= {rhs_s}"
            elif isinstance(op_node, ast.Lt):
                cmp_s = f"{lhs_s} + 1e-5 <= {rhs_s}"
            elif isinstance(op_node, ast.Gt):
                cmp_s = f"{lhs_s} >= {rhs_s} + 1e-5"
            else:
                return []
        atomic_constrs.append((cmp_s + gen_suffix).strip())
    return atomic_constrs


def _clean_step_dict(raw_dict: dict, step: str) -> dict:
    if not isinstance(raw_dict, dict) or not raw_dict:
        return {}
    if _is_none_sentinel(raw_dict):
        if step in ("equality_constraints", "inequality_constraints"):
            return {None: None}
        return {}

    if step == "parameters":
        clean_p = {}
        for k, v in raw_dict.items():
            ks = str(k).strip()
            if not ks.isidentifier() or ks in _RESERVED_PARAM_NAMES:
                continue
            clean_p[ks] = v
        return clean_p

    if step == "decision_variables":
        out = {}
        for k, v in raw_dict.items():
            if not isinstance(v, dict):
                continue
            raw_k = str(k).strip()
            vname = re.sub(r"\[.*?\]", "", raw_k).strip()
            if not vname or not vname.isidentifier() or vname in _RESERVED_PARAM_NAMES or vname in out:
                return {}
            vt_raw = str(v.get("type") or "").upper()
            if "BIN" in vt_raw:
                vt = "GRB.BINARY"
            elif "INT" in vt_raw:
                vt = "GRB.INTEGER"
            elif "CONT" in vt_raw:
                vt = "GRB.CONTINUOUS"
            else:
                return {}
            sp = v.get("iteration_space")
            if isinstance(sp, str):
                sp = re.sub(r'parameters\[[\'"](.*?)[\'"]\]', r"\1", sp).strip()
                if sp in ("None", "null", ""):
                    sp = None
                else:
                    try:
                        ast.parse(sp, mode="eval")
                    except SyntaxError:
                        return {}
            elif isinstance(sp, (list, tuple)):
                sp = repr(list(sp))
            elif sp is not None:
                return {}
            entry = {
                "description": str(v.get("description") or vname),
                "type": vt,
                "iteration_space": sp,
            }
            lb_expr = _parse_bound_expr(v.get("lb", v.get("lower_bound")))
            ub_expr = _parse_bound_expr(v.get("ub", v.get("upper_bound")))
            if lb_expr is not None:
                entry["lb"] = lb_expr
            if ub_expr is not None:
                entry["ub"] = ub_expr
            out[vname] = entry
        return out

    if step == "objective":
        if len(raw_dict) != 1:
            return {}
        raw_k, raw_v = next(iter(raw_dict.items()))
        ks = str(raw_k).strip().lower()
        if ks not in ("min", "max") or not isinstance(raw_v, str):
            return {}
        expr = _strip_comments_tokenize(re.sub(r'parameters\[[\'"](.*?)[\'"]\]', r"\1", raw_v)).strip()
        expr_clean = " ".join(ln.strip() for ln in expr.splitlines() if ln.strip())
        if not expr_clean:
            return {}
        try:
            ast.parse(expr_clean, mode="eval")
        except SyntaxError:
            return {}
        return {ks: expr_clean}

    if step in ("equality_constraints", "inequality_constraints"):
        out = {}
        for k, v in raw_dict.items():
            if k is None or not isinstance(v, str) or not v.strip():
                return {}
            compiled_list = _parse_and_validate_constraint_expr(v, step)
            if not compiled_list:
                return {}
            if len(compiled_list) == 1:
                out[str(k)] = compiled_list[0]
            else:
                for sub_i, sub_c in enumerate(compiled_list):
                    out[f"{k}_part{sub_i}"] = sub_c
        return out

    return {}


def parse_step_response(text: str, step: str, params_env: dict | None = None) -> tuple[str, dict]:
    block = _extract_dict_block(text, step)
    raw = _safe_eval_dict(block, step, params_env=params_env)
    cleaned = _clean_step_dict(raw, step)
    if not cleaned:
        return "", {}
    # Render prompt string directly from validated dictionary so prompts and executed code never diverge (fixes M03)
    rendered_str = repr(cleaned)
    return rendered_str, cleaned


def _build_var_declaration(var_name: str, vinfo: dict) -> str:
    """Emit Gurobi variable creation preserving full validated iteration_space semantics and boundary support (fixes H06, H09, H10)."""
    vtype = vinfo["type"]
    iter_space = vinfo.get("iteration_space")
    extra_args = [f"vtype={vtype}"]
    if vinfo.get("lb") is not None:
        extra_args.append(f"lb={vinfo['lb']}")
    if vinfo.get("ub") is not None:
        extra_args.append(f"ub={vinfo['ub']}")
    arg_str = ", ".join(extra_args)

    if not iter_space:
        return f"{var_name} = gpy_model.addVar({arg_str}, name={var_name!r})"

    lb_val = vinfo.get("lb", "0.0")
    ub_val = vinfo.get("ub", "GRB.INFINITY")
    return (
        f"_keys_{var_name} = list({iter_space})\n"
        f"{var_name} = _AFVarDict(({{_k: gpy_model.addVar({arg_str}, name=f'{var_name}[{{_k}}]') for _k in _keys_{var_name}}}), "
        f"gpy_model, {var_name!r}, {vtype}, {lb_val}, {ub_val})"
    )


def _split_compiled_constraint(cstr: str) -> tuple[str, str]:
    node = ast.parse(f"[{cstr}]", mode="eval").body
    if isinstance(node, ast.List) and len(node.elts) == 1:
        return ast.unparse(node.elts[0]), ""
    if isinstance(node, ast.ListComp):
        cmp_src = ast.unparse(node.elt)
        clauses = []
        for g in node.generators:
            c = f"for {ast.unparse(g.target)} in ({ast.unparse(g.iter)})"
            for if_n in g.ifs:
                c += f" if ({ast.unparse(if_n)})"
            clauses.append(c)
        return cmp_src, " ".join(clauses)
    raise ValueError(f"Unexpected compiled constraint AST: {cstr}")


def create_gurobi_code_from_formalization(
    form_eval: dict,
    *,
    variables_included: str = "inequality_constraints",
    use_external_json: bool = False,
) -> str:
    lines = [
        "import json",
        "import math",
        "import numpy as np",
        "from gurobipy import Model, GRB, quicksum",
        "",
        "_af_boundary_open = False",
        "class _AFVarDict(dict):",
        "    def __init__(self, init_map, model, name, vtype, lb, ub):",
        "        super().__init__(init_map)",
        "        self._m = model",
        "        self._n = name",
        "        self._vt = vtype",
        "        self._lb = lb",
        "        self._ub = ub",
        "    def __missing__(self, key):",
        "        if _af_boundary_open:",
        "            v = self._m.addVar(vtype=self._vt, lb=self._lb, ub=self._ub, name=f'{self._n}[{key}]')",
        "            self[key] = v",
        "            return v",
        "        raise KeyError(key)",
        "",
        "def _af_decode_obj(obj):",
        "    if isinstance(obj, dict):",
        "        if set(obj.keys()) == {'__tuple_dict__'}:",
        "            return {(tuple(_af_decode_obj(k)) if isinstance(k, list) else _af_decode_obj(k)): _af_decode_obj(v) for k, v in obj['__tuple_dict__']}",
        "        return {k: _af_decode_obj(v) for k, v in obj.items()}",
        "    if isinstance(obj, list):",
        "        return [_af_decode_obj(x) for x in obj]",
        "    return obj",
        "",
        'gpy_model = Model("AutoFormulator")',
        "gpy_model.Params.OutputFlag = 0",
        "gpy_model.Params.Threads = 1",
        "gpy_model.Params.MIPGap = 0.0",
        "",
        "# Parameters",
    ]
    if use_external_json:
        lines.extend([
            'with open("af_params.json", "r", encoding="utf-8") as _pf:',
            "    _af_params = _af_decode_obj(json.load(_pf))",
            "for _pk, _pv in _af_params.items():",
            "    if isinstance(_pk, str) and _pk.isidentifier():",
            "        globals()[_pk] = _pv",
        ])
    else:
        for pk, pv in (form_eval.get("parameters") or {}).items():
            if isinstance(pk, str) and pk.isidentifier() and pk not in _RESERVED_PARAM_NAMES:
                lines.append(f"{pk} = {repr(pv)}")

    if variables_included == "parameters":
        return "\n".join(lines) + "\n"

    lines.append("\n# Decision Variables")
    for vk, vinfo in (form_eval.get("decision_variables") or {}).items():
        lines.append(_build_var_declaration(vk, vinfo))

    if variables_included == "decision_variables":
        lines.append("gpy_model.update()")
        return "\n".join(lines) + "\n"

    obj_dict = form_eval.get("objective") or {}
    if len(obj_dict) != 1 or next(iter(obj_dict.keys())) not in ("min", "max"):
        raise ValueError("Missing or invalid objective dictionary")
    sense_key, obj_expr = next(iter(obj_dict.items()))
    grb_sense = "GRB.MINIMIZE" if sense_key == "min" else "GRB.MAXIMIZE"

    if variables_included == "objective":
        lines.append(f"\nobjective = {obj_expr}")
        lines.append(f"gpy_model.setObjective(objective, {grb_sense})")
        lines.append("gpy_model.update()")
        return "\n".join(lines) + "\n"

    lines.append("\n# Equality Constraints (border/initialization index extension open)")
    lines.append("_af_boundary_open = True")
    lines.append("all_const = []")
    eq_dict = form_eval.get("equality_constraints") or {}
    if not _is_none_sentinel(eq_dict):
        for idx_c, (cname, cstr) in enumerate(eq_dict.items()):
            main_c, for_c = _split_compiled_constraint(cstr)
            safe_cn = f"eq_{idx_c}_" + re.sub(r"[^A-Za-z0-9_]", "_", str(cname))[:32]
            if not for_c:
                lines.append(f"all_const += [gpy_model.addConstr({main_c}, name={safe_cn!r})]")
            else:
                lines.append(f"all_const += [gpy_model.addConstr({main_c}, name=f'{safe_cn}_{{_ci}}') for _ci, _ in enumerate([0 {for_c}])]"
                             if False else f"all_const += [gpy_model.addConstr({main_c}, name={safe_cn!r}) {for_c}]")
    lines.append("_af_boundary_open = False")

    if variables_included == "equality_constraints":
        lines.append("gpy_model.update()")
        return "\n".join(lines) + "\n"

    lines.append("\n# Inequality Constraints")
    ineq_dict = form_eval.get("inequality_constraints") or {}
    if not _is_none_sentinel(ineq_dict):
        for idx_c, (cname, cstr) in enumerate(ineq_dict.items()):
            main_c, for_c = _split_compiled_constraint(cstr)
            safe_cn = f"ineq_{idx_c}_" + re.sub(r"[^A-Za-z0-9_]", "_", str(cname))[:32]
            if not for_c:
                lines.append(f"all_const += [gpy_model.addConstr({main_c}, name={safe_cn!r})]")
            else:
                lines.append(f"all_const += [gpy_model.addConstr({main_c}, name={safe_cn!r}) {for_c}]")

    lines.extend([
        "",
        f"objective = {obj_expr}",
        f"gpy_model.setObjective(objective, {grb_sense})",
        "gpy_model.optimize()",
        "if gpy_model.Status == GRB.INF_OR_UNBD:",
        "    gpy_model.Params.DualReductions = 0",
        "    gpy_model.optimize()",
        "if gpy_model.Status == GRB.OPTIMAL:",
        '    print(f"FINAL_OBJECTIVE: {gpy_model.ObjVal:.12g}")',
        "elif gpy_model.Status == GRB.INFEASIBLE:",
        '    print("FINAL_STATUS: INFEASIBLE")',
        "else:",
        '    print(f"FINAL_STATUS_CODE: {int(gpy_model.Status)}")',
    ])
    return "\n".join(lines) + "\n"


def _freeze_typed(o):
    if isinstance(o, bool):
        return ("bool", o)
    if isinstance(o, int):
        return ("int", o)
    if isinstance(o, float):
        return ("float", o)
    if isinstance(o, str):
        return ("str", o)
    if o is None:
        return ("none", None)
    if isinstance(o, tuple):
        return ("tuple", tuple(_freeze_typed(x) for x in o))
    if isinstance(o, list):
        return ("list", tuple(_freeze_typed(x) for x in o))
    if isinstance(o, dict):
        return ("dict", tuple(sorted((_freeze_typed(k), _freeze_typed(v)) for k, v in o.items())))
    return ("repr", repr(o))


def _canonical_ast_expr(expr_str: str) -> str:
    """AST-level + linear-polynomial canonicalizer preserving string literals (`x['A B']` != `x['AB']`)
    while collapsing algebraic equivalents (`2*x` == `x + x`, `x + y <= 5` == `2*x + 2*y <= 10`) (fixes H04).
    """
    try:
        node = ast.parse(expr_str, mode="eval").body
    except SyntaxError:
        return expr_str.strip()

    def _lin_terms(n: ast.AST) -> dict[str, float] | None:
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
            v = float(n.value)
            return {"__const__": v} if v != 0.0 else {}
        if isinstance(n, (ast.Name, ast.Subscript)):
            key = ast.dump(n, include_attributes=False)
            return {key: 1.0}
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.UAdd):
            return _lin_terms(n.operand)
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            sub = _lin_terms(n.operand)
            return {k: -v for k, v in sub.items()} if sub is not None else None
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub)):
            lt = _lin_terms(n.left)
            rt = _lin_terms(n.right)
            if lt is None or rt is None:
                return None
            sgn = 1.0 if isinstance(n.op, ast.Add) else -1.0
            merged = dict(lt)
            for k, v in rt.items():
                nv = merged.get(k, 0.0) + sgn * v
                if abs(nv) < 1e-12:
                    merged.pop(k, None)
                else:
                    merged[k] = nv
            return merged
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mult):
            lt = _lin_terms(n.left)
            rt = _lin_terms(n.right)
            if lt is not None and set(lt.keys()) <= {"__const__"} and rt is not None:
                c = lt.get("__const__", 0.0)
                return {} if abs(c) < 1e-12 else {k: c * v for k, v in rt.items()}
            if rt is not None and set(rt.keys()) <= {"__const__"} and lt is not None:
                c = rt.get("__const__", 0.0)
                return {} if abs(c) < 1e-12 else {k: c * v for k, v in lt.items()}
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div):
            lt = _lin_terms(n.left)
            rt = _lin_terms(n.right)
            if lt is not None and rt is not None and set(rt.keys()) == {"__const__"}:
                c = rt["__const__"]
                if abs(c) > 1e-12:
                    return {k: v / c for k, v in lt.items()}
        return None

    if isinstance(node, ast.Compare) and len(node.ops) == 1 and len(node.comparators) == 1:
        lt = _lin_terms(node.left)
        rt = _lin_terms(node.comparators[0])
        op = node.ops[0]
        if lt is not None and rt is not None and isinstance(op, (ast.Eq, ast.LtE, ast.GtE)):
            # Normalize to `diff == 0` or `diff <= 0` divided by L2 norm of non-constant terms
            diff = dict(lt)
            for k, v in rt.items():
                nv = diff.get(k, 0.0) - v
                if abs(nv) < 1e-12:
                    diff.pop(k, None)
                else:
                    diff[k] = nv
            if isinstance(op, ast.GtE):
                diff = {k: -v for k, v in diff.items()}
                op_tag = "<="
            elif isinstance(op, ast.LtE):
                op_tag = "<="
            else:
                op_tag = "=="
            var_keys = sorted(k for k in diff if k != "__const__")
            if var_keys:
                scale = math.sqrt(sum(diff[k] ** 2 for k in var_keys))
                if op_tag == "==" and diff[var_keys[0]] < 0:
                    scale = -scale
                norm_items = tuple((k, round(diff.get(k, 0.0) / scale, 8)) for k in [*var_keys, "__const__"] if k in diff)
                return f"LINCMP({op_tag},{norm_items!r})"

    lin = _lin_terms(node)
    if lin is not None:
        items = tuple((k, round(lin[k], 8)) for k in sorted(lin.keys()))
        return f"LINEXPR({items!r})"

    return ast.dump(node, include_attributes=False)


def _canonical_constraint_str(cstr: str) -> str:
    try:
        main_c, for_c = _split_compiled_constraint(cstr)
        for_dump = ""
        if for_c:
            lc = ast.parse(f"[0 {for_c}]", mode="eval").body
            assert isinstance(lc, ast.ListComp)
            for_dump = "|".join(ast.dump(g, include_attributes=False) for g in lc.generators)
        return f"{_canonical_ast_expr(main_c)}@@{for_dump}"
    except Exception:
        return cstr


def _canonical_step_signature(step: str, step_dict: dict) -> tuple:
    if _is_none_sentinel(step_dict):
        return (step.upper(), "NONE")
    if step == "parameters":
        # Preserve parameter keys and exact value types (fixes H05)
        return ("PARAMS", _freeze_typed(step_dict))
    if step == "decision_variables":
        sigs = sorted(
            (
                v.get("type", ""),
                v.get("lb"),
                v.get("ub"),
                _canonical_ast_expr(v["iteration_space"]) if v.get("iteration_space") else "SCALAR",
            )
            for v in step_dict.values()
        )
        return ("DV", tuple(sigs))
    if step == "objective":
        k, v = next(iter(step_dict.items()))
        return ("OBJ", k, _canonical_ast_expr(str(v)))
    exprs = sorted(_canonical_constraint_str(str(v)) for v in step_dict.values())
    return (step.upper(), tuple(exprs))


def _extract_rank_scores(texts: list[str], num_objs: int, step: str) -> list[float]:
    """Validate complete ranking permutations before updating scores; return uniform 0.5 prior if no valid vote parses (fixes H16)."""
    if num_objs <= 1:
        return [1.0] * num_objs
    expected_names = {f"{step}_{i}" for i in range(num_objs)}
    expected_ranks = set(range(1, num_objs + 1))
    # Sort tokens descending by length so `objective_10` is replaced before `objective_1`
    tokens_desc = sorted(expected_names, key=len, reverse=True)

    points = {name: 0.0 for name in expected_names}
    valid_votes = 0
    for txt in texts:
        t = txt or ""
        for tok in tokens_desc:
            t = re.sub(rf"""['"]?{re.escape(tok)}(?![0-9])['"]?""", f"'{tok}'", t)
        matches = list(re.finditer(r"(?i)rank\s*=\s*(\{[\s\S]*?\})", t))
        if not matches:
            continue
        try:
            d = ast.literal_eval(matches[-1].group(1))
            if not isinstance(d, dict):
                continue
            parsed_vote: dict[int, str] = {}
            for r_pos, sol_name in d.items():
                if isinstance(r_pos, bool):
                    raise ValueError("Bool rank key")
                r_int = int(r_pos)
                sname = str(sol_name).strip()
                parsed_vote[r_int] = sname
            if set(parsed_vote.keys()) != expected_ranks or set(parsed_vote.values()) != expected_names:
                continue
            for r_int, sname in parsed_vote.items():
                points[sname] += float(num_objs - r_int + 1)
            valid_votes += 1
        except Exception:
            continue

    if valid_votes == 0:
        return [0.5] * num_objs

    unique_pts = sorted({points[f"{step}_{i}"] for i in range(num_objs)}, reverse=True)
    if len(unique_pts) == 1:
        return [0.5] * num_objs
    # Map strictly to (0, 1), assigning identical scores to tied candidates
    grid = [float(k) / float(num_objs + 1) for k in range(num_objs, 0, -1)]
    ordered_indices = sorted(range(num_objs), key=lambda i: (-points[f"{step}_{i}"], i))
    raw_grid_by_idx = {obj_idx: grid[pos] for pos, obj_idx in enumerate(ordered_indices)}
    out = [0.5] * num_objs
    for pt_val in unique_pts:
        tied = [i for i in range(num_objs) if points[f"{step}_{i}"] == pt_val]
        mean_prior = sum(raw_grid_by_idx[i] for i in tied) / len(tied)
        for i in tied:
            out[i] = mean_prior
    return out


def _extract_group_representatives(texts: list[str], num_objs: int, step: str) -> list[int]:
    """Validate exact disjoint partition of `f'{step}_{i}'` candidate names (fixes H16)."""
    if num_objs <= 1:
        return list(range(num_objs))
    expected_names = {f"{step}_{i}" for i in range(num_objs)}
    tokens_desc = sorted(expected_names, key=len, reverse=True)
    exact_pat = re.compile(rf"^{re.escape(step)}_(\d+)$")

    clusterings = []
    for txt in texts:
        t = txt or ""
        for tok in tokens_desc:
            t = re.sub(rf"""['"]?{re.escape(tok)}(?![0-9])['"]?""", f"'{tok}'", t)
        matches = list(re.finditer(r"(?i)groups\s*=\s*(\{[\s\S]*?\})", t))
        if not matches:
            continue
        try:
            d = ast.literal_eval(matches[-1].group(1))
            if not isinstance(d, dict) or not d:
                continue
            clusters = []
            seen: set[int] = set()
            valid = True
            for grp in d.values():
                if not isinstance(grp, (list, tuple)) or not grp:
                    valid = False
                    break
                idxs = []
                for item in grp:
                    mm = exact_pat.match(str(item).strip())
                    if not mm:
                        valid = False
                        break
                    ii = int(mm.group(1))
                    if not (0 <= ii < num_objs) or ii in seen:
                        valid = False
                        break
                    seen.add(ii)
                    idxs.append(ii)
                if not valid or not idxs:
                    valid = False
                    break
                clusters.append(tuple(sorted(idxs)))
            if valid and len(seen) == num_objs:
                clusterings.append(tuple(sorted(clusters)))
        except Exception:
            continue
    if not clusterings:
        return list(range(num_objs))
    best_clustering = Counter(clusterings).most_common(1)[0][0]
    return [cl[0] for cl in best_clustering]


def _extract_terminal_score(text: str) -> float | None:
    """Require exact `possible_solution` score in [1, 100]; return None on malformed output (fixes H17)."""
    if not text:
        return None
    matches = list(re.finditer(r"(?i)score\s*=\s*(\{[\s\S]*?\})", text))
    for m in reversed(matches):
        try:
            d = ast.literal_eval(m.group(1))
            if isinstance(d, dict) and set(d.keys()) == {"possible_solution"}:
                raw_v = d["possible_solution"]
                if isinstance(raw_v, bool) or not isinstance(raw_v, (int, float)):
                    continue
                val = float(raw_v)
                if math.isfinite(val) and 1.0 <= val <= 100.0:
                    return val / 100.0
        except Exception:
            continue
    m_direct = re.findall(r'["\']possible_solution["\']\s*:\s*([-+]?\d+(?:\.\d+)?)', text)
    if m_direct:
        val = float(m_direct[-1])
        if math.isfinite(val) and 1.0 <= val <= 100.0:
            return val / 100.0
    return None


def _extract_external_params_json(
    work: Path,
    qid: str,
    desc: str,
    llm: BaselineLLMClient,
) -> tuple[dict, str | None, str]:
    """Extract external CSV/JSON parameters into validated pure-data JSON (zero pickle in parent, fixes C02 & H13)."""
    prompt = _render_template_with_form(TEMPLATE_PROBLEM, desc, {}) + "\n" + INST_PARAMETERS_EXTERNAL
    last_err = ""
    for att in range(3):
        resp = llm.generate(prompt, system=AF_SYSTEM, temperature=0.6 + 0.1 * att)
        code = extract_python_code_fence(resp)
        if not code:
            last_err = "No Python block returned for external parameter extraction"
            continue
        job_dir = (TMP_JOBS_ROOT / f"afp_{os.getpid()}_{uuid.uuid4().hex}").resolve()
        job_dir.mkdir(parents=True, exist_ok=True)
        try:
            stage_public_inputs(work, qid, job_dir)
            (job_dir / "__solve_case__.py").write_text(code + "\n", encoding="utf-8")
            (job_dir / "__launcher__.py").write_text(HELPER_LAUNCHER, encoding="utf-8")
            proc = run_isolated_python_subprocess(job_dir, "__launcher__.py", timeout=60)
            json_fp = job_dir / "af_params.json"
            if proc.returncode != 0 or not json_fp.is_file():
                last_err = (proc.stderr or proc.stdout or f"returncode={proc.returncode}")[-400:]
                continue
            raw_bytes = json_fp.read_bytes()
            if len(raw_bytes) > MAX_PARAM_JSON_BYTES:
                last_err = f"af_params.json exceeds {MAX_PARAM_JSON_BYTES} bytes"
                continue
            raw_text = raw_bytes.decode("utf-8")
            raw_obj = json.loads(raw_text)
            if not isinstance(raw_obj, dict) or not raw_obj:
                last_err = "af_params.json root is empty or not a dict"
                continue
            decoded_top = _decode_af_json_tree(raw_obj)
            clean_decoded: dict = {}
            clean_raw_json_map: dict = {}
            for k, v in decoded_top.items():
                ks = str(k).strip()
                if ks.isidentifier() and ks not in _RESERVED_PARAM_NAMES:
                    clean_decoded[ks] = v
                    clean_raw_json_map[ks] = raw_obj[k]
            if clean_decoded:
                validated_json_str = json.dumps(clean_raw_json_map, ensure_ascii=False, allow_nan=False)
                return clean_decoded, validated_json_str, ""
            last_err = "No valid non-reserved parameter identifiers extracted"
        except Exception as exc:
            last_err = f"{type(exc).__name__}: {exc}"
        finally:
            shutil.rmtree(job_dir, ignore_errors=True)
    return {}, None, last_err


class _AFNode:
    def __init__(
        self,
        *,
        depth: int,
        idx: int,
        form_str: dict[str, str],
        form_eval: dict[str, dict],
        parent: _AFNode | None = None,
    ):
        self.depth = depth
        self.idx = idx
        self.this_step = DICT_STR.get(depth)
        self.next_step = DICT_STR.get(depth + 1)
        self.form_str = form_str
        self.form_eval = form_eval
        self.parent = parent
        self.r0: float = 0.5
        self.children: list[_AFNode] | None = None
        self.code_str: str = ""
        self.exec_res: dict | None = None


def _subtree_has_unscored_work(node: _AFNode, terminal_scores: dict[_AFNode, float]) -> bool:
    if node.depth == 5:
        return node not in terminal_scores and node.exec_res is not None
    if node.children is None:
        return True
    return any(_subtree_has_unscored_work(ch, terminal_scores) for ch in node.children)


def run_autoformulator_case(
    work: Path,
    qid: str,
    user_question: str,
    llm: BaselineLLMClient,
    *,
    solver_limit: int = 90,
    n_used_gpt: int = 8,
    n_dv_group: int = 3,
    n_top: int = 3,
    n_reward: int = 3,
    n_terminal_eval: int = 3,
    total_rollouts: int = 4,
    max_rollout_attempts: int = 12,
    lambda_cte: float = 0.5,
    w_exp: float = 1.0,
) -> dict:
    """Execute AutoFormulator online MCTS for a single problem instance."""
    t0 = time.monotonic()
    is_ext = has_public_inputs(work, qid)
    problem_str = user_question

    ext_json_str: str | None = None
    ext_param_summary_comment: str = ""
    ext_loader_error: str = ""
    rejection_counts: Counter = Counter()

    def _run_code_check(code_str: str, timeout_s: int) -> dict:
        extra = {"af_params.json": ext_json_str} if ext_json_str is not None else None
        return execute_script_isolated(work, qid, code_str, timeout=timeout_s, extra_files=extra)

    def _compose_step_prompt(form_str: dict[str, str], next_depth: int) -> str:
        return _render_template_with_form(TEMPLATE_PROBLEM, problem_str, form_str) + "\n" + DICT_PROMPT[next_depth]

    def _sample_parallel(prompt: str, k: int, temperature: float = 0.7) -> list[str]:
        def _one(_i: int) -> str:
            try:
                return llm.generate(prompt, system=AF_SYSTEM, temperature=temperature)
            except Exception:
                return ""

        if k <= 1:
            res = _one(0)
            return [res] if res else []
        with ThreadPoolExecutor(max_workers=min(k, 8)) as pool:
            outs = list(pool.map(_one, range(k)))
        return [x for x in outs if x]

    def _shallow_fork_eval(parent_eval: dict[str, dict], step: str, val: dict) -> dict[str, dict]:
        # Share immutable `parameters` dict by reference instead of deep-copying large arrays (fixes M08)
        forked = dict(parent_eval)
        forked[step] = val
        return forked

    def _expand_node(node: _AFNode) -> list[_AFNode]:
        nonlocal ext_json_str, ext_param_summary_comment, ext_loader_error
        if node.children is not None:
            return node.children
        if node.depth >= 5 or node.next_step is None:
            node.children = []
            return []

        next_depth = node.depth + 1
        next_step = DICT_STR[next_depth]

        # Depth 1: Parameters (`GREEDY_PARAMETERS = True` as in AutoFormulator MCTS_used.py:87)
        if next_step == "parameters":
            if is_ext:
                p_dict, p_json_str, l_err = _extract_external_params_json(work, qid, problem_str, llm)
                if not p_dict or p_json_str is None:
                    ext_loader_error = l_err or "external_param_loader_failed"
                    rejection_counts["ext_param_loader_failed"] += 1
                    node.children = []
                    return []
                ext_json_str = p_json_str
                p_fmt = _format_params_for_prompt(p_dict, is_external=True)
                ext_param_summary_comment = "\n".join(
                    "# " + ln for ln in ("Loaded af_params.json summary:\n" + p_fmt).splitlines()
                ) + "\n"
                f_str = dict(node.form_str)
                f_str["parameters"] = p_fmt
                f_eval = _shallow_fork_eval(node.form_eval, "parameters", p_dict)
                child = _AFNode(depth=1, idx=0, form_str=f_str, form_eval=f_eval, parent=node)
                child.r0 = 1.0
                node.children = [child]
                return node.children

            step_prompt = _compose_step_prompt(node.form_str, 1)
            resps = _sample_parallel(step_prompt, n_used_gpt, temperature=0.7)
            param_cands: list[_AFNode] = []
            for idx, r_txt in enumerate(resps):
                _, p_eval = parse_step_response(r_txt, "parameters")
                if p_eval:
                    f_str = dict(node.form_str)
                    f_str["parameters"] = _format_params_for_prompt(p_eval, is_external=False)
                    f_eval = _shallow_fork_eval(node.form_eval, "parameters", p_eval)
                    param_cands.append(_AFNode(depth=1, idx=idx, form_str=f_str, form_eval=f_eval, parent=node))
                else:
                    rejection_counts["parameters_parse_failed"] += 1
            if not param_cands:
                node.children = []
                return []
            # Full-dictionary mode selection (preserving keys & value types, tie-breaking by dict completeness)
            sig_counts = Counter(_canonical_step_signature("parameters", c.form_eval["parameters"]) for c in param_cands)
            top_cnt = sig_counts.most_common(1)[0][1]
            if top_cnt > 1:
                win_sig = sig_counts.most_common(1)[0][0]
                chosen = next(c for c in param_cands if _canonical_step_signature("parameters", c.form_eval["parameters"]) == win_sig)
            else:
                chosen = max(param_cands, key=lambda c: len(c.form_eval["parameters"]))
            chosen.r0 = 1.0
            node.children = [chosen]
            return node.children

        # Depths 2..5
        step_prompt = _compose_step_prompt(node.form_str, next_depth)
        resps = _sample_parallel(step_prompt, n_used_gpt, temperature=0.7)
        params_env = node.form_eval.get("parameters") or {}

        # Parse & deduplicate BEFORE running subprocess checks so identical candidates are not executed twice
        parsed_cands: list[_AFNode] = []
        seen_pre_sigs: set[tuple] = set()
        for r_txt in resps:
            rendered_s, s_eval = parse_step_response(r_txt, next_step, params_env=params_env)
            if not s_eval:
                rejection_counts[f"{next_step}_parse_failed"] += 1
                continue
            sig = _canonical_step_signature(next_step, s_eval)
            if next_step != "decision_variables" and sig in seen_pre_sigs:
                rejection_counts[f"{next_step}_canonical_dup"] += 1
                continue
            seen_pre_sigs.add(sig)
            f_str = dict(node.form_str)
            f_str[next_step] = rendered_s if len(rendered_s) <= 4000 else repr(s_eval)[:4000]
            f_eval = _shallow_fork_eval(node.form_eval, next_step, s_eval)
            parsed_cands.append(_AFNode(depth=next_depth, idx=len(parsed_cands), form_str=f_str, form_eval=f_eval, parent=node))

        valid_cands: list[_AFNode] = []
        for cand in parsed_cands:
            if next_step in EXECUTABLE_STEPS:
                s_eval = cand.form_eval[next_step]
                run_check = not (next_step == "equality_constraints" and _is_none_sentinel(s_eval))
                try:
                    cand.code_str = create_gurobi_code_from_formalization(
                        cand.form_eval,
                        variables_included=next_step,
                        use_external_json=(ext_json_str is not None),
                    )
                except Exception:
                    rejection_counts[f"{next_step}_codegen_failed"] += 1
                    continue
                if run_check or next_step == "inequality_constraints":
                    t_lim = solver_limit if next_step == "inequality_constraints" else min(25, solver_limit)
                    ex = _run_code_check(cand.code_str, timeout_s=t_lim)
                    cand.exec_res = ex
                    if next_step == "inequality_constraints":
                        # Require certified optimal or infeasible solve at terminal depth (fixes H12)
                        if ex.get("returncode") != 0 or ex.get("status") not in ("optimal", "infeasible"):
                            rejection_counts[f"terminal_{ex.get('status', 'err')}"] += 1
                            continue
                    else:
                        if ex.get("returncode") != 0:
                            rejection_counts[f"{next_step}_exec_failed"] += 1
                            continue
            valid_cands.append(cand)

        if not valid_cands:
            node.children = []
            return []

        # Conceptual grouping for decision_variables (`INST_GROUP_DV`)
        unique_cands: list[_AFNode] = []
        if len(valid_cands) > 1 and next_step == "decision_variables":
            sol_str = "[\n" + "".join(f"{next_step}_{i}: {c.form_str[next_step]}\n" for i, c in enumerate(valid_cands)) + "]"
            grp_prompt = _render_template_with_form(
                INST_GROUP_DV,
                problem_str,
                node.form_str,
                extra_subs={"solutions = {}": f"solutions = {sol_str}"},
            )
            grp_resps = _sample_parallel(grp_prompt, n_dv_group, temperature=0.6)
            rep_idxs = _extract_group_representatives(grp_resps, len(valid_cands), next_step)
            unique_cands = [valid_cands[i] for i in rep_idxs if 0 <= i < len(valid_cands)] or [valid_cands[0]]
        else:
            unique_cands = valid_cands

        # Local prior ranking (`INST_RANK`)
        if len(unique_cands) > 1:
            sol_str = "[\n" + "".join(f"{next_step}_{i}: {c.form_str[next_step]}\n" for i, c in enumerate(unique_cands)) + "]"
            rk_prompt = _render_template_with_form(
                INST_RANK,
                problem_str,
                node.form_str,
                extra_subs={
                    "#VARIABLE#": next_step,
                    "#VARIABLE": next_step,
                    "solutions = {}": f"solutions = {sol_str}",
                },
            )
            rk_resps = _sample_parallel(rk_prompt, n_reward, temperature=0.6)
            r_scores = _extract_rank_scores(rk_resps, len(unique_cands), next_step)
            for c, r0 in zip(unique_cands, r_scores):
                c.r0 = float(r0)
            unique_cands.sort(key=lambda c: -c.r0)
            kept = unique_cands[:n_top]
        else:
            unique_cands[0].r0 = 1.0
            kept = unique_cands

        node.children = kept
        return kept

    Q: dict[_AFNode, float] = {}
    N: dict[_AFNode, int] = {}
    terminal_scores: dict[_AFNode, float] = {}
    terminal_nodes: list[_AFNode] = []

    def _uct(child: _AFNode, parent_visits: int) -> float:
        n_c = N.get(child, 0)
        log_p = math.log(max(1, parent_visits))
        if n_c == 0:
            return child.r0 + w_exp * math.sqrt(log_p)
        val = lambda_cte * child.r0 + (1.0 - lambda_cte) * (Q.get(child, 0.0) / n_c)
        return val + w_exp * math.sqrt(log_p / n_c)

    def _greedy_val(node: _AFNode) -> float:
        n_c = N.get(node, 0)
        if n_c == 0:
            return node.r0
        return lambda_cte * node.r0 + (1.0 - lambda_cte) * (Q.get(node, 0.0) / n_c)

    root = _AFNode(depth=0, idx=0, form_str={}, form_eval={})

    effective_rollouts = 0
    attempts = 0
    while effective_rollouts < total_rollouts and attempts < max_rollout_attempts:
        if not _subtree_has_unscored_work(root, terminal_scores):
            break
        attempts += 1
        path = [root]
        curr = root
        while curr.depth < 5:
            children = _expand_node(curr)
            if not children:
                break
            # Prefer children that still contain unexpanded/unscored subtrees when UCT ties or saturates (fixes H02)
            open_children = [c for c in children if _subtree_has_unscored_work(c, terminal_scores)]
            pool_children = open_children if open_children else children
            p_vis = N.get(curr, 0)
            curr = max(pool_children, key=lambda c: _uct(c, p_vis))
            path.append(curr)

        leaf = path[-1]
        if leaf.depth < 5 or leaf.exec_res is None:
            for nd in reversed(path):
                N[nd] = N.get(nd, 0) + 1
                Q[nd] = Q.get(nd, 0.0) + 0.0
            continue

        if leaf in terminal_scores:
            reward = terminal_scores[leaf]
            for nd in reversed(path):
                N[nd] = N.get(nd, 0) + 1
                Q[nd] = Q.get(nd, 0.0) + reward
            continue

        terminal_nodes.append(leaf)
        code_for_judge = ext_param_summary_comment + leaf.code_str if ext_param_summary_comment else leaf.code_str
        sc_prompt = _render_template_with_form(
            INST_SCORE_FINAL,
            problem_str,
            {},
            extra_subs={"possible_solution = {}": f"possible_solution = '''\n{code_for_judge}\n'''"},
        )
        sc_resps = _sample_parallel(sc_prompt, n_terminal_eval, temperature=0.6)
        parsed_scores = [v for v in (_extract_terminal_score(x) for x in sc_resps) if v is not None]
        if not parsed_scores:
            retry_resps = _sample_parallel(
                sc_prompt + '\nRemember to conclude with:\n###\nscore = {\n"possible_solution": 80}\n###',
                1,
                temperature=0.4,
            )
            parsed_scores = [v for v in (_extract_terminal_score(x) for x in retry_resps) if v is not None]
        reward = sum(parsed_scores) / len(parsed_scores) if parsed_scores else 0.0
        terminal_scores[leaf] = reward
        effective_rollouts += 1

        for nd in reversed(path):
            N[nd] = N.get(nd, 0) + 1
            Q[nd] = Q.get(nd, 0.0) + reward

    if not terminal_nodes:
        fail_status = "ext_param_error" if ext_loader_error else "mcts_no_terminal"
        return {
            "case_id": qid,
            "method": "autoformulator",
            "status": fail_status,
            "returncode": -1,
            "objective": None,
            "elapsed_seconds": round(time.monotonic() - t0, 4),
            "stdout": "",
            "stderr": ext_loader_error or "AutoFormulator MCTS produced no certified terminal formulation",
            "code": "",
            "meta": {
                "effective_rollouts": effective_rollouts,
                "rollout_attempts": attempts,
                "terminal_nodes": 0,
                "rejections": dict(rejection_counts),
                "search_config": {
                    "n_used_gpt": n_used_gpt,
                    "n_dv_group": n_dv_group,
                    "n_top": n_top,
                    "n_reward": n_reward,
                    "n_terminal_eval": n_terminal_eval,
                    "total_rollouts": total_rollouts,
                },
            },
            "usage": llm.usage_dict(),
        }

    # Blind score-mode selection (`terminal_scores` primary, MCTS `_greedy_val` tie-breaker, zero ground_truth access; fixes H03)
    best_leaf = max(
        terminal_nodes,
        key=lambda nd: (terminal_scores.get(nd, 0.0), _greedy_val(nd), N.get(nd, 0)),
    )
    best_exec = best_leaf.exec_res or {}
    saved_code = best_leaf.code_str
    if ext_json_str is not None:
        saved_code = (
            "import os as _af_os\n"
            'if not _af_os.path.exists("af_params.json"):\n'
            f'    with open("af_params.json", "w", encoding="utf-8") as _f: _f.write({ext_json_str!r})\n\n'
            + saved_code
        )

    return {
        "case_id": qid,
        "method": "autoformulator",
        "status": best_exec.get("status", "unknown"),
        "returncode": best_exec.get("returncode", -1),
        "objective": best_exec.get("objective"),
        "elapsed_seconds": round(time.monotonic() - t0, 4),
        "stdout": best_exec.get("stdout", ""),
        "stderr": best_exec.get("stderr", ""),
        "code": saved_code,
        "meta": {
            "effective_rollouts": effective_rollouts,
            "rollout_attempts": attempts,
            "terminal_nodes": len(terminal_nodes),
            "best_llm_score": round(terminal_scores.get(best_leaf, 0.0), 4),
            "best_mcts_value": round(_greedy_val(best_leaf), 4),
            "best_visits": N.get(best_leaf, 0),
            "rejections": dict(rejection_counts),
            "search_config": {
                "n_used_gpt": n_used_gpt,
                "n_dv_group": n_dv_group,
                "n_top": n_top,
                "n_reward": n_reward,
                "n_terminal_eval": n_terminal_eval,
                "total_rollouts": total_rollouts,
            },
        },
        "usage": llm.usage_dict(),
    }
