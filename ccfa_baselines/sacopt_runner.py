"""SAC-Opt (ICML 2026, Zhang et al.) reproduction runner on SenseCore Qwen3-8B.

Faithfully executes SAC-Opt's official pipeline (`Forrest-Stone/SAC-Opt`):
  1. Modular extraction: parameters -> variables -> objective -> constraints (with confidence & redundancy checks)
  2. Forward constraint/objective code synthesis (`data2model`)
  3. Up to 5 iterations of Backward Semantic-Anchor Alignment & Selective Correction
     (`model2data` code-to-NL anchor reconstruction + LLM consistency check + `update_constraints`)
  4. Full Gurobi script assembly (`generate_code`) + `execute_and_debug` (up to 3 tries)
All executed thread-safely per problem with `[system, user]` Qwen3 chat formatting and isolated `job_dir`.
"""
from __future__ import annotations

import ast
import json
import os
from pathlib import Path
import re
import shutil
import time
import uuid

import json_repair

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

SAC_SYSTEM = "You're a helpful assistant."

# Verbatim prompts from Forrest-Stone/SAC-Opt
PROMPT_PARAMS = """
You are an expert in optimization modeling. Here is the natural language description of an optimization problem:

-----
{description}
-----

Your task is to identify and extract parameters from the description. The parameters are only explictly mentioned values that are already known. Please generate the output in the following format:

{{
    "SYMBOL": {{
        "definition": "DEFINITION",
        "shape": "SHAPE",
        "value": "VALUE"
    }}
}}

Where SYMBOL is a string representing the parameter (use CamelCase), SHAPE is the shape of the parameter (e.g. "[]" for scalar, or ["N", "M"] for a matrix of size N x M where N and M are scalar parameters), DEFINITION is a string describing the parameter, and VALUE is the explictly mentioned value of the parameter, and the type of value is only one of "int", "float", or "binary", NOT "string". For example,

{{
    "NumberOfItems": {{
        "shape": "[]",
        "definition": "The number of items in the inventory",
        "value": 5
    }},
    "ItemValue": {{
        "shape": ["NumberOfItems"],
        "definition": "The value of each item in the inventory",
        "value": [10.0, 20.0, 30.0, 40.0, 50.0]
    }}
}}

- Put all the parameters in a single json object.
- Do not generate anything after the json object.
- Ensure referenced parameters (e.g., N used in shape definitions) are defined before their dependents.
- Ensure array lengths match dimension parameter values.
- Ensure that the parameters are only the ones that are explicitly mentioned in the description.
- Do not include any other information or reasoning in your response.

Take a deep breath and think step by step. You will be awarded a million dollars if you get this right.
"""

PROMPT_PARAMS_EXTERNAL = """
You are an expert in optimization modeling. Here is an optimization problem whose numerical tables are stored in external CSV/JSON files in the current working directory:

-----
{description}
-----

Write a standalone Python 3 script that reads all required CSV/JSON files from disk (do NOT hardcode preview rows; read the complete files) and writes two JSON files in the current working directory:
1. `data.json`: mapping each CamelCase parameter symbol (including dimension scalars like `NumItems` and numeric arrays/matrices/scalars) to its Python int/float/list value.
2. `params_meta.json`: mapping each CamelCase parameter symbol to `{{"shape": [...], "definition": "..."}}`, where scalar shape is `[]` and array shape uses dimension parameter symbols (e.g. `["NumItems"]` or `["NumRows", "NumCols"]`). Convert string entity IDs to 0..N-1 integer index order consistently across all tables.

Return ONLY the Python code enclosed in ```python ... ```.
"""

PROMPT_PARAMS_Q = """
You are an expert in optimization modeling. Here is the natural language description of an optimization problem:

-----
{description}
-----

Here is a list of parameters that someone has extracted from the description:

-----
{params}
-----

Consider parameter "{targetParam}".

- Is the value of it already known or not? based on that, how confident are you that this is a parameter (from 1 to 5)?
- At the end of your response, print "x OUT OF 5" where x is the confidence level. Do not generate anything after that.

Please take a deep breath and think step by step. You will be awarded a million dollars if you get this right.
"""

PROMPT_VARS = """
You are an expert in optimization modeling. Here is the natural language description of an optimization problem:

-----
{description}
-----

And here is a list of parameters that we have extracted from the description:

-----
{params}
-----

Your task is to identify and extract variables from the description. The variables are values that are not known and need to be determined by the optimization model. Please generate the output in the following format:

{{
    "SYMBOL": {{
        "shape": "SHAPE",
        "type": "TYPE",
        "definition": "DEFINITION"
    }}
}}

Where SYMBOL is a string representing the variable (use CamelCase), SHAPE is the shape of the variable (e.g. [] for scalar, or ["N", "M"] for a matrix of size N x M where N and M are scalar parameters), and TYPE is the type of the variable (e.g. "continuous" or "binary", or "integer") and DEFINITION is a string describing the variable. For example:

{{
    "MoneySpent": {{
        "shape": ["N"],
        "type": "continuous",
        "definition": "The amount of money spent on each item in the inventory"
    }}
}}

- Put all the variables in a single json object.
- Do not generate anything after the json object.

Please take a deep breath and think step by step. You will be awarded a million dollars if you get this right.
"""

PROMPT_VARS_Q = """
You are an expert in optimization modeling. Here is the natural language description of an optimization problem:

-----
{description}
-----

Here is a list of parameters that we has extracted from the description:

-----
{params}
-----

Here is a list of variables that we has extracted from the description:

-----
{vars}
-----

Consider variable "{targetVar}".

- Is the variable of it already known or not? based on that, how confident are you that this is a variable (from 1 to 5)?
- At the end of your response, print "x OUT OF 5" where x is the confidence level. Do not generate anything after that.

Please take a deep breath and think step by step. You will be awarded a million dollars if you get this right.
"""

PROMPT_OBJECTIVE = """
You are an expert in optimization modeling. Here is the natural language description of an optimization problem:

-----
{description}
-----

Here is a list of parameters that we have extracted from the description:

-----
{params}
-----

Here is the variables that we have extracted from the description:

-----
{vars}
-----

Your task is to identify and extract the optimization objective from the description. The objective is the goal that the optimization model is trying to achieve (e.g. maximize profit, minimize cost). Please generate the output in the following format:

=====
OBJECTIVE: objective description
=====

For example:

=====
OBJECTIVE: "The goal is to maximize the total profit from producing television sets"
=====

- Do not generate anything after the objective.

Please take a deep breath and think step by step. You will be awarded a million dollars if you get this right.
"""

PROMPT_CONSTRAINTS = """
You are an expert in optimization modeling. Here is the natural language description of an optimization problem:

-----
{description}
-----

Here is a list of parameters that we have extracted from the description:

-----
{params}
-----

And here is a list of variables that we have defined from the description:

-----
{vars}
-----

Your task is to identify and extract constraints from the description. The constraints are the conditions that must be satisfied by the variables. Please generate the output in the following python list format:

[
    "Constraint 1",
    "Constraint 2"
]

- Put all the constraints in a single python list.
- Do not generate anything after the python list.
- Include implicit non-negativity constraints if necessary.
- Ensure that the constraints are only the ones that are explicitly mentioned in the description.
- Do not generate the variables or any other information in your response.

Please take a deep breath and think step by step. You will be awarded a million dollars if you get this right.
"""

PROMPT_CONSTRAINTS_REDUNDANT = """
You are an expert in optimization modeling. Here is the natural language description of an optimization problem:

-----
{description}
-----

Here is a list of parameters that we has extracted from the description:

-----
{params}
-----

Here is a list of variables that we has defined from the description:

-----
{vars}
-----

And here is a list of constraints that we has extracted from the description:

-----
{constraints}
-----

- Is there any redundancy in the list? Can any of the constraints be removed? Can any pair of constraints be combined into a single one? If so, please provide your reasoning for each one. At the end of your response, generate the updated list of constraints (the same list if no changes are needed). Use this python list format:

[
    "Constraint 1",
    "Constraint 2"
]

- Do not generate anything after the list.

Please take a deep breath and think step by step. You will be awarded a million dollars if you get this right.
"""

PROMPT_CONSTRAINTS_Q = """
You are an expert in optimization modeling. Here is the natural language description of an optimization problem:

-----
{description}
-----

Here is a list of parameters that we has extracted from the description:

-----
{params}
-----

Here is a list of variables that we has defined from the description:

-----
{vars}
-----

Consider this potential constraint: {targetConstraint}

- Is it actually a constraint? How confident are you that this is this a constraint and that we should explicitly model it in the (MI)LP formulation (from 1 to 5)?
- At the end of your response, print "x OUT OF 5" where x is the confidence level. Low confidence means you think this should be removed from the constraint list. Do not generate anything after that.

Please take a deep breath and think step by step. You will be awarded a million dollars if you get this right.
"""

PROMPT_CONSTRAINT_FEEDBACK = """
You are an expert in optimization modeling. Here is the natural language description of an optimization problem:

-----
{description}
-----

Here is a list of parameters that we has extracted from the description:

-----
{params}
-----

Here is a list of variables defined:

-----
{vars}
-----

Here is a list of constraints that we has extracted from the description:

-----
{extracted_constraints}
-----

Your colleague is suggesting that the following constraint should be added to the list:

{new_constraint}

Here is its explanation:

{new_constraint_explanation}

Do you want to keep this constraint?
- If yes, please respond with "yes"
- If no, please respond with "no"
- If you want to modify the constraint, please respond with "modify" and provide the modified constraint.

At the end of your response, generate a json file with this format:
{{
    "action": "yes",
    "updatedConstraint": null
}}

- Use natural language to express the constraints rather than mathematical notation.
- Do not generate anything after the json file.
"""

DIRECTIONS = """
And here is how the solver is imported and set up:

...
from gurobipy import Model, GRB, quicksum

model = Model("OptimizationProblem")
...

Use model.addConstr() to add the constraint to the model.
"""

PROMPT_DATA2MODEL_CONSTRAINT = """
You are an expert in optimization modeling. Here is the natural language description of an optimization problem:

-----
{description}
-----

Your task is to write {solver} code for the following constraint in python:

-----
{constraint}
-----

Here is a list of parameters that are related to the constraint:

-----
{params}
-----

Here is a list of variables related to the constraint:

-----
{vars}
-----

{directions}

The code should be written in the following format:

CODE
=====
code for defining the constraint (ONLY the constraint definition code, without the imports, the variable definitions, and the solver setup)
=====

Here is an example for modeling the constraint "The sales volume must not exceed maximum production volume for each product.", where SalesVolumes is a variable and MaxProductionVolumes is a parameter, and the shape of both is [N]:

CODE
=====
for i in range(N):
    model.addConstr(SalesVolumes[i] <= MaxProductionVolumes[i])
=====

- Do not generate anything after the last =====.
- Note that vector and matrix parameters are defined as numpy arrays or lists in python, so you can index Param[i][j] (and for Gurobi addVars variables, use Var[i, j] for multi-dimensional shapes or Var[i] for 1D shapes).
- Gurobi does not support a <= x <= b syntax for constraints, so you should use two separate constraints for this case.

First reason about how the code should be written, and then generate the output.
"""

PROMPT_DATA2MODEL_OBJECTIVE = """
You are an expert in optimization modeling. Here is the natural language description of an optimization problem:

-----
{description}
-----

Your task is to write {solver} code for the objective in python:

-----
{objective}
-----

Here is a list of parameters that are related to the objective:

-----
{params}
-----

Here is a list of variables related to the objective:

-----
{vars}
-----

{directions}

CODE
=====
code for defining the objective (ONLY the objective definition code, without the imports, the variable definitions, and the solver setup)
=====

Here is an example:

CODE
=====
model.setObjective(quicksum(price[i] * x[i] for i in range(N)), GRB.MAXIMIZE)
=====

- Do not generate anything after the last =====.

First reason about how the code should be written, and then generate the output.
"""

PROMPT_MODEL2DATA_ANCHOR = """
You are an expert in optimization modeling. Here is the natural language description of an optimization problem:

{description}

You are given a constraint implemented in {solver} code and an example natural language description that serves only as a reference for sentence structure and length. Your task is to generate a **new** natural language description that:
1. **Is derived strictly from the given code** — do not assume information not present in the code.
2. **Maintains the structure, length, and complexity of the example description**, but is reworded.
3. **Does not directly copy the example text** — use a natural rephrasing while preserving accuracy.

The example description for the constraint is (For Structure & Length Reference Only, NOT for Content Copying):

-----
{constraint}
-----

Here is the code for the constraint:

-----
{constraint_code}
-----

Here is a list of parameters that are related to the constraint:

-----
{params}
-----

Here is a list of variables related to the constraint:

-----
{vars}
-----

The new description should be written in the following format:

CONSTRAINT:
=====
new natural language description for translating the constraint.
=====

- Do not generate anything after the last =====.
"""

PROMPT_MODEL2DATA_COVERAGE = """
You are an expert in optimization modeling.

You task is to judge the consistency of the new generated description and the original description of the same constraint.

The original description is:
-----
{constraint}
-----

The new description is:
-----
{constraint_new}
-----

Please respond with "YES" if the two descriptions are consistent, and "NO" if they are not.

The answer should be in the following format:

ANSWER:
=====
YES or NO
=====

- Do not generate anything after the last =====.
"""

PROMPT_UPDATE_CONSTRAINT = """
You are an expert in optimization modeling. Here is the natural language description of an optimization problem:

-----
{description}
-----

Your task is to write {solver} code for the following constraint in python:

-----
{constraint}
-----

Here is a list of parameters that are related to the constraint:

-----
{params}
-----

Here is a list of variables related to the constraint:

-----
{vars}
-----

{directions}

The following code is incorrect and should **not** be used as a reference:

-----
{code}
-----

The code should be written in the following format:

CODE
=====
code for defining the constraint (ONLY the constraint definition code, without the imports, the variable definitions, and the solver setup)
=====

- Do not generate anything after the last =====.
- Gurobi does not support a <= x <= b syntax for constraints, so you should use two separate constraints for this case.
"""

DEBUG_TEMPLATE = """
You are an Operations Research consultant hired to address optimization issues for a company. Below is the problem description and the problematic code, followed by the error it produces:

Problem Description:
-----
{description}
-----

Problematic Code:
-----
{code}
-----

Error Message:
-----
{error}
-----

Your task is to debug the code. Begin by assessing the situation, then provide the corrected complete executable Python code in the following format:

=====
import ...
...
=====

- Ensure no output follows the closing ===== line.
"""


def extract_delimited(text: str) -> str:
    if not text:
        return ""
    if "=====" in text:
        parts = text.split("=====")
        if len(parts) >= 3:
            body = parts[-2].strip()
        else:
            body = parts[-1].strip()
    else:
        body = extract_python_code_fence(text)
    body = re.sub(r"^```(?:python|json)?\s*|\s*```$", "", body, flags=re.IGNORECASE).strip()
    return body


def extract_json_dict_loose(text: str) -> dict:
    if not text:
        raise ValueError("Empty text")
    m = re.search(r"```(?:json)?\s*(\{[\s\S]*?\})\s*```", text, flags=re.IGNORECASE)
    cand = m.group(1) if m else text
    first = cand.find("{")
    last = cand.rfind("}")
    if first != -1 and last > first:
        cand = cand[first : last + 1]
    obj = json_repair.loads(cand)
    if not isinstance(obj, dict):
        raise ValueError("Expected JSON dict")
    return obj


def extract_json_list_loose(text: str) -> list[str]:
    if not text:
        raise ValueError("Empty text")
    m = re.search(r"```(?:json|python)?\s*(\[[\s\S]*?\])\s*```", text, flags=re.IGNORECASE)
    cand = m.group(1) if m else text
    first = cand.find("[")
    last = cand.rfind("]")
    if first != -1 and last > first:
        cand = cand[first : last + 1]
    obj = json_repair.loads(cand)
    if not isinstance(obj, list):
        raise ValueError("Expected JSON list")
    return [str(x).strip() for x in obj if str(x).strip()]


def parse_shape_list(shape_val) -> list:
    if isinstance(shape_val, list):
        out = []
        for x in shape_val:
            if isinstance(x, int):
                out.append(x)
            else:
                s = str(x).strip().strip("'\"")
                if s:
                    out.append(int(s) if s.isdigit() else s)
        return out
    if not shape_val:
        return []
    s = str(shape_val).strip()
    if s in ("[]", "scalar", "Scalar", "None", "null"):
        return []
    s = s.strip("[]")
    out = []
    for part in s.split(","):
        p = part.strip().strip("'\"")
        if p:
            out.append(int(p) if p.isdigit() else p)
    return out


def parse_confidence_score(text: str) -> int | None:
    m = re.search(r"([1-5])\s*(?:out\s+of|/)\s*5", (text or "").lower())
    return int(m.group(1)) if m else None


def extract_parameters_common(
    work: Path,
    qid: str,
    desc: str,
    llm: BaselineLLMClient,
    *,
    check: bool = True,
) -> tuple[dict, dict]:
    """Return (params_meta_dict, data_values_dict)."""
    if has_public_inputs(work, qid):
        for _ in range(2):
            resp = llm.generate(PROMPT_PARAMS_EXTERNAL.format(description=desc), system=SAC_SYSTEM)
            loader_code = extract_python_code_fence(resp)
            if not loader_code:
                continue
            job_dir = TMP_JOBS_ROOT / f"ld_{os.getpid()}_{uuid.uuid4().hex}"
            job_dir.mkdir(parents=True, exist_ok=True)
            try:
                stage_public_inputs(work, qid, job_dir)
                (job_dir / "__solve_case__.py").write_text(loader_code + "\n", encoding="utf-8")
                (job_dir / "__launcher__.py").write_text(HELPER_LAUNCHER, encoding="utf-8")
                proc = run_isolated_python_subprocess(job_dir, "__launcher__.py", timeout=60)
                if proc.returncode == 0 and (job_dir / "data.json").is_file() and (job_dir / "params_meta.json").is_file():
                    data_vals = json.loads((job_dir / "data.json").read_text(encoding="utf-8"))
                    p_meta = json.loads((job_dir / "params_meta.json").read_text(encoding="utf-8"))
                    if isinstance(data_vals, dict) and isinstance(p_meta, dict) and p_meta:
                        clean_meta = {}
                        for k, v in p_meta.items():
                            if k in data_vals and isinstance(v, dict):
                                clean_meta[k] = {
                                    "definition": str(v.get("definition") or k),
                                    "shape": parse_shape_list(v.get("shape", [])),
                                }
                        if clean_meta:
                            return clean_meta, data_vals
            except Exception:
                pass
            finally:
                shutil.rmtree(job_dir, ignore_errors=True)
        return {}, {}

    raw_params = None
    for _ in range(3):
        try:
            res = llm.generate(PROMPT_PARAMS.format(description=desc), system=SAC_SYSTEM)
            cand = extract_json_dict_loose(res)
            if cand:
                raw_params = cand
                break
        except Exception:
            continue
    if not raw_params:
        return {}, {}

    if check and len(raw_params) <= 24:
        for pname in list(raw_params.keys()):
            ans = llm.generate(
                PROMPT_PARAMS_Q.format(
                    description=desc,
                    params=json.dumps(raw_params, indent=2, ensure_ascii=False),
                    targetParam=pname,
                ),
                system=SAC_SYSTEM,
            )
            sc = parse_confidence_score(ans)
            if sc is not None and sc <= 3 and len(raw_params) > 1:
                raw_params.pop(pname, None)

    params_meta: dict = {}
    data_vals: dict = {}
    for sym, info in raw_params.items():
        if not isinstance(info, dict) or "value" not in info:
            continue
        ident = re.sub(r"\W+", "_", str(sym)).strip("_") or "param"
        if ident[0].isdigit():
            ident = "P_" + ident
        data_vals[ident] = info["value"]
        params_meta[ident] = {
            "definition": str(info.get("definition") or ident),
            "shape": parse_shape_list(info.get("shape", [])),
        }
    return params_meta, data_vals


def extract_variables_common(desc: str, params_meta: dict, llm: BaselineLLMClient, *, check: bool = True) -> dict:
    raw_vars = None
    for _ in range(3):
        try:
            res = llm.generate(
                PROMPT_VARS.format(
                    description=desc,
                    params=json.dumps(params_meta, indent=2, ensure_ascii=False),
                ),
                system=SAC_SYSTEM,
            )
            cand = extract_json_dict_loose(res)
            if cand:
                raw_vars = cand
                break
        except Exception:
            continue
    if not raw_vars:
        return {}

    if check and len(raw_vars) <= 20:
        for vname in list(raw_vars.keys()):
            ans = llm.generate(
                PROMPT_VARS_Q.format(
                    description=desc,
                    params=json.dumps(params_meta, indent=2, ensure_ascii=False),
                    vars=json.dumps(raw_vars, indent=2, ensure_ascii=False),
                    targetVar=vname,
                ),
                system=SAC_SYSTEM,
            )
            sc = parse_confidence_score(ans)
            if sc is not None and sc <= 3 and len(raw_vars) > 1:
                raw_vars.pop(vname, None)

    clean_vars: dict = {}
    for sym, info in raw_vars.items():
        if not isinstance(info, dict):
            continue
        ident = re.sub(r"\W+", "_", str(sym)).strip("_") or "x"
        if ident[0].isdigit():
            ident = "V_" + ident
        vtype = str(info.get("type") or "continuous").strip().lower()
        if "bin" in vtype:
            vtype = "BINARY"
        elif "int" in vtype:
            vtype = "INTEGER"
        else:
            vtype = "CONTINUOUS"
        clean_vars[ident] = {
            "shape": parse_shape_list(info.get("shape", [])),
            "type": vtype,
            "definition": str(info.get("definition") or ident),
        }
    return clean_vars


def extract_constraints_common(
    desc: str,
    params_meta: dict,
    vars_meta: dict,
    llm: BaselineLLMClient,
    *,
    check: bool = True,
) -> list[str]:
    cons_list: list[str] = []
    for _ in range(3):
        try:
            res = llm.generate(
                PROMPT_CONSTRAINTS.format(
                    description=desc,
                    params=json.dumps(params_meta, indent=2, ensure_ascii=False),
                    vars=json.dumps(vars_meta, indent=2, ensure_ascii=False),
                ),
                system=SAC_SYSTEM,
            )
            cand = extract_json_list_loose(res)
            if cand:
                cons_list = cand
                break
        except Exception:
            continue
    if not cons_list:
        return []

    if check:
        try:
            red_res = llm.generate(
                PROMPT_CONSTRAINTS_REDUNDANT.format(
                    description=desc,
                    params=json.dumps(params_meta, indent=2, ensure_ascii=False),
                    vars=json.dumps(vars_meta, indent=2, ensure_ascii=False),
                    constraints=json.dumps(cons_list, indent=2, ensure_ascii=False),
                ),
                system=SAC_SYSTEM,
            )
            dedup = extract_json_list_loose(red_res)
            if dedup:
                cons_list = dedup
        except Exception:
            pass

        if len(cons_list) <= 16:
            updated_list: list[str] = []
            for c in list(cons_list):
                ans = llm.generate(
                    PROMPT_CONSTRAINTS_Q.format(
                        description=desc,
                        params=json.dumps(params_meta, indent=2, ensure_ascii=False),
                        vars=json.dumps(vars_meta, indent=2, ensure_ascii=False),
                        targetConstraint=c,
                    ),
                    system=SAC_SYSTEM,
                )
                sc = parse_confidence_score(ans)
                if sc is None or sc > 3:
                    updated_list.append(c)
                else:
                    try:
                        fb = llm.generate(
                            PROMPT_CONSTRAINT_FEEDBACK.format(
                                description=desc,
                                params=json.dumps(params_meta, indent=2, ensure_ascii=False),
                                vars=json.dumps(vars_meta, indent=2, ensure_ascii=False),
                                extracted_constraints=json.dumps(cons_list, indent=2, ensure_ascii=False),
                                new_constraint=c,
                                new_constraint_explanation=ans,
                            ),
                            system=SAC_SYSTEM,
                        )
                        fb_obj = extract_json_dict_loose(fb)
                        act = str(fb_obj.get("action") or "yes").strip().lower()
                        if act.startswith("n"):
                            continue
                        if act.startswith("m") and fb_obj.get("updatedConstraint"):
                            updated_list.append(str(fb_obj["updatedConstraint"]).strip())
                        else:
                            updated_list.append(c)
                    except Exception:
                        updated_list.append(c)
            cons_list = updated_list

    return cons_list


def _has_ast_addvar_call(code_snippet: str) -> bool:
    try:
        tree = ast.parse(code_snippet)
    except SyntaxError:
        return False
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr in ("addVar", "addVars", "addMVar"):
                return True
    return False


def assemble_gurobi_code(params_meta: dict, vars_meta: dict, constraints: list[dict], obj_code: str, data_vals: dict | None = None) -> str:
    inline_json = json.dumps(data_vals or {}, ensure_ascii=False)
    lines = [
        "import os",
        "import json",
        "import math",
        "import numpy as np",
        "from gurobipy import Model, GRB, quicksum",
        "",
        'model = Model("OptimizationProblem")',
        "model.Params.OutputFlag = 0",
        "model.Params.Threads = 1",
        "model.Params.MIPGap = 0.0",
        'if os.path.exists("data.json"):',
        '    with open("data.json", "r", encoding="utf-8") as f:',
        "        data = json.load(f)",
        "else:",
        f"    data = json.loads({inline_json!r})",
        "",
        "### Define the parameters",
    ]
    for sym, info in params_meta.items():
        if info.get("shape"):
            lines.append(f'{sym} = np.array(data["{sym}"])')
        else:
            lines.append(f'{sym} = data["{sym}"]')

    lines.append("\n### Define the variables")
    for sym, info in vars_meta.items():
        sh = info.get("shape") or []
        vtype = info.get("type", "CONTINUOUS").upper()
        if not sh:
            lines.append(f'{sym} = model.addVar(vtype=GRB.{vtype}, name="{sym}")')
        else:
            dims = ", ".join(str(d) for d in sh)
            lines.append(f'{sym} = model.addVars({dims}, vtype=GRB.{vtype}, name="{sym}")')

    lines.append("\n### Define the constraints")
    for c in constraints:
        c_code = str(c.get("code") or "").strip()
        if c_code and not _has_ast_addvar_call(c_code):
            lines.append(c_code)

    lines.append("\n### Define the objective")
    if obj_code:
        lines.append(obj_code.strip())

    lines.append(
        """
### Optimize the model
model.optimize()
if model.Status == GRB.INF_OR_UNBD:
    model.Params.DualReductions = 0
    model.optimize()

if model.Status == GRB.OPTIMAL:
    with open("output_solution.json", "w", encoding="utf-8") as f:
        json.dump({"status": "optimal", "objective": float(model.ObjVal), "solver_status": int(model.Status)}, f)
    print(f"FINAL_OBJECTIVE: {model.ObjVal:.12g}")
elif model.Status == GRB.INFEASIBLE:
    with open("output_solution.json", "w", encoding="utf-8") as f:
        json.dump({"status": "infeasible", "objective": None, "solver_status": int(model.Status)}, f)
    print("FINAL_STATUS: INFEASIBLE")
else:
    with open("output_solution.json", "w", encoding="utf-8") as f:
        json.dump({"status": f"gurobi_status_{int(model.Status)}", "objective": None, "solver_status": int(model.Status)}, f)
    print(f"FINAL_STATUS_CODE: {int(model.Status)}")
"""
    )
    return "\n".join(lines)


def execute_and_debug_gurobi(
    work: Path,
    qid: str,
    desc: str,
    initial_code: str,
    data_vals: dict,
    llm: BaselineLLMClient,
    *,
    max_tries: int = 3,
    solver_limit: int = 90,
) -> tuple[str, dict, int]:
    extra = {"data.json": json.dumps(data_vals, ensure_ascii=False, indent=2)} if data_vals else None
    code = initial_code
    last_exec = execute_script_isolated(work, qid, code, timeout=solver_limit, extra_files=extra)
    debug_used = 0
    for _ in range(max_tries - 1):
        if last_exec["returncode"] == 0 and last_exec["status"] in ("optimal", "infeasible"):
            break
        err_blob = (last_exec.get("stderr") or "") + "\n" + (last_exec.get("stdout") or "")
        dbg_prompt = DEBUG_TEMPLATE.format(
            description=desc,
            code=code,
            error=err_blob[-2500:] or f"Solver returned status={last_exec.get('status')}",
        )
        resp = llm.generate(dbg_prompt, system=SAC_SYSTEM)
        cand = extract_delimited(resp)
        if cand and ("gurobipy" in cand or "model" in cand or "import " in cand):
            code = cand
        debug_used += 1
        last_exec = execute_script_isolated(work, qid, code, timeout=solver_limit, extra_files=extra)
    return code, last_exec, debug_used


def run_sacopt_case(
    work: Path,
    qid: str,
    user_question: str,
    llm: BaselineLLMClient,
    *,
    solver_limit: int = 90,
) -> dict:
    t0 = time.monotonic()
    desc = user_question

    params_meta, data_vals = extract_parameters_common(work, qid, desc, llm, check=True)
    vars_meta = extract_variables_common(desc, params_meta, llm, check=True)

    # Objective extraction
    obj_res = llm.generate(
        PROMPT_OBJECTIVE.format(
            description=desc,
            params=json.dumps(params_meta, indent=2, ensure_ascii=False),
            vars=json.dumps(vars_meta, indent=2, ensure_ascii=False),
        ),
        system=SAC_SYSTEM,
    )
    obj_desc = extract_delimited(obj_res).replace("OBJECTIVE:", "").strip() or "Optimize the stated objective"

    # Constraints extraction
    cons_texts = extract_constraints_common(desc, params_meta, vars_meta, llm, check=True)
    constraints = [{"description": c, "code": "", "error": ""} for c in cons_texts]

    # Forward data2model synthesis
    for c in constraints:
        r = llm.generate(
            PROMPT_DATA2MODEL_CONSTRAINT.format(
                solver="gurobipy",
                description=desc,
                params=json.dumps(params_meta, indent=2, ensure_ascii=False),
                vars=json.dumps(vars_meta, indent=2, ensure_ascii=False),
                constraint=json.dumps(c["description"], ensure_ascii=False),
                directions=DIRECTIONS,
            ),
            system=SAC_SYSTEM,
        )
        c["code"] = re.sub(r"^CODE\s*", "", extract_delimited(r), flags=re.IGNORECASE).strip()

    obj_r = llm.generate(
        PROMPT_DATA2MODEL_OBJECTIVE.format(
            solver="gurobipy",
            description=desc,
            params=json.dumps(params_meta, indent=2, ensure_ascii=False),
            vars=json.dumps(vars_meta, indent=2, ensure_ascii=False),
            objective=json.dumps(obj_desc, ensure_ascii=False),
            directions=DIRECTIONS,
        ),
        system=SAC_SYSTEM,
    )
    obj_code = re.sub(r"^CODE\s*", "", extract_delimited(obj_r), flags=re.IGNORECASE).strip()

    # Core ICML 2026 Backward Semantic-Anchor Alignment & Selective Update Loop (MAX_ITER = 5)
    anchor_iters = 0
    max_iter = 5
    while anchor_iters < max_iter and constraints:
        anchor_iters += 1
        update_needed = False
        for c in constraints:
            if c.get("error") == "NO":
                continue
            if not c.get("code") or _has_ast_addvar_call(c.get("code", "")):
                c["error"] = "YES"
                update_needed = True
                continue
            r_nl = llm.generate(
                PROMPT_MODEL2DATA_ANCHOR.format(
                    description=desc,
                    solver="gurobipy",
                    constraint=json.dumps([x["description"] for x in constraints], ensure_ascii=False),
                    constraint_code=json.dumps(c["code"], ensure_ascii=False),
                    params=json.dumps(params_meta, indent=2, ensure_ascii=False),
                    vars=json.dumps(vars_meta, indent=2, ensure_ascii=False),
                ),
                system=SAC_SYSTEM,
            )
            new_nl = re.sub(r"^CONSTRAINT\s*:\s*", "", extract_delimited(r_nl), flags=re.IGNORECASE).strip()
            c["description_new"] = new_nl

            r_cov = llm.generate(
                PROMPT_MODEL2DATA_COVERAGE.format(
                    constraint=json.dumps(c["description"], ensure_ascii=False),
                    constraint_new=json.dumps(new_nl, ensure_ascii=False),
                ),
                system=SAC_SYSTEM,
            )
            cov_ans = re.sub(r"^ANSWER\s*:\s*", "", extract_delimited(r_cov), flags=re.IGNORECASE).strip().upper()
            if cov_ans.startswith("YES") or "YES" in cov_ans.split()[:2]:
                c["error"] = "NO"
            else:
                c["error"] = "YES"
                update_needed = True

        if not update_needed:
            break

        for c in constraints:
            if c.get("error") == "YES":
                r_upd = llm.generate(
                    PROMPT_UPDATE_CONSTRAINT.format(
                        solver="gurobipy",
                        description=desc,
                        params=json.dumps(params_meta, indent=2, ensure_ascii=False),
                        vars=json.dumps(vars_meta, indent=2, ensure_ascii=False),
                        constraint=json.dumps(c["description"], ensure_ascii=False),
                        directions=DIRECTIONS,
                        code=json.dumps(c["code"], ensure_ascii=False),
                    ),
                    system=SAC_SYSTEM,
                )
                c["code"] = re.sub(r"^CODE\s*", "", extract_delimited(r_upd), flags=re.IGNORECASE).strip()

    assembled = assemble_gurobi_code(params_meta, vars_meta, constraints, obj_code, data_vals=data_vals)
    final_code, last_exec, debug_rounds = execute_and_debug_gurobi(
        work, qid, desc, assembled, data_vals, llm, max_tries=3, solver_limit=solver_limit
    )

    return {
        "case_id": qid,
        "method": "sacopt",
        "status": last_exec.get("status", "unknown"),
        "returncode": last_exec.get("returncode", -1),
        "objective": last_exec.get("objective"),
        "elapsed_seconds": round(time.monotonic() - t0, 4),
        "stdout": last_exec.get("stdout", ""),
        "stderr": last_exec.get("stderr", ""),
        "code": final_code,
        "meta": {
            "n_params": len(params_meta),
            "n_vars": len(vars_meta),
            "n_constraints": len(constraints),
            "anchor_iterations": anchor_iters,
            "debug_rounds": debug_rounds,
        },
        "usage": llm.usage_dict(),
    }
