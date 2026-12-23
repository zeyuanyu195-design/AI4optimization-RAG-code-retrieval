"""OptiMUS (ICML 2024, AhmadiTeshnizi, Gao & Udell) reproduction runner on SenseCore Qwen3-8B.

Faithfully executes OptiMUS's official modular modeling & LaTeX formulation pipeline (`teshnizi/OptiMUS`):
  1. Parameter extraction (`get_params`)
  2. Objective & Constraint extraction (`get_objective`, `get_constraints`)
  3. Explicit LaTeX constraint formulation introducing `NEW VARIABLES` & `AUXILIARY CONSTRAINTS`
     (`constraint_model.py`) + LaTeX objective formulation (`objective_model.py`)
  4. Per-component Gurobi code generation (`target_code.py`) + full script assembly (`generate_code.py`)
  5. Execution & iterative debugging (`execute_and_debug`, up to 3 tries)
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import time

from .common import BaselineLLMClient
from .sacopt_runner import (
    DIRECTIONS,
    PROMPT_DATA2MODEL_CONSTRAINT,
    PROMPT_DATA2MODEL_OBJECTIVE,
    SAC_SYSTEM,
    assemble_gurobi_code,
    execute_and_debug_gurobi,
    extract_constraints_common,
    extract_delimited,
    extract_json_dict_loose,
    extract_parameters_common,
    parse_shape_list,
)

# Verbatim prompts from teshnizi/OptiMUS (objective.py, constraint_model.py, objective_model.py)
OPTIMUS_PROMPT_OBJECTIVE = """
You are an expert in optimization modeling. Here is the natural language description of an optimization problem:

-----
{description}
-----

And here's a list of parameters that we have extracted from the description:

{params}

Your task is to identify and extract the optimization objective from the description. The objective is the goal that the optimization model is trying to achieve (e.g. maximize profit, minimize cost). Please generate the output in the following format:

=====
OBJECTIVE: objective description
=====

for example:

=====
OBJECTIVE: "The goal is to maximize the total profit from producing television sets"
=====

- Do not generate anything after the objective.
Take a deep breath and think step by step. You will be awarded a million dollars if you get this right.
"""

OPTIMUS_PROMPT_CONSTRAINT_MODEL = """
You are an expert in optimization modeling. Here is the natural language description of an optimization problem:

-----
{description}
-----

And here's a list of parameters that we have extracted from the description:

{params}

And here's a list of all variables that we have defined so far to model the problem as an (MI)LP:

{vars}

Your task is to model the following constraint mathematically in LaTeX for the MILP formulation:

{constraint}

The constraints are the conditions that must be satisfied by the variables. Please generate the output in the following json format:

{{
    "FORMULATION": "$...$",
    "NEW VARIABLES": {{
        "symbol": {{
            "shape": "[]",
            "type": "continuous",
            "definition": "definition of the new variable in natural language"
        }}
    }},
    "AUXILIARY CONSTRAINTS": [
        "$...$"
    ]
}}

- If you need any new variables, you can define them in the NEW VARIABLES list. Use {{}} for "NEW VARIABLES" if no new variables are needed.
- Use [] for AUXILIARY CONSTRAINTS list if no auxiliary constraints are needed.
- You can only use symbols of existing parameters and integer numbers for dimensions of new variables.
- Use camelCase for variable symbols (e.g. SalesVolumes). Do not use LaTeX formatting or indices for variable symbols.
- Do not generate anything after the json file.

First reason about how the constraint should be formulated, and then generate the output.
"""

OPTIMUS_PROMPT_OBJECTIVE_MODEL = """
You are an expert in optimization modeling. Here is the natural language description of an optimization problem:

-----
{description}
-----

And here's a list of parameters that we have extracted from the description:

{params}

And here's a list of all variables that we have defined so far to model the problem as an (MI)LP:

{vars}

Your task is to model the following objective mathematically in LaTeX for the MILP formulation:

{objective}

Please generate the output in the following format:

=====
$...$
=====

- If the objective requires any variable not yet in the variables list, still express it clearly in LaTeX.
- Do not generate anything after the objective.
"""


def run_optimus_case(
    work: Path,
    qid: str,
    user_question: str,
    llm: BaselineLLMClient,
    *,
    solver_limit: int = 90,
) -> dict:
    t0 = time.monotonic()
    desc = user_question

    # 1. Parameters
    params_meta, data_vals = extract_parameters_common(work, qid, desc, llm, check=True)

    # 2. Objective description (before variables, exactly as in OptiMUS main.py lines 55-66)
    obj_res = llm.generate(
        OPTIMUS_PROMPT_OBJECTIVE.format(
            description=desc,
            params=json.dumps(params_meta, indent=2, ensure_ascii=False),
        ),
        system=SAC_SYSTEM,
    )
    obj_desc = extract_delimited(obj_res).replace("OBJECTIVE:", "").strip() or "Optimize the stated objective"

    # 3. Constraints description
    cons_texts = extract_constraints_common(desc, params_meta, {}, llm, check=True)

    # 4. LaTeX constraint formulations + dynamic NEW VARIABLES & AUXILIARY CONSTRAINTS (OptiMUS core)
    vars_meta: dict = {}
    formulated_constraints: list[dict] = []
    for c_txt in cons_texts:
        res = llm.generate(
            OPTIMUS_PROMPT_CONSTRAINT_MODEL.format(
                description=desc,
                params=json.dumps(params_meta, indent=2, ensure_ascii=False),
                vars=json.dumps(vars_meta, indent=2, ensure_ascii=False),
                constraint=c_txt,
            ),
            system=SAC_SYSTEM,
        )
        try:
            parsed = extract_json_dict_loose(res)
            form = str(parsed.get("FORMULATION") or c_txt)
            new_vars = parsed.get("NEW VARIABLES") or {}
            aux_cons = parsed.get("AUXILIARY CONSTRAINTS") or []
            if isinstance(new_vars, dict):
                for sym, vinfo in new_vars.items():
                    if not isinstance(vinfo, dict):
                        continue
                    ident = re.sub(r"\W+", "_", str(sym)).strip("_") or "x"
                    if ident[0].isdigit():
                        ident = "V_" + ident
                    if ident not in vars_meta:
                        vt = str(vinfo.get("type") or "continuous").lower()
                        vt = "BINARY" if "bin" in vt else ("INTEGER" if "int" in vt else "CONTINUOUS")
                        vars_meta[ident] = {
                            "shape": parse_shape_list(vinfo.get("shape", [])),
                            "type": vt,
                            "definition": str(vinfo.get("definition") or ident),
                        }
            formulated_constraints.append({"description": c_txt, "formulation": form, "code": ""})
            if isinstance(aux_cons, list):
                for ac in aux_cons:
                    if str(ac).strip():
                        formulated_constraints.append(
                            {"description": "auxiliary constraint", "formulation": str(ac).strip(), "code": ""}
                        )
        except Exception:
            formulated_constraints.append({"description": c_txt, "formulation": c_txt, "code": ""})

    # If no variables were introduced during constraint modeling (e.g. unconstrained or parse miss), extract vars fallback
    if not vars_meta:
        from .sacopt_runner import extract_variables_common
        vars_meta = extract_variables_common(desc, params_meta, llm, check=False)

    # 5. LaTeX objective formulation
    obj_form_res = llm.generate(
        OPTIMUS_PROMPT_OBJECTIVE_MODEL.format(
            description=desc,
            params=json.dumps(params_meta, indent=2, ensure_ascii=False),
            vars=json.dumps(vars_meta, indent=2, ensure_ascii=False),
            objective=obj_desc,
        ),
        system=SAC_SYSTEM,
    )
    obj_form = extract_delimited(obj_form_res) or obj_desc
    objective_obj = {"description": obj_desc, "formulation": obj_form}

    # 6. Per-component Gurobi target code (`target_code.py`)
    for c in formulated_constraints:
        r = llm.generate(
            PROMPT_DATA2MODEL_CONSTRAINT.format(
                solver="gurobipy",
                description=desc,
                params=json.dumps(params_meta, indent=2, ensure_ascii=False),
                vars=json.dumps(vars_meta, indent=2, ensure_ascii=False),
                constraint=json.dumps({"description": c["description"], "formulation": c["formulation"]}, ensure_ascii=False),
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
            objective=json.dumps(objective_obj, ensure_ascii=False),
            directions=DIRECTIONS,
        ),
        system=SAC_SYSTEM,
    )
    obj_code = re.sub(r"^CODE\s*", "", extract_delimited(obj_r), flags=re.IGNORECASE).strip()

    # 7. Assemble & execute_and_debug (up to 3 tries)
    assembled = assemble_gurobi_code(params_meta, vars_meta, formulated_constraints, obj_code)
    final_code, last_exec, debug_rounds = execute_and_debug_gurobi(
        work, qid, desc, assembled, data_vals, llm, max_tries=3, solver_limit=solver_limit
    )

    return {
        "case_id": qid,
        "method": "optimus",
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
            "n_constraints": len(formulated_constraints),
            "debug_rounds": debug_rounds,
        },
        "usage": llm.usage_dict(),
    }
