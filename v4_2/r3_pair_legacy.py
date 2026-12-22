"""Isolated adapter for the helper functions allowed by the original R3 pair prompt."""
from __future__ import annotations

import ast
import builtins
import os
from pathlib import Path
import sys


def _normalize(code: str) -> tuple[str, set[str]]:
    """Nest top-level helpers inside the single function accepted by audit_worker."""
    tree = ast.parse(code)
    body = [node for node in tree.body if not (
        isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, str))]
    if any(not isinstance(node, ast.FunctionDef) for node in body):
        raise ValueError("Expected only audit_pair and helper function definitions")
    entries = [node for node in body if node.name == "audit_pair"]
    if len(entries) != 1:
        raise ValueError("Expected exactly one audit_pair function")
    entry = entries[0]
    names = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef) or node is entry:
            continue
        # The worker also looks up SAFE_NAMES in builtins. Never make any
        # new builtin available by admitting a helper name such as open.
        if (node.name.startswith("__") or hasattr(builtins, node.name)
                or node.decorator_list or node.name == "audit_pair"):
            raise ValueError("Unsafe helper function name or decorator")
        names.add(node.name)
    if len(body) > 1:
        entry.body[:0] = [node for node in body if node is not entry]
        code = ast.unparse(entry)
    return code, names


def main():
    # -I deliberately omits both cwd and the package from the import path.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "v3_neuro_symbolic"))
    import audit_worker as worker

    script, solutions, report = map(Path, sys.argv[1:4])
    manifest = sys.argv[4] if len(sys.argv) == 5 else None
    try:
        raw_text = script.read_text(encoding="utf-8")
        if os.environ.get("AI4OPT_RELAXED_SANDBOX") == "1":
            result = worker.run_audit(raw_text, {}, None, manifest, pair=worker.rt.read(solutions))
        else:
            code, helpers = _normalize(raw_text)
            # This one-shot child still uses the worker's AST rules, restricted
            # builtins, bounded range, hash-checked inputs and output validation.
            worker.SAFE_NAMES.update(helpers)
            worker.SAFE_NAMES.update({
                "Exception", "ValueError", "KeyError", "IndexError", "ZeroDivisionError", "TypeError",
            })
            result = worker.run_audit(code, {}, None, manifest, pair=worker.rt.read(solutions))
        response = {"ok": True, "audit": result}
    except Exception as exc:
        response = {"ok": False, "error_type": type(exc).__name__, "error": str(exc)[:600]}
    worker.rt.save(report, response)


if __name__ == "__main__":
    main()
