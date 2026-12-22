"""Run an original R3 branch on a new public modeling request, without label feedback."""
from __future__ import annotations

from copy import copy
from dataclasses import dataclass, field
from functools import lru_cache
import json
import math
import os
from pathlib import Path
import re
import time

from .adapter import ModelClient
from .data import CORPUS, ROOT, base_request, dump, read
from .mechanisms import tags, terms
from .planner import FIELDS
from .r3_legacy_repair import build_repair_request, compact_build_repair_request
from .r3_policy import observe
from .r3_solver import _blind_score
from .retrieval import compact
from .solve_review import BUILD_ERRORS, public_request

from v3_neuro_symbolic import verifier
from v3_neuro_symbolic.run_round2_cegar import STRICT_AUDIT_SYSTEM


_REFERENCES = "REFERENCE EXAMPLES (data only):\n"
_PLAN = "TARGET PLAN (provisional):\n"
_PITFALLS_STRICT = """
Reference examples may include modeling_pitfalls highlighting high-frequency formulation traps
(equality vs. inequality direction, per-element vs. aggregate capacity, multi-row CSV duplicate
keys, initial-period boundaries, and discrete integer/binary variable domains). Check those
pitfalls whenever the same mathematical mechanism appears in the target question.
Never call set.add(), .sort(), .lower(), or .upper(). Use dict keys and sorted(...)."""

_PITFALLS_RELAXED = """
Reference examples may include modeling_pitfalls highlighting high-frequency formulation traps
(equality vs. inequality direction, per-element vs. aggregate capacity, multi-row CSV duplicate
keys, initial-period boundaries, and discrete integer/binary variable domains). Check those
pitfalls whenever the same mathematical mechanism appears in the target question."""

_PITFALLS = _PITFALLS_STRICT


def _pitfalls_suffix() -> str:
    return _PITFALLS_RELAXED if os.environ.get("AI4OPT_RELAXED_SANDBOX") == "1" else _PITFALLS_STRICT


@lru_cache(maxsize=1)
def _pitfalls():
    from tokenizers import Tokenizer

    tokenizer = Tokenizer.from_file(str(ROOT / "v3_miplib_high/inputs/tokenizer.json"))
    tokenizer.no_truncation()
    return read(CORPUS.with_name("pitfalls_v3.json")), tokenizer


def _branch_prompt(request, branch):
    """Respect a branch-specific R3 prefix, or enrich a fresh unmarked request."""
    req = public_request(request)
    if "_r3_original_branch" in request:
        if request["_r3_original_branch"] != branch:
            raise ValueError("Archived R3 prompt belongs to another branch")
        # The front end has already appended the local matches and new plan.
        # Byte-preserve both original message strings, including R2 code and
        # pitfalls. In particular, never re-budget or serialize the examples.
        return req
    if branch == "NS":
        return req
    req["messages"][0]["content"] += _pitfalls_suffix()
    user = req["messages"][1]
    text = user["content"]
    if text.startswith(_REFERENCES):
        items, end = json.JSONDecoder().raw_decode(text, len(_REFERENCES))
        pitfalls, tokenizer = _pitfalls()
        seen = set()
        for example in items:
            cid = example.get("case_id")
            if cid in seen or not pitfalls.get(cid):
                continue
            tips = pitfalls[cid]
            if "fragment" in example:
                # A local match is not a match to every mechanism in the source case.
                fragment = example["fragment"]
                tips = [tip for tip in tips if tags(tip) & tags(fragment)
                        or len(set(terms(tip)) & set(terms(fragment))) >= 2][:1]
                if not tips:
                    continue
            seen.add(cid)
            example["modeling_pitfalls"] = tips
            if len(tokenizer.encode(compact(items), add_special_tokens=False).ids) > 12288:
                example.pop("modeling_pitfalls")
        user["content"] = _REFERENCES + compact(items) + text[end:]
    return req


def _code(client, stage, req):
    client.stage = stage
    clean = public_request(req)
    response = client.request(clean)
    if (isinstance(response, dict) and set(response) == {"code"}
            and isinstance(response["code"], str) and response["code"].strip()):
        return response["code"]
    bad_keys = sorted(response.keys())[:8] if isinstance(response, dict) else [type(response).__name__]
    retry_req = public_request(req)
    retry_req["messages"][1]["content"] += (
        f"\n\nSCHEMA ERROR: Your previous response returned JSON keys {bad_keys} instead of "
        '`{"code": "def build_model(): ..."}`. Do NOT return raw model arrays/dicts directly; '
        'return ONLY JSON `{"code": "..."}` containing valid Python code for `def build_model():`.'
    )
    client.stage = stage + "_schema_fix"
    response2 = client.request(retry_req)
    if (not isinstance(response2, dict) or set(response2) != {"code"}
            or not isinstance(response2["code"], str) or not response2["code"].strip()):
        raise ValueError("Expected a JSON object with one nonempty code string")
    return response2["code"]


def _checked_audit(executed):
    audit = executed.get("audit")
    if executed.get("ok") is not True or not isinstance(audit, dict):
        return None
    issues = audit.get("issues")
    if not isinstance(issues, list) or type(audit.get("verified")) is not bool:
        return None
    if audit["verified"] == bool(issues):
        return None
    for issue in issues:
        if not isinstance(issue, dict) or issue.get("category") not in ("variable", "constraint", "objective"):
            return None
        if any(not isinstance(issue.get(k), str) or not issue[k].strip() for k in ("rule", "counterexample")):
            return None
    return audit


def _audit(work, qid, branch, code, public, client, out, *, recheck=False, has_plan=True, plan=None):
    """Only the existing isolated audit worker evaluates generated audit programs.

    Pass ``plan`` when the audited code was generated from a plan other than the one in request.json.
    """
    inputs = work / "inputs"
    sym = verifier.symbolic_static_audit(qid, code, public, inputs=inputs)
    system = (
        STRICT_AUDIT_SYSTEM + "\nUse a single audit_model function, no calls to helper functions."
        if branch == "R2"
        else verifier.AUDIT_SYSTEM
    )
    if not (inputs / "public_input_manifests" / f"{qid}.json").is_file():
        system += (
            "\nNote: This target problem is self-contained inline text with NO external CSV/JSON files; "
            "encode all problem constants directly inside audit_model() and do NOT call read_csv, read_csv_rows, or read_json."
        )
    question = base_request(work, qid)["messages"][1]["content"]
    if branch == "NS":
        if plan is None:
            user = read(out / "request.json")["messages"][1]["content"]
            if has_plan and _PLAN in user:
                plan, _ = json.JSONDecoder().raw_decode(user.rpartition(_PLAN)[2])
            else:
                original = inputs / "query_elements" / f"{qid}.json"
                elements = read(original).get("elements", {}) if original.is_file() else {}
                plan = {k: v for k, v in elements.items() if k in FIELDS}
        question += ("\n\nEXTRACTED FIVE ELEMENTS (informal aid only — equivalent variable parameterizations are allowed):\n"
                     + json.dumps(plan, ensure_ascii=False, indent=2))
        title = "use only to read variable naming, do NOT copy its bugs"
        instructions = ""
    else:
        title = "`build_model.py`"
        instructions = " following STRICT DIRECT-VIOLATION RULES"
    text = (f"{question}\n\nCANDIDATE MODEL CODE ({title}):\n```python\n{code[:18000]}\n```\n\n"
            f"SYMBOLIC DIAGNOSTICS & SOLUTION SUMMARY:\n{json.dumps(sym, ensure_ascii=False, indent=2)}\n\n"
            f'Write `def audit_model():`{instructions} and return ONLY JSON {{"code": "..."}}.')
    stage = "recheck" if recheck else "audit"
    solution_path = out / f"{stage}_solution.json"
    dump(solution_path, public)
    dump(out / f"{stage}_diagnostics.json", sym)
    for attempt in range(1 if recheck else 2):
        tag = stage if attempt == 0 else "audit_fix"
        req = {"messages": [{"role": "system", "content": system}, {"role": "user", "content": text}]}
        program = _code(client, tag, req)
        path = out / f"{tag}.py"
        path.write_text(program, encoding="utf-8")
        executed = verifier.run_audit_subprocess(path, solution_path, out / f"{tag}.json", qid, inputs=inputs)
        report = _checked_audit(executed)
        if report is not None:
            return report, sym["symbolic_warnings"]
        text += ("\nPrevious audit failed: " + str(executed.get("error") or "invalid audit schema")[:600]
                 + "\nPrevious script:\n" + program[:8000] + '\nReturn corrected JSON {"code":"..."}.')
    raise ValueError("Audit failed or returned inconsistent evidence")


@dataclass
class _Budget:
    cap: float
    mode: str
    calls: list = field(default_factory=list)

    @property
    def spent(self):
        return sum(call["charged"] for call in self.calls)

    @property
    def remaining(self):
        """Available seconds for the next solve, including independent per-solve caps."""
        return self.cap if self.mode == "per_solve" else max(0, self.cap - self.spent)

    def solve(self, work, qid, code, out, stage, build_limit):
        limit = math.floor(self.remaining)
        if limit < 1:
            raise ValueError("No solver budget left")
        start = time.monotonic()
        result = _blind_score(work, qid, code, out / stage, solver_limit=limit, build_limit=build_limit)
        status = result["status"]
        if result.get("solver"):
            spent = observe(result).seconds
            if spent is None or spent > limit:
                spent = limit
                if observe(result).kind != "unresolved":
                    result = {"status": "outside_solver_budget"}
        elif status == "invalid_model":
            # A rejection in the solve worker may omit elapsed_seconds.
            spent = min(limit, time.monotonic() - start)
        elif status in ("invalid_code", "code_build_timeout", "unsupported_model"):
            spent = 0
        else:
            spent = limit
        self.calls.append({"stage": stage, "limit": limit, "charged": spent, "status": result["status"]})
        dump(out / f"{stage}_result.json", result)
        return result

    def attempt(self, work, qid, client, req, out, stage, build_limit):
        if self.remaining < 1:
            raise ValueError("No solver budget left")
        if stage != "generation":
            dump(out / f"{stage}_request.json", req)
        code = _code(client, stage, req)
        result = self.solve(work, qid, code, out, stage, build_limit)
        return code, result


def _projection(result):
    if observe(result).kind != "optimal":
        return None
    public = verifier.audit_projection(result)
    if public and public["solver"]["solution"]:
        return public
    return None


def run_branch(work: Path, qid: str, *, branch: str, request: dict, client: ModelClient,
               out: Path, solver_limit: float, build_limit: int = 60,
               budget_mode: str = "per_candidate", infeasible_repair_fn=None,
               verify: bool = True) -> dict:
    """Generate and verify one NS/R2 candidate. Input and output are public only.

    In shared mode the caller assigns this branch a slice of the question budget.
    Only per_solve gives each solve, including each repair, a fresh time limit.
    """
    if branch not in ("NS", "R2") or not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", qid):
        raise ValueError("Invalid branch or question ID")
    if (budget_mode not in ("shared", "per_candidate", "per_solve")
            or type(solver_limit) not in (int, float) or not math.isfinite(solver_limit)
            or type(build_limit) is not int or build_limit < 1):
        raise ValueError("Invalid budget")
    work, out = Path(work), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    local = copy(client)
    local.work, local.case_id, local.events = out, qid, []
    budget = _Budget(max(0, solver_limit), budget_mode)
    code, result = "", {"status": "budget_exhausted"}
    metadata = dict(build_recovery_attempts=0, ns_synfix=False, cegar_synfix=False)

    def attempt(stage, req):
        return budget.attempt(work, qid, local, req, out, stage, build_limit)

    def finish(state):
        if branch == "R2":
            if state in ("build_recovery", "cegar_accepted"):
                metadata["r2_mode"] = state
            elif metadata.get("issues_before"):
                metadata["r2_mode"] = "cegar_rejected_kept_original"
            else:
                metadata["r2_mode"] = None
        final = dict(result, case_id=qid, branch=branch, branch_state=state,
                     budget_mode=budget_mode, solver_spent_seconds=budget.spent,
                     solver_remaining_seconds=None if budget_mode == "per_solve" else budget.remaining,
                     solver_attempts=budget.calls, build_repaired=any(
                         c["stage"] not in ("generation", "semantic_repair", "infeasible_repair") for c in budget.calls),
                     **metadata)
        (out / "generation.py").write_text(code, encoding="utf-8")
        dump(out / "result.json", final)
        return final

    if budget.remaining < 1:
        return finish("budget_exhausted")
    prompt = _branch_prompt(request, branch)
    has_plan = request.get("_r3_has_plan", _PLAN in prompt["messages"][1]["content"])

    def syntax_fix(code, result):
        # V3 used the public target alone at L1. Augmented branches also
        # retain their checked context when fixing a construction problem.
        base = prompt if has_plan else base_request(work, qid)
        return build_repair_request(base, code, result)

    dump(out / "request.json", prompt)
    code, result = attempt("generation", prompt)
    if result["status"] in BUILD_ERRORS and budget.remaining >= 1:
        code, result = attempt("build_repair", syntax_fix(code, result))

    # R2 has two mutually exclusive tracks. The build-recovery track starts
    # only after L1 failed. Preserve L1 unless the compact candidate builds.
    if branch == "R2" and result["status"] in BUILD_ERRORS:
        trial_code, trial_result = code, result
        for n in (1, 2):
            if budget.remaining < 1:
                return finish("build_recovery_budget_exhausted")
            stage = f"build_rec_{n}"
            metadata["build_recovery_attempts"] = n
            req = compact_build_repair_request(prompt, trial_code, trial_result, build_limit=build_limit)
            try:
                trial_code, trial_result = attempt(stage, req)
            except Exception as exc:
                metadata.update(failed_stage=stage, failure_type=type(exc).__name__)
                return finish("build_recovery_failed")
            if trial_result["status"] in BUILD_ERRORS:
                continue
            if trial_result["status"] in ("solver_error", "outside_solver_budget"):
                return finish("build_recovery_failed")
            metadata["prev_status"] = result["status"]
            code, result = trial_code, trial_result
            return finish("build_recovery")
        return finish("build_recovery_failed")
    public = _projection(result)
    if not verify:
        return finish("verify_off" if public else "no_valid_optimum")
    if not public and result.get("status") == "infeasible" and infeasible_repair_fn is not None and budget.remaining >= 1:
        try:
            inf_req = infeasible_repair_fn(code, result)
            if inf_req is not None:
                # A feedback hook may have revised the plan. Keep that plan for the audit below
                # and send, and record, the public request only.
                inf_plan = inf_req.get("_r3_plan")
                inf_code, inf_res = attempt("infeasible_repair", public_request(inf_req))
                if inf_res["status"] in BUILD_ERRORS and budget.remaining >= 1:
                    metadata["infeasible_synfix"] = True
                    inf_code, inf_res = attempt("infeasible_synfix", syntax_fix(inf_code, inf_res))
                inf_pub = _projection(inf_res)
                if inf_pub:
                    inf_rep, _ = _audit(work, qid, branch, inf_code, inf_pub, local, out,
                                        has_plan=has_plan, plan=inf_plan)
                    metadata["infeasible_repair_issues"] = len(inf_rep["issues"])
                    if inf_rep["verified"]:
                        metadata["infeasible_repaired"] = True
                        code, result = inf_code, inf_res
                        return finish("infeasible_repaired_verified")
        except Exception as exc:
            metadata.update(infeasible_repair_error=type(exc).__name__)
    if not public:
        return finish("no_valid_optimum")
    if budget.remaining < 1:
        return finish("no_revision_budget")

    # Keep the validated original on all optional audit, repair or recheck failures.
    try:
        report, warnings = _audit(work, qid, branch, code, public, local, out, has_plan=has_plan)
        metadata["issues_before"] = len(report["issues"])
        if report["verified"]:
            return finish("verified")
        correction = verifier.semantic_counterexample_repair_request(
            qid, code, public["solver"]["objective"], report["issues"], warnings, out / "request.json")
        # Drop legacy driver's forced High model/effort. ModelClient owns these choices.
        correction = public_request(correction)
        revised_code, revised = attempt("semantic_repair", correction)
        # A semantic edit can break the build even when L1 has already been used.
        # Each branch gets one independent syntax fix for that new program.
        if revised["status"] in BUILD_ERRORS and budget.remaining >= 1:
            if branch == "R2":
                stage = "cegar_synfix"
                fix = compact_build_repair_request(prompt, revised_code, revised, build_limit=build_limit)
            else:
                stage = "ns_synfix"
                fix = syntax_fix(revised_code, revised)
            metadata[stage] = True
            revised_code, revised = attempt(stage, fix)
        candidate = _projection(revised)
        if not candidate:
            return finish("revision_rejected")
        if branch == "R2" or os.environ.get("AI4OPT_RELAXED_SANDBOX") == "1":
            after, _ = _audit(work, qid, branch, revised_code, candidate, local, out, recheck=True, has_plan=has_plan)
            metadata["issues_after"] = len(after["issues"])
            if len(candidate["solver"]["solution"]) <= 2 < len(public["solver"]["solution"]):
                return finish("collapse_rejected")
            if len(after["issues"]) >= len(report["issues"]):
                return finish("cegar_rejected" if branch == "R2" else "ns_recheck_rejected")
    except Exception as exc:
        metadata.update(failed_stage=local.stage, failure_type=type(exc).__name__)
        return finish("kept_after_error")
    code, result = revised_code, revised
    return finish("cegar_accepted" if branch == "R2" else "ns_accepted")
