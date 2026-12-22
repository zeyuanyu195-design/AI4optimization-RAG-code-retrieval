"""Separate-process code construction and controlled HiGHS solving."""
import ast
import builtins
import importlib
import json
import math
import os
import re
import sys
import types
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

SAFE_NAMES_RELAXED = SAFE_NAMES | {
    'bool', 'frozenset', 'reversed', 'next', 'map', 'filter', 'pow', 'divmod',
    'chr', 'ord', 'repr', 'hash', 'slice', 'isinstance', 'issubclass', 'callable',
    'iter', 'format', 'Exception', 'ValueError', 'TypeError', 'KeyError',
    'IndexError', 'ZeroDivisionError', 'StopIteration', 'RuntimeError',
    'ArithmeticError', 'LookupError',
}
FORBIDDEN_NAMES_RELAXED = {
    'eval', 'exec', 'compile', 'open', '__import__', 'input', 'breakpoint',
    'globals', 'locals', 'vars', 'getattr', 'setattr', 'delattr', 'dir',
    'type', 'super', 'memoryview', 'classmethod', 'staticmethod', 'property',
    'help', 'exit', 'quit',
}
FORBIDDEN_ATTRS_RELAXED = {
    'gi_frame', 'gi_code', 'cr_frame', 'ag_frame', 'tb_frame', 'tb_next',
    'f_back', 'f_builtins', 'f_globals', 'f_locals', 'f_code', 'mro',
}
BANNED_RELAXED = (
    ast.AsyncFunctionDef, ast.Await, ast.Yield, ast.YieldFrom,
    ast.Global, ast.With, ast.AsyncWith,
)
SAFE_COMPUTE_MODULES = {
    'math', 'collections', 'itertools', 'functools', 'operator', 'heapq',
    'bisect', 'copy', 're', 'statistics', 'decimal', 'fractions', 'string',
    'typing', 'numbers', 'cmath',
}
TOLERATED_STUB_MODULES = {'csv', 'pandas', 'scipy', 'pulp', 'highspy'}
SAFE_NUMPY_ATTRS = (
    'inf', 'nan', 'pi', 'e', 'array', 'asarray', 'zeros', 'ones', 'full', 'empty',
    'arange', 'linspace', 'eye', 'diag', 'sum', 'prod', 'min', 'max', 'amin', 'amax',
    'abs', 'mean', 'std', 'median', 'dot', 'matmul', 'outer', 'inner', 'transpose',
    'reshape', 'ravel', 'concatenate', 'stack', 'vstack', 'hstack', 'where', 'clip',
    'round', 'floor', 'ceil', 'sqrt', 'log', 'log2', 'log10', 'exp', 'sin', 'cos',
    'tan', 'maximum', 'minimum', 'isfinite', 'isnan', 'isinf', 'all', 'any',
    'allclose', 'isclose', 'unique', 'sort', 'argsort', 'argmin', 'argmax',
    'float64', 'float32', 'int64', 'int32', 'bool_', 'ndarray',
)


def bounded_range(*args):
    result = range(*args)
    if len(result) > 20000:
        raise ValueError('range exceeds model construction limit')
    return result


def bounded_range_relaxed(*args):
    result = range(*args)
    if len(result) > 500000:
        raise ValueError('range exceeds model construction limit')
    return result


def _parse_tree_relaxed(code: str) -> ast.Module:
    try:
        return ast.parse(code)
    except SyntaxError:
        cand1 = re.sub(r'\\[ \t]+(?=\r?\n)', r'\\', code)
        if cand1 != code:
            try:
                return ast.parse(cand1)
            except SyntaxError:
                pass
        if '\\n' in code:
            cand2 = (
                code.replace('\\r\\n', '\n')
                .replace('\\n', '\n')
                .replace('\\t', '\t')
                .replace('\\"', '"')
                .replace("\\'", "'")
            )
            try:
                return ast.parse(cand2)
            except SyntaxError:
                pass
        raise


def _make_safe_module_registry() -> dict[str, types.ModuleType]:
    reg: dict[str, types.ModuleType] = {}
    for mname in SAFE_COMPUTE_MODULES:
        try:
            reg[mname] = importlib.import_module(mname)
        except ImportError:
            pass
    if 'collections' in reg and hasattr(reg['collections'], 'abc'):
        reg['collections.abc'] = reg['collections'].abc

    # Pure in-memory JSON helpers only (no load/dump on file handles)
    jmod = types.ModuleType('json')
    jmod.loads = json.loads
    jmod.dumps = json.dumps
    reg['json'] = jmod

    try:
        import numpy as _np
        np_mod = types.ModuleType('numpy')
        for attr in SAFE_NUMPY_ATTRS:
            if hasattr(_np, attr):
                setattr(np_mod, attr, getattr(_np, attr))
        reg['numpy'] = np_mod
    except ImportError:
        np_stub = types.ModuleType('numpy')
        np_stub.inf = math.inf
        np_stub.nan = math.nan
        np_stub.pi = math.pi
        np_stub.e = math.e
        reg['numpy'] = np_stub

    for stub_name in TOLERATED_STUB_MODULES:
        smod = types.ModuleType(stub_name)
        def _blocked_io(*_a, _sn=stub_name, **_kw):
            raise RuntimeError(f'Direct {_sn} file/solver calls are disabled inside build_model; use read_csv/read_csv_rows/read_json and return the model dict')
        for fn_attr in ('read_csv', 'read_json', 'read_excel', 'reader', 'DictReader', 'LpProblem', 'Highs', 'milp', 'linprog'):
            setattr(smod, fn_attr, _blocked_io)
        reg[stub_name] = smod
    return reg


def _normalize_model_dict(model: dict) -> dict:
    if 'unsupported' in model:
        return model
    if isinstance(model.get('variables'), list):
        for v in model['variables']:
            if not isinstance(v, dict):
                continue
            if 'name' in v and not isinstance(v['name'], str):
                v['name'] = str(v['name'])
            if isinstance(v.get('type'), str):
                t = v['type'].strip().lower()
                v['type'] = {
                    'bin': 'binary', 'bool': 'binary', 'boolean': 'binary',
                    'int': 'integer', 'cont': 'continuous', 'real': 'continuous', 'float': 'continuous',
                }.get(t, t)
            v.setdefault('lb', None)
            v.setdefault('ub', None)
            if isinstance(v.get('lb'), (int, float)) and not isinstance(v['lb'], bool) and math.isinf(v['lb']) and v['lb'] < 0:
                v['lb'] = None
            if isinstance(v.get('ub'), (int, float)) and not isinstance(v['ub'], bool) and math.isinf(v['ub']) and v['ub'] > 0:
                v['ub'] = None
            if v.get('type') == 'binary':
                if v.get('lb') is None:
                    v['lb'] = 0
                if v.get('ub') is None:
                    v['ub'] = 1

    if isinstance(model.get('objective'), dict):
        ob = model['objective']
        if isinstance(ob.get('sense'), str):
            s = ob['sense'].strip().lower()
            ob['sense'] = {
                'minimize': 'min', 'minimise': 'min', 'minimum': 'min',
                'maximize': 'max', 'maximise': 'max', 'maximum': 'max',
            }.get(s, s)
        if ob.get('constant') is None:
            ob['constant'] = 0
        if isinstance(ob.get('coefficients'), dict):
            ob['coefficients'] = {(k if isinstance(k, str) else str(k)): val for k, val in ob['coefficients'].items()}

    if isinstance(model.get('constraints'), list):
        for idx, r in enumerate(model['constraints']):
            if not isinstance(r, dict):
                continue
            if r.get('name') is None:
                r['name'] = f'c_{idx}'
            elif not isinstance(r['name'], str):
                r['name'] = str(r['name'])
            if isinstance(r.get('sense'), str):
                cs = r['sense'].strip().lower()
                r['sense'] = {
                    '==': '=', 'eq': '=',
                    'leq': '<=', 'le': '<=', '≤': '<=',
                    'geq': '>=', 'ge': '>=', '≥': '>=',
                }.get(cs, cs)
            if isinstance(r.get('coefficients'), dict):
                r['coefficients'] = {(k if isinstance(k, str) else str(k)): val for k, val in r['coefficients'].items()}
    return model


def construct_relaxed(code: str, input_manifest=None):
    if len(code) > 2000000:
        raise ValueError('Code exceeds size limit')
    tree = _parse_tree_relaxed(code)
    fn_defs = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'build_model']
    if len(fn_defs) != 1:
        raise ValueError('Return one function named build_model')
    function = fn_defs[0]
    req_pos = len(function.args.args) - len(function.args.defaults)
    req_kw = sum(1 for d in function.args.kw_defaults if d is None)
    if function.decorator_list or function.args.posonlyargs or req_pos > 0 or req_kw > 0:
        raise ValueError('build_model must take zero required arguments and have no decorators')

    for stmt in tree.body:
        if isinstance(stmt, (ast.FunctionDef, ast.Import, ast.ImportFrom, ast.Assign, ast.AnnAssign, ast.Pass)):
            continue
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            continue
        raise ValueError('Unsupported top-level statement: ' + type(stmt).__name__)

    nodes = list(ast.walk(tree))
    if len(nodes) > 300000:
        raise ValueError('Code AST exceeds limit')

    mod_reg = _make_safe_module_registry()
    for node in nodes:
        if isinstance(node, BANNED_RELAXED):
            raise ValueError('Unsupported Python construct: ' + type(node).__name__)
        if isinstance(node, ast.ClassDef) and (node.bases or node.keywords or node.decorator_list):
            raise ValueError('Classes with inheritance or decorators are not allowed')
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_m = alias.name.split('.')[0]
                if alias.name not in mod_reg and root_m not in mod_reg:
                    raise ValueError('Unsupported import: ' + alias.name)
        if isinstance(node, ast.ImportFrom):
            if node.level or not node.module:
                raise ValueError('Relative imports are not allowed')
            root_m = node.module.split('.')[0]
            if node.module not in mod_reg and root_m not in mod_reg:
                raise ValueError('Unsupported import: ' + node.module)
            for alias in node.names:
                if alias.name == '*' or alias.name.startswith('_'):
                    raise ValueError('Wildcard or private import is not allowed')
        if isinstance(node, ast.Name):
            if node.id.startswith('__') or node.id in FORBIDDEN_NAMES_RELAXED:
                raise ValueError('Forbidden identifier: ' + node.id)
        if isinstance(node, ast.Attribute):
            if node.attr.startswith('_') or node.attr in FORBIDDEN_ATTRS_RELAXED:
                raise ValueError('Unsupported private/frame attribute: ' + node.attr)

    def _safe_import(name, globals=None, locals=None, fromlist=(), level=0):
        if level != 0:
            raise ImportError('Relative imports are not allowed')
        if name in mod_reg:
            mod = mod_reg[name]
            if fromlist:
                for item in fromlist:
                    if str(item).startswith('_'):
                        raise ImportError('Private import blocked')
            return mod
        root_m = name.split('.')[0]
        if root_m in mod_reg:
            return mod_reg[root_m]
        raise ImportError('Unsupported import: ' + name)

    safe = {name: getattr(builtins, name) for name in SAFE_NAMES_RELAXED if hasattr(builtins, name)}
    safe['range'] = bounded_range_relaxed
    safe['__import__'] = _safe_import
    namespace = {'__builtins__': safe}
    if input_manifest:
        from public_inputs import loaders
        namespace.update(loaders(input_manifest))
    exec(compile(tree, '<generated-model>', 'exec'), namespace)
    model = namespace['build_model']()
    if not isinstance(model, dict):
        raise ValueError('build_model must return a model dictionary')
    model = _normalize_model_dict(model)
    json.dumps(model, allow_nan=False)
    return model


def construct(code, input_manifest=None):
    if os.environ.get('AI4OPT_RELAXED_SANDBOX') == '1':
        return construct_relaxed(code, input_manifest=input_manifest)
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
