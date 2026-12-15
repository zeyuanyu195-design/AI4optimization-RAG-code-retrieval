"""Reference-assisted diagnosis after an R3 run. This module is never part of selection.

Each trial tests one hypothesis against an independent copy of the frozen candidate.
An observed score improvement is diagnostic evidence and still requires semantic review.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import csv
import hashlib
import io
import json
import math
import operator
from pathlib import Path
import re

from .adapter import ModelClient, evaluate, make_provider
from .data import RUNS, base_request, dump, read
from .diagnose import BLIND_PROMPT, SINGLE_PATCH_PROMPT, STAGES, digest, replace_once
from .solve_review import remaining_budget

WORK = RUNS["miplib"]
PUBLIC_ERRORS = {"invalid_code", "invalid_model", "solver_error", "solver_wall_timeout",
                 "unsupported_model", "code_build_timeout", "time_limit"}
PATCH = SINGLE_PATCH_PROMPT + """
Test one concrete hypothesis against the question, input schema and modelling plan.
The reference is for diagnosis only. Do not encode its value, force infeasibility,
patch in the gap, or fit constants. Explain a falsifiable prediction for the change
in expected, and a concrete violated requirement in counterexample. Use previous
trial outcomes to choose a different test. Every patch must apply to original_code."""


def _snapshot(run):
    """Require a complete, consistent score table and all selected artifacts before any call."""
    files = {}

    def take(path):
        if not path.resolve().is_relative_to(run):
            raise ValueError("Artifact outside the frozen run")
        data = path.read_bytes()
        files[str(path.relative_to(run))] = hashlib.sha256(data).hexdigest()
        return data

    meta = json.loads(take(run / "summary.json"))
    if meta.get("complete") is not True or type(meta.get("n")) is not int or meta["n"] < 1:
        raise ValueError("A complete scored run is required")
    scores = list(csv.DictReader(io.StringIO(take(run / "scores.csv").decode("utf-8-sig"))))
    if len(scores) != meta["n"]:
        raise ValueError("Incomplete score table")
    records = {}
    for row in scores:
        q = row["case_id"]
        if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", q) or q.casefold() in records:
            raise ValueError("Invalid or duplicate case ID")
        folder = run / "cases" / q
        result = json.loads(take(folder / "selected/result.json"))
        answer = row["selected_correct"].strip().lower()
        if (answer not in {"0", "1", "true", "false"} or result.get("case_id") != q
                or result.get("correct") is not (answer in {"1", "true"})):
            raise ValueError(f"Inconsistent selected result for {q}")
        # Keep raw-byte hashes while normalizing Windows newlines for exact snippet matching.
        code = take(folder / "selected/generation.py").decode("utf-8-sig").replace("\r\n", "\n")
        context = {}
        for name in ("steps", "initial_plan", "plan", "references", "pair/decision"):
            path = folder / f"{name}.json"
            if path.is_file():
                context[name] = take(path).decode("utf-8-sig")[:10000]
        records[q.casefold()] = (q, code, result, context)
    return files, {q: (code, result, context) for q, code, result, context in records.values()}


def _check_snapshot(run, files):
    if any(hashlib.sha256((run / f).read_bytes()).hexdigest() != sha for f, sha in files.items()):
        raise ValueError("The frozen run changed during diagnosis")


def _observation(record):
    solver = record.get("solver") or {}
    info = {k: solver.get(k) for k in ("solver_status", "optimal", "vector_valid", "objective", "elapsed_seconds")}
    if record.get("status") in PUBLIC_ERRORS:
        info.update(error_type=record["status"], error=str(record.get("error") or record.get("reason") or "")[:1000])
    return info


OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod}


def _constant(node):
    """Fold simple literal expressions without evaluating candidate Python."""
    try:
        if isinstance(node, ast.Constant) and type(node.value) in (float, int, str):
            return float(node.value)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            return _constant(node.operand) * (-1 if isinstance(node.op, ast.USub) else 1)
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](_constant(node.left), _constant(node.right))
    except (ValueError, ArithmeticError):
        pass
    return math.nan


def check_patch(original, candidate, gold):
    """Conservative tripwire for direct/constant-folded numeric answer injection."""
    tree = ast.parse(candidate)
    if gold is None:
        return
    target = float(gold)

    def matches(value):
        return math.isfinite(value) and abs(abs(value) - abs(target)) <= max(.01, 1e-6 * abs(target))

    def hits(root):
        counts = Counter()
        for n in ast.walk(root):
            if matches(_constant(n)):
                counts["target"] += 1
            if isinstance(n, ast.Dict):
                for key, value in zip(n.keys, n.values):
                    if isinstance(key, ast.Constant) and key.value in ("constant", "objective", "offset"):
                        if matches(_constant(value)):
                            counts["fixed_objective"] += 1
        return counts

    try:
        previous = hits(ast.parse(original))
    except SyntaxError:
        previous = Counter()
    if hits(tree) - previous:
        raise ValueError("Possible hardcoded reference objective")


def _call(client, stage, prompt, data):
    client.stage = stage
    reply = client(prompt, json.dumps(data, ensure_ascii=False, allow_nan=False))
    if not isinstance(reply, dict):
        raise ValueError("Expected a JSON object")
    return reply


def _trials(work, folder, public, context, blind, ref, client, trials, solver_limit, build_limit, history):
    q, original = public["case_id"], public["code"]
    seen = {digest(original)}
    left = solver_limit
    for i in range(1, trials + 1):
        if left <= 0:
            break
        turn = folder / f"trial_{i}"
        proposal = _call(client, f"diagnosis_trial_{i}", PATCH, {
            "question": public["question"], "original_code": original, "taxonomy": STAGES,
            "original_solver": public["solver"], "blind_assessment": blind, "evidence": ref,
            "modelling_context": context, "prior_independent_trials": history,
        })
        dump(turn / "proposal.json", proposal)
        stage = proposal.get("stage")
        entry = {"trial": i, "reason": proposal.get("reason"), "stage": stage if isinstance(stage, str) and stage in STAGES else None}
        history.append(entry)
        if proposal.get("action") == "abstain":
            entry.update(outcome="abstained")
            break
        try:
            code, line = replace_once(original, proposal)
            check_patch(original, code, ref["gold"])
            if digest(code) in seen:
                raise ValueError("Duplicate trial")
        except (SyntaxError, ValueError, RecursionError) as exc:
            entry.update(outcome="rejected", error=str(exc)[:400])
            continue
        seen.add(digest(code))
        turn.joinpath("patched.py").write_text(code, encoding="utf-8")
        # Share the diagnostic solve budget across hypotheses, including timeouts.
        limit = max(1, left // (trials - i + 1))
        result = evaluate(work, q, code, turn / "sandbox", solver_limit=limit, build_limit=build_limit)
        left = remaining_budget(result, left, limit)
        dump(turn / "trial_result.json", result)
        entry.update(line=line, counterexample=proposal["counterexample"], expected=proposal["expected"],
                     status=result["status"], solver=_observation(result), solver_limit=limit,
                     outcome="reference_match_needs_review" if result["correct"] else "trial_failed")
        if result["correct"]:
            break


def diagnose(run_dir, out, *, work=WORK, cases=None, trials=3, solver_limit=3600, build_limit=60, client_factory=None):
    """Freeze all blind assessments first. Only a supplied factory enables reference-assisted testing."""
    run, out, work = (Path(p).resolve() for p in (run_dir, out, work))
    if min(trials, solver_limit, build_limit) < 1:
        raise ValueError("Positive trial count and limits required")
    if any(out.is_relative_to(p) or p.is_relative_to(out) for p in (run, work)):
        raise ValueError("Use an independent diagnosis directory")
    files, records = _snapshot(run)
    failed = {q for q, (_, record, _) in records.items() if not record["correct"]}
    selected = sorted(failed if cases is None else set(cases))
    if not set(selected) <= failed:
        raise ValueError("Select only incorrect cases from this run")
    out.mkdir(parents=True, exist_ok=False)
    dump(out / "frozen_run.json", {"run": str(run), "files": files, "cases": selected})
    reports, prepared = {}, {}
    for q in selected:
        code, result, context = records[q]
        folder = out / "cases" / q
        public = {"case_id": q, "question": base_request(work, q)["messages"][1]["content"],
                  "code": code, "solver": _observation(result), "taxonomy": STAGES,
                  "modelling_context": context}
        dump(folder / "blind.json", public)
        report = reports[q] = {"case_id": q, "original_hash": digest(code), "status": result.get("status"),
                              "outcome": "prepared", "primary_stage": None, "trials": []}
        if client_factory is None:
            continue
        try:
            client = client_factory(out / "api" / q)
            client.case_id = q
            blind = _call(client, "diagnosis_blind", BLIND_PROMPT, public)
            dump(folder / "blind_response.json", blind)
            report["primary_stage"] = next((h["stage"] for h in blind.get("hypotheses", [])
                                            if isinstance(h, dict) and h.get("stage") in STAGES), None)
            prepared[q] = (public, blind, client)
        except Exception as exc:
            report.update(outcome="blind_error", error_type=type(exc).__name__)

    _check_snapshot(run, files)
    if prepared:
        refs = {r["id"]: r for r in read(work / "inputs/test_set.json")}
        for q, (public, blind, client) in prepared.items():
            report, folder = reports[q], out / "cases" / q
            _, result, context = records[q]
            item = refs[q]
            kind = item.get("reference_kind", "finite_objective")
            gold = None if kind == "infeasible" else float(item["gold"])
            if kind not in ("infeasible", "finite_objective") or (gold is not None and not math.isfinite(gold)):
                raise ValueError("Invalid reference")
            ref = dict(reference_kind=kind, gold=gold, status=result["status"], selected_source=result.get("selected_source"))
            dump(folder / "offline_evidence.json", ref)
            try:
                history = report["trials"]
                _trials(work, folder, public, context, blind, ref, client,
                        trials, solver_limit, build_limit, history)
                report["outcome"] = history[-1]["outcome"]
                if report["outcome"] == "reference_match_needs_review":
                    report["matched_stage"] = history[-1]["stage"]
            except Exception as exc:
                report.update(outcome="trial_error", error_type=type(exc).__name__)
            report["hypothesis_stage"] = next((a["stage"] for a in history if a["stage"]), None)

    _check_snapshot(run, files)
    for q, report in reports.items():
        dump(out / "cases" / q / "summary.json", report)
    results = list(reports.values())
    summary = dict(offline_only=True, source_cases=len(records), source_errors=len(failed), n=len(results),
                   mode="reference_assisted" if client_factory else "prepared", taxonomy=STAGES,
                   primary_stages=Counter(r["primary_stage"] or "unclassified" for r in results),
                   reference_hypotheses=Counter(r.get("hypothesis_stage") or "unclassified" for r in results),
                   sandbox_tests_by_stage=Counter(a["stage"] for r in results for a in r["trials"] if "status" in a),
                   matched_stages_needing_review=Counter(r["matched_stage"] for r in results if "matched_stage" in r),
                   outcomes=Counter(r["outcome"] for r in results), cases=results)
    dump(out / "summary.json", summary)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True, help="A new directory outside the run and dataset")
    parser.add_argument("--benchmark", choices=tuple(RUNS), default="miplib", help="Benchmark workspace matching --run-dir")
    parser.add_argument("--cases", nargs="+")
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--solver-limit", type=int, default=3600, help="Total diagnostic solver seconds per case")
    parser.add_argument("--build-limit", type=int, default=60)
    parser.add_argument("--online", action="store_true", help="Enable model calls with reference evidence and sandbox trials")
    parser.add_argument("--provider", choices=("deepseek", "maas"), default="deepseek")
    parser.add_argument("--key-file", type=Path)
    parser.add_argument("--model")
    parser.add_argument("--effort", choices=("low", "high", "disabled"), default="high")
    args = parser.parse_args(argv)
    factory = None
    if args.online:
        if not args.key_file:
            parser.error("--online requires --key-file")
        key = args.key_file.read_text(encoding="utf-8-sig").strip()
        if not key:
            parser.error("Empty API key")
        provider = make_provider(args.provider, key)
        model = args.model or ("deepseek-flash" if args.provider == "deepseek" else "deepseek-v4.1-flash-1017")

        def factory(path):
            return ModelClient(path, args.effort, model, api_workers=1, provider=provider)
    summary = diagnose(args.run_dir, args.out, work=RUNS[args.benchmark], cases=args.cases, trials=args.trials,
                       solver_limit=args.solver_limit, build_limit=args.build_limit, client_factory=factory)
    print(json.dumps({k: v for k, v in summary.items() if k != "cases"}, ensure_ascii=False))
    return int(any("error_type" in r for r in summary["cases"]))


if __name__ == "__main__":
    raise SystemExit(main())
