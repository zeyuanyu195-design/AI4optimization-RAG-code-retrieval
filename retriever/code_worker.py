"""Separate-process code construction and controlled HiGHS solving."""
import ast
import json
import sys
from pathlib import Path

# -I removes the script directory from sys.path. Only the trusted package is added.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import runtime as rt

SAFE_NAMES = {'range', 'len', 'sum', 'min', 'max', 'abs', 'round', 'int', 'float', 'str',
              'enumerate', 'zip', 'list', 'tuple', 'dict', 'set', 'sorted', 'any', 'all'}
METHODS = {'append', 'extend', 'items', 'keys', 'values', 'get', 'update', 'copy', 'split', 'strip', 'replace', 'startswith', 'endswith'}
BANNED = (ast.Import, ast.ImportFrom, ast.ClassDef, ast.AsyncFunctionDef, ast.Await,
          ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal, ast.While, ast.With,
          ast.AsyncWith, ast.Try, ast.Raise, ast.Lambda, ast.Delete)


def bounded_range(*args):
    result = range(*args)
    if len(result) > 20000:
        raise ValueError('range exceeds model construction limit')
    return result


def construct(code, input_manifest=None):
    if len(code) > 2000000:
        raise ValueError('Code exceeds size limit')
    tree = ast.parse(code)
    body = [node for node in tree.body if not (isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str))]
    if len(body) != 1 or not isinstance(body[0], ast.FunctionDef) or body[0].name != 'build_model':
        raise ValueError('Return one function named build_model')
    function = body[0]
    if function.decorator_list or function.returns or function.args.args or function.args.posonlyargs or function.args.kwonlyargs or function.args.vararg or function.args.kwarg:
        raise ValueError('build_model must have no arguments, annotations or decorators')
    nodes = list(ast.walk(tree))
    if len(nodes) > 200000:
        raise ValueError('Code AST exceeds limit')
    for node in nodes:
        if isinstance(node, BANNED) or (isinstance(node, ast.FunctionDef) and node is not function):
            raise ValueError('Unsupported Python construct: ' + type(node).__name__)
        if isinstance(node, ast.Name) and node.id.startswith('__'):
            raise ValueError('Dunder access is not allowed')
        if isinstance(node, ast.Attribute) and node.attr not in METHODS:
            raise ValueError('Unsupported attribute: ' + node.attr)
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id not in SAFE_NAMES | ({'read_csv', 'read_csv_rows', 'read_json', 'parse_literal'} if input_manifest else set()):
                raise ValueError('Unsupported call: ' + node.func.id)
            if not isinstance(node.func, (ast.Name, ast.Attribute)):
                raise ValueError('Indirect calls are not allowed')
    import builtins
    safe = {name: getattr(builtins, name) for name in SAFE_NAMES}
    safe['range'] = bounded_range
    namespace = {'__builtins__': safe}
    if input_manifest:
        from public_inputs import loaders
        namespace.update(loaders(input_manifest))
    exec(compile(tree, '<generated-model>', 'exec'), namespace)
    model = namespace['build_model']()
    if not isinstance(model, dict):
        raise ValueError('build_model must return a model dictionary')
    # Enforce finite JSON serialization before passing data to the solver.
    json.dumps(model, allow_nan=False)
    return model


def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('stage', choices=['build', 'solve'])
    p.add_argument('input', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--limit', type=float, default=1800)
    p.add_argument('--input-manifest', type=Path)
    a = p.parse_args()
    try:
        if a.stage == 'build':
            result = {'ok': True, 'model': construct(a.input.read_text(encoding='utf8'), a.input_manifest)}
        else:
            result = {'ok': True, 'solver': rt.solve(rt.read(a.input), a.limit)}
    except Exception as exc:
        result = {'ok': False, 'error_type': type(exc).__name__, 'error': str(exc)[:600]}
    rt.save(a.output, result)


if __name__ == '__main__':
    main()
