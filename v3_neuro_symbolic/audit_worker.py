# -*- coding: utf-8 -*-
"""Safe sandboxed execution worker for neuro-symbolic solution & CSV counterexample auditing.
Executes a single function `def audit_model():` with read-only access to declared CSV/JSON files,
plus `SOL` (dict[str, float]) and `REPORTED_OBJ` (float | None), with zero access to gold answers."""
import argparse, ast, builtins, importlib, json, os, pathlib, re, sys, types

V3_DIR = pathlib.Path(__file__).resolve().parents[1] / "v3_miplib_high"
sys.path.insert(0, str(V3_DIR))
import runtime as rt
from public_inputs import loaders

SAFE_NAMES = {
    "range", "len", "sum", "min", "max", "abs", "round", "int", "float", "str", "bool",
    "enumerate", "zip", "list", "tuple", "dict", "set", "sorted", "any", "all", "isinstance",
    "SOL", "REPORTED_OBJ",
}
METHODS = {
    "append", "extend", "items", "keys", "values", "get", "update", "copy", "add",
    "split", "strip", "replace", "startswith", "endswith", "lower", "upper",
}
BANNED = (
    ast.Import, ast.ImportFrom, ast.ClassDef, ast.AsyncFunctionDef, ast.Await,
    ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal, ast.While, ast.With,
    ast.AsyncWith, ast.Lambda, ast.Delete,
)


def bounded_range(*args):
    r = range(*args)
    if len(r) > 200000:
        raise ValueError("range exceeds audit limit")
    return r


def run_audit_relaxed(code: str, sol: dict, reported_obj, input_manifest: str | None, *, pair=None) -> dict:
    from code_worker import (
        BANNED_RELAXED,
        FORBIDDEN_ATTRS_RELAXED,
        FORBIDDEN_NAMES_RELAXED,
        SAFE_NAMES_RELAXED,
        _make_safe_module_registry,
        _parse_tree_relaxed,
    )
    tree = _parse_tree_relaxed(code)
    name = "audit_pair" if pair is not None else "audit_model"
    fn_defs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
    if len(fn_defs) != 1:
        raise ValueError(f"Return one function named {name}()")
    fn = fn_defs[0]
    req_pos = len(fn.args.args) - len(fn.args.defaults)
    req_kw = sum(1 for d in fn.args.kw_defaults if d is None)
    if fn.decorator_list or fn.args.posonlyargs or req_pos > 0 or req_kw > 0:
        raise ValueError(f"{name} must take no required arguments and have no decorators")
    mod_reg = _make_safe_module_registry()
    for node in ast.walk(tree):
        if isinstance(node, BANNED_RELAXED):
            raise ValueError("Unsupported construct: " + type(node).__name__)
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name not in mod_reg and alias.name.split(".")[0] not in mod_reg:
                    raise ValueError("Unsupported import: " + alias.name)
        if isinstance(node, ast.ImportFrom):
            if node.level or not node.module or (node.module not in mod_reg and node.module.split(".")[0] not in mod_reg):
                raise ValueError("Unsupported import")
        if isinstance(node, ast.Name) and (node.id.startswith("__") or node.id in FORBIDDEN_NAMES_RELAXED):
            raise ValueError("Forbidden identifier: " + node.id)
        if isinstance(node, ast.Attribute) and (node.attr.startswith("_") or node.attr in FORBIDDEN_ATTRS_RELAXED):
            raise ValueError("Unsupported attribute: " + node.attr)

    def _safe_import(mname, globals=None, locals=None, fromlist=(), level=0):
        if level != 0:
            raise ImportError("Relative imports forbidden")
        if mname in mod_reg:
            return mod_reg[mname]
        root_m = mname.split(".")[0]
        if root_m in mod_reg:
            return mod_reg[root_m]
        raise ImportError("Unsupported import: " + mname)

    def _audit_range(*args):
        r = range(*args)
        if len(r) > 500000:
            raise ValueError("range exceeds audit limit")
        return r

    safe_b = {k: getattr(builtins, k) for k in SAFE_NAMES_RELAXED if hasattr(builtins, k)}
    safe_b["range"] = _audit_range
    safe_b["__import__"] = _safe_import
    ns = {
        "__builtins__": safe_b,
        "SOL": dict(sol),
        "REPORTED_OBJ": float(reported_obj) if isinstance(reported_obj, (int, float)) else None,
    }
    if input_manifest:
        ns.update(loaders(pathlib.Path(input_manifest)))
    if pair is not None:
        for side in ("A", "B"):
            ns["SOL_" + side] = dict(pair[side]["solution"])
            ns["OBJ_" + side] = pair[side]["objective"]
            ns["STATUS_" + side] = pair[side]["kind"]
    exec(compile(tree, "<audit>", "exec"), ns)
    out = ns[name]()
    if pair is not None:
        if (not isinstance(out, dict) or out.get("verdict") not in ("A", "B", "REPAIR")
                or not isinstance(out.get("issues"), list) or not isinstance(out.get("reason"), str)):
            raise ValueError("Missing pair verdict, reason or issues")
    elif not isinstance(out, dict) or "verified" not in out or "issues" not in out:
        raise ValueError("audit_model() must return {'verified': bool, 'issues': [...]}")
    json.dumps(out, allow_nan=False)
    return out


def run_audit(code: str, sol: dict, reported_obj, input_manifest: str | None, *, pair=None) -> dict:
    if os.environ.get("AI4OPT_RELAXED_SANDBOX") == "1":
        return run_audit_relaxed(code, sol, reported_obj, input_manifest, pair=pair)
    tree = ast.parse(code)
    body = [
        n for n in tree.body
        if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str))
    ]
    name = "audit_pair" if pair is not None else "audit_model"
    if len(body) != 1 or not isinstance(body[0], ast.FunctionDef) or body[0].name != name:
        raise ValueError(f"Return one function named {name}()")
    fn = body[0]
    if fn.args.args or fn.args.kwonlyargs or fn.args.posonlyargs or fn.args.vararg or fn.args.kwarg or fn.decorator_list:
        raise ValueError(f"{name} must take no arguments and have no decorators")
    for node in ast.walk(tree):
        if isinstance(node, BANNED):
            raise ValueError("Unsupported construct: " + type(node).__name__)
        if isinstance(node, ast.Name) and node.id.startswith("__"):
            raise ValueError("Dunder access forbidden")
        if isinstance(node, ast.Attribute) and node.attr not in METHODS:
            raise ValueError("Unsupported attribute: " + node.attr)
        if isinstance(node, ast.Call):
            allowed_calls = SAFE_NAMES | ({"read_csv", "read_csv_rows", "read_json", "parse_literal"} if input_manifest else set())
            if isinstance(node.func, ast.Name) and node.func.id not in allowed_calls:
                raise ValueError("Unsupported call: " + node.func.id)

    safe_b = {k: getattr(builtins, k) for k in SAFE_NAMES if hasattr(builtins, k)}
    safe_b["range"] = bounded_range
    ns = {
        "__builtins__": safe_b,
        "SOL": dict(sol),
        "REPORTED_OBJ": float(reported_obj) if isinstance(reported_obj, (int, float)) else None,
    }
    if input_manifest:
        ns.update(loaders(pathlib.Path(input_manifest)))
    if pair is not None:
        for side in ("A", "B"):
            ns["SOL_" + side] = dict(pair[side]["solution"])
            ns["OBJ_" + side] = pair[side]["objective"]
            ns["STATUS_" + side] = pair[side]["kind"]
    exec(compile(tree, "<audit>", "exec"), ns)
    out = ns[name]()
    if pair is not None:
        if (not isinstance(out, dict) or out.get("verdict") not in ("A", "B", "REPAIR")
                or not isinstance(out.get("issues"), list) or not isinstance(out.get("reason"), str)):
            raise ValueError("Missing pair verdict, reason or issues")
    elif not isinstance(out, dict) or "verified" not in out or "issues" not in out:
        raise ValueError("audit_model() must return {'verified': bool, 'issues': [...]}")
    json.dumps(out, allow_nan=False)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audit_code", type=pathlib.Path)
    ap.add_argument("sol_json", type=pathlib.Path)
    ap.add_argument("output_json", type=pathlib.Path)
    ap.add_argument("--input-manifest", type=str, default=None)
    ap.add_argument("--pair", action="store_true")
    a = ap.parse_args()
    try:
        sdata = rt.read(a.sol_json)
        sol = (sdata.get("solver") or {}).get("solution") or {}
        robj = (sdata.get("solver") or {}).get("objective")
        res = {"ok": True, "audit": run_audit(a.audit_code.read_text(encoding="utf-8"), sol, robj,
                                              a.input_manifest, pair=sdata if a.pair else None)}
    except Exception as e:
        res = {"ok": False, "error_type": type(e).__name__, "error": str(e)[:600]}
    rt.save(a.output_json, res)


if __name__ == "__main__":
    main()
