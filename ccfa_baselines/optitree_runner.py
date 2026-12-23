"""OptiTree (NeurIPS 2025, Liu et al.) reproduction runner on SenseCore Qwen3-8B.

Faithfully executes OptiTree's official pre-built hierarchical modeling tree search
(`tree_map/ds_tree.jsonl` + `tree_map/ds_tree_mapping.jsonl`), verbatim Interpreter,
Reasoner, and Inspector (`coder`) prompts, and up-to-4-iteration error-debugging loop,
with thread-safe isolated subprocess execution (`gurobipy` + staged public inputs) and
corrected multi-turn `assistant` chat-role history for Qwen3 compatibility.
"""
from __future__ import annotations

import json
from pathlib import Path
import threading
import time

import json_repair

from .common import (
    BaselineLLMClient,
    execute_script_isolated,
    extract_python_code_fence,
    has_public_inputs,
    parse_any_solver_stdout,
)

_TREE_DIR = Path(__file__).resolve().parent / "vendor_optitree" / "tree_map"

# Verbatim prompts from MIRALab-USTC/OptiTree (test.py, template_retrieve.py, template_opt.py)
MILP_PREFIX = """
Let's solve a Mixed Integer Linear Programming (MILP) problem. You will be given a problem description that may include mathematical expressions or only natural language. Your goal is to formulate the problem as a MILP and provide a solution.
Input:
"""

PROMPT_TEMPLATE_SYS = """
You are a mathematical formulator working with a team of optimization experts. The objective is to tackle a complex optimization problem.
"""

PROMPT_TEMPLATE_SUBTYPE = """
You are given a specific problem and its current basic problem type. You are also provided with a list of subtypes for this basic problem type.
Input problem: {input_problem}.
its current basic problem type:{basic_type}

You are given a list of defined subtypes and the description of subtypes: {template_info}.

Your task is to determine if the specific problem belongs to one of the given subtypes.
If it does, return the subtype directly.Importantly, you must return the only subtype verbatim(don't return the description) which is provided in the list.
If it does not, return "subtype not find".

Also, return a boolean value indicating whether the input problem belongs to the defined subtypes.



Return only the final answer in the following JSON format:
```json
{{
    "matching_subtype": "<matching_subtype>",
    "reasoning": "<reasoning_process>",
    "belongs_to_subtypes": <boolean_value>
}}
```
- Note that I'm going to use python json.loads() function to parse the json file, so please make sure the format is correct (don't add ',' before enclosing '}}' or ']' characters.
- Generate the complete json file and don't omit anything.
- Use '```json' and '```' to enclose the json file.
"""

PROMPT_TEMPLATE_ROOT = """
You are given a specific problem . You are also provided with a list of problem_types 

- **Specific Problem**: {specific_problem}
You are given a list of defined problem_type: {list_of_problem_types}.

Your task is to determine if the specific problem belongs to one of the given problem_types.
If it does, return the problem_type directly.Importantly, you must return the problem_type which is provided in the list.
If it does not, return "problem_type not find".


Also, return a boolean value indicating whether the input problem belongs to the defined problem_types.

Return only the final answer in the following JSON format:
```json
{{
    "matching_problem_type": "<matching_probelm_type>",
    "reasoning": "<reasoning_process>",
    "belongs_to_problem_types": <boolean_value>
}}
```
- Note that I'm going to use python json.loads() function to parse the json file, so please make sure the format is correct (don't add ',' before enclosing '}}' or ']' characters.
- Generate the complete json file and don't omit anything.
- Use '```json' and '```' to enclose the json file.
"""

REASON_PROMPT_SYS = """
You are a mathematical formulator working with a team of optimization experts. The objective is to tackle a complex optimization problem.
"""

REASON_PROMPT_USER = """
You are an expert in problem analysis and can apply previous problem-solving approaches to new issues. The user will provide a specific task description and a thought template. Your goal is to analyze the user's task and generate a specific solution based on the thought template. If the instantiated solution involves Python code, only provide the code and let the compiler handle it. If the solution does not involve code, provide a final answer that is easy to extract from the text.
It should be noted that all the python code should be within one code block, the answer should not include more than one code block! And strictly follow the thought-template to instantiate the gurobi code but you should also adjust the input parameter according to the user input!
       
User Input:
{user_input}
Thought template:
{thought_template}

Please analyze the above user task description and thought template, and generate a specific, detailed solution. If the solution involves Python code, only provide the code. If not, provide a clear and extractable final answer.        
"""

INSPECTOR_PROMPT_SYS = """
You are an excellent python programming master who are proficient in analyzing and editing python code, and you are also good at understanding the real-world problem. Your task is:
1. Analyze the given python code
2. Edit the input code to make sure the edited code is correct and could run and solve the problem correctly.  
Your respond should follow the format below:
```python
## Edited code here
```
"""

EXTERNAL_FILE_NOTE = (
    "\nNote: Any declared input CSV/JSON files exist directly in the current working directory "
    "at their declared relative paths; read the complete files from disk rather than hardcoding preview rows."
)


class _ReadOnlyOptiTreeStore:
    def __init__(self, template_path: Path, tree_path: Path):
        self.template_dict: dict[int, dict] = {}
        with template_path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                data = json.loads(line)
                node_id = int(data["id"])
                entry = {k: v for k, v in data.items() if k != "id"}
                self.template_dict[node_id] = entry
        raw_tree = tree_path.read_text(encoding="utf-8")
        self.tree: dict[str, list[int]] = json_repair.loads(raw_tree)

    def resolve_template_id(self, name: str | None, allowed_ids: list[int] | None = None) -> int | None:
        if not name or not isinstance(name, str):
            return None
        cand_ids = allowed_ids if allowed_ids is not None else list(self.template_dict.keys())
        target = name.strip()
        for cid in cand_ids:
            if self.template_dict[cid].get("problem_type") == target:
                return cid
        target_low = target.lower()
        for cid in cand_ids:
            if str(self.template_dict[cid].get("problem_type", "")).strip().lower() == target_low:
                return cid
        return None


_STORE_LOCK = threading.Lock()
_GLOBAL_STORE: _ReadOnlyOptiTreeStore | None = None


def _get_store() -> _ReadOnlyOptiTreeStore:
    global _GLOBAL_STORE
    if _GLOBAL_STORE is None:
        with _STORE_LOCK:
            if _GLOBAL_STORE is None:
                _GLOBAL_STORE = _ReadOnlyOptiTreeStore(
                    _TREE_DIR / "ds_tree.jsonl",
                    _TREE_DIR / "ds_tree_mapping.jsonl",
                )
    return _GLOBAL_STORE


def _parse_json_bool(val) -> bool:
    if isinstance(val, bool):
        return val
    if isinstance(val, (int, float)):
        return val != 0
    if isinstance(val, str):
        return val.strip().lower() in ("true", "yes", "1")
    return False


class _OptiTreeDialogAgent:
    def __init__(self, system_message: str, llm_client: BaselineLLMClient, dialog_round: int = 20):
        self.system_message = [{"role": "system", "content": system_message}]
        self.dialog_round = dialog_round
        self.messages: list[dict] = []
        self.llm = llm_client

    def generate_reply(self, prompt: str, max_ans_tokens: int = 4096) -> str:
        self.messages.append({"role": "user", "content": prompt})
        if len(self.messages) > self.dialog_round:
            self.messages = self.messages[-self.dialog_round:]
        reply = self.llm.chat(self.system_message + self.messages, max_ans_tokens=max_ans_tokens)
        self.messages.append({"role": "assistant", "content": reply})
        return reply


def _template_reduce(
    llm: BaselineLLMClient,
    problem: str,
    basic_type: str,
    sublist,
) -> tuple[str | None, bool]:
    interpreter = _OptiTreeDialogAgent(PROMPT_TEMPLATE_SYS, llm)
    if basic_type == "Mixed Integer Programming":
        inp = PROMPT_TEMPLATE_ROOT.format(
            specific_problem=problem,
            list_of_problem_types=sublist,
        )
        ans = interpreter.generate_reply(inp, max_ans_tokens=1536)
        obj = json_repair.loads(ans)
        if isinstance(obj, dict):
            belongs = _parse_json_bool(obj.get("belongs_to_problem_types"))
            subtype = obj.get("matching_problem_type")
            return (str(subtype) if subtype else None), belongs
        return None, False
    else:
        inp = PROMPT_TEMPLATE_SUBTYPE.format(
            basic_type=basic_type,
            template_info=sublist,
            input_problem=problem,
        )
        ans = interpreter.generate_reply(inp, max_ans_tokens=1536)
        obj = json_repair.loads(ans)
        if isinstance(obj, dict):
            belongs = _parse_json_bool(obj.get("belongs_to_subtypes"))
            subtype = obj.get("matching_subtype")
            return (str(subtype) if subtype else None), belongs
        return None, False


def _retrieve_tree_template(llm: BaselineLLMClient, problem: str) -> tuple[str, bool, dict]:
    store = _get_store()
    curr_id = 0
    current_type = store.template_dict[0]["problem_type"]
    child_ids = [int(cid) for cid in store.tree.get("0", [])]
    root_list = [store.template_dict[cid]["problem_type"] for cid in child_ids if cid in store.template_dict]

    subtype, belongs = _template_reduce(llm, problem, current_type, root_list)
    visited = {0}
    depth = 0
    while belongs and subtype and depth < 32:
        depth += 1
        next_id = store.resolve_template_id(subtype, child_ids)
        if next_id is None or next_id in visited:
            break
        visited.add(next_id)
        curr_id = next_id
        current_type = store.template_dict[curr_id]["problem_type"]
        child_ids = [int(cid) for cid in store.tree.get(str(curr_id), []) if int(cid) in store.template_dict]
        if not child_ids:
            break
        template_info = [
            {
                "problem_type": store.template_dict[cid]["problem_type"],
                "description": store.template_dict[cid]["description"],
            }
            for cid in child_ids
        ]
        subtype, belongs = _template_reduce(llm, problem, current_type, template_info)

    is_leaf = len(store.tree.get(str(curr_id), [])) == 0
    return current_type, is_leaf, store.template_dict[curr_id]


def _execute_optitree_reply(work: Path, qid: str, reply_text: str, timeout: int) -> tuple[str, str | None, dict]:
    code_str = extract_python_code_fence(reply_text)
    if not code_str or ("gurobipy" not in code_str and "import " not in code_str and "model" not in code_str):
        return (
            "An error occurred: No Python code block found in response.",
            None,
            {"status": "no_code", "returncode": -3, "objective": None, "stdout": "", "stderr": "No Python code"},
        )
    exec_res = execute_script_isolated(work, qid, code_str, timeout=timeout)
    if exec_res["returncode"] != 0:
        err_msg = exec_res.get("stderr") or exec_res.get("stdout") or "Runtime error"
        return f"An error occurred: {err_msg}", code_str, exec_res
    out_str = exec_res.get("stdout") or ""
    if not out_str.strip():
        return "", code_str, exec_res
    return out_str, code_str, exec_res


def run_optitree_case(
    work: Path,
    qid: str,
    user_question: str,
    llm: BaselineLLMClient,
    *,
    solver_limit: int = 120,
) -> dict:
    t0 = time.monotonic()
    user_input = MILP_PREFIX + user_question
    if has_public_inputs(work, qid):
        user_input += EXTERNAL_FILE_NOTE

    problem_type, tree_end, thought_template = _retrieve_tree_template(llm, user_input)

    reasoner = _OptiTreeDialogAgent(REASON_PROMPT_SYS, llm)
    coder = _OptiTreeDialogAgent(INSPECTOR_PROMPT_SYS, llm)

    init_prompt = REASON_PROMPT_USER.format(
        user_input=user_input,
        thought_template=thought_template,
    )
    first_reply = reasoner.generate_reply(init_prompt, max_ans_tokens=4096)
    inter_result, inter_code, last_exec = _execute_optitree_reply(work, qid, first_reply, timeout=solver_limit)

    debug_rounds = 0
    while (
        ("An error occurred" in inter_result)
        or (inter_result.strip() == "")
        or (inter_result.strip() == "None")
        or (last_exec.get("status") not in ("optimal", "infeasible"))
    ):
        if debug_rounds > 3:
            break
        err_feedback = inter_result
        if last_exec.get("returncode") == 0 and last_exec.get("status") not in ("optimal", "infeasible"):
            err_feedback = (
                f"{inter_result}\nAn error occurred: Script did not print an extractable optimal objective value "
                "(e.g. `print('Optimal Objective Value:', model.ObjVal)`) or `infeasible`."
            )
        debug_prompt = f"User_input:{user_input}\n{inter_code or ''}\n{err_feedback}\n"
        coder_reply = coder.generate_reply(debug_prompt, max_ans_tokens=4096)
        inter_result, new_code, last_exec = _execute_optitree_reply(work, qid, coder_reply, timeout=solver_limit)
        if new_code:
            inter_code = new_code
        debug_rounds += 1

    # If OptiTree finished without python error, re-verify status/objective cleanly
    if last_exec.get("returncode") == 0 and last_exec.get("status") not in ("optimal", "infeasible"):
        p_kind, p_val = parse_any_solver_stdout(inter_result)
        last_exec["status"] = p_kind
        last_exec["objective"] = p_val

    return {
        "case_id": qid,
        "method": "optitree",
        "status": last_exec.get("status", "unknown"),
        "returncode": last_exec.get("returncode", -1),
        "objective": last_exec.get("objective"),
        "elapsed_seconds": round(time.monotonic() - t0, 4),
        "stdout": last_exec.get("stdout", ""),
        "stderr": last_exec.get("stderr", ""),
        "code": inter_code or "",
        "meta": {
            "problem_type": problem_type,
            "tree_end": tree_end,
            "debug_rounds": debug_rounds,
        },
        "usage": llm.usage_dict(),
    }
