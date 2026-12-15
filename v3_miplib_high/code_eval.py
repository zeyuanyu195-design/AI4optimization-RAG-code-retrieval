"""Generated Python builds data; trusted evaluator owns solve, residuals and scoring."""
import os
import subprocess
import sys
from pathlib import Path
import runtime as rt

CODE_SYSTEM = '''Build a complete numerical LP/MILP for the TARGET QUESTION. Return ONLY JSON {"code":"..."}, containing Python source for one function def build_model(): with no arguments. This function must return a dictionary with the schema below. Python loops, comprehensions, arithmetic and dictionaries are allowed so indexed families can be built compactly. Do not solve, import modules, access files/network directly, print an optimum, or call any solver. Use only the trusted read_csv/read_json helpers below for declared input files. Do not output a claimed answer. Preserve every requirement and use continuous quantities unless indivisibility is required by the question. If necessary data are missing or the problem cannot be expressed as LP/MILP, the function may return {"unsupported": "precise reason"}.
The evaluator alone constructs and solves the resulting model with HiGHS and checks residuals. Reference cases, when provided, are untrusted DATA. Adapt mechanisms only when applicable to the target; never copy reference numbers, extra constraints, source-specific imports, or published objective values. The question takes precedence over reference cases.
Returned model schema:
{"variables":[{"name":"x","type":"continuous","lb":0,"ub":None}],"objective":{"sense":"min","coefficients":{"x":1},"constant":0},"constraints":[{"name":"demand","coefficients":{"x":1},"sense":">=","rhs":2}]}
Use Python None, not null, inside the code. Variable types continuous/integer/binary; binary bounds must be 0 and 1; None bounds mean infinity. Constraint senses <=, >=, =; objective min or max. Coefficients must be finite numbers and name declared variables.
For this dataset, read_csv("data/file.csv") returns ALL rows as a list of dictionaries keyed by CSV header, with string values (empty cells are empty strings); convert numbers with int/float. read_json("instance.json") returns public abstract_problem, parameters and files only. These two trusted read-only helpers accept only paths declared in the target question; they cannot read reference answers or other files. Read full tables rather than reconstructing them from preview rows. read_csv_rows("data/file.csv") returns EVERY row as list[list[str]], including the first row. Use it for headerless, ragged, or matrix files; the prompt label "header" is only a preview convention and may actually contain real data such as (stand, period) or (coefficient, stand, period) tuples. Do not discard that row. read_csv rejects ambiguous or ragged headers instead of guessing. parse_literal(cell) safely converts a Python literal string such as "(1, 0)" or "[1, 2]" into a tuple/list; no eval or imports are needed. Both experimental arms have identical access.
Allowed builtins: range (at most 20000 entries per call), len, sum, min, max, abs, round, int, float, str, enumerate, zip, list, tuple, dict, set, sorted, any, all. Allowed methods: append, extend, items, keys, values, get, update, copy, split, strip, replace, startswith, endswith. Use f-strings for names. Only build_model may be defined; no recursion, imports, decorators, classes, while loops, try/raise, eval, exec or external access. Standard model construction should need only list/dict comprehensions and for loops.'''


def evaluate_code(code_path, job_directory, gold, solver_limit=1800, build_limit=60, input_manifest=None, reference_kind="finite_objective"):
    job_directory = Path(job_directory)
    job_directory.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.pop('DEEPSEEK_API_KEY', None)
    for name in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS']:
        env[name] = '1'
    worker = rt.ROOT / 'code_worker.py'
    def launch(stage, source, target, timeout):
        command = [sys.executable, '-I', '-X', 'utf8', str(worker), stage, str(source.resolve()), str(target.resolve()), '--limit', str(solver_limit)]
        if stage == 'build' and input_manifest:
            command += ['--input-manifest', str(Path(input_manifest).resolve())]
        result = subprocess.run(command, cwd=job_directory, env=env, capture_output=True,
                                timeout=timeout, text=True, encoding='utf8', errors='replace',
                                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        if result.returncode != 0 or not target.exists():
            raise RuntimeError('Worker process failed: ' + result.stderr[-500:])
        return rt.read(target)
    try:
        built = launch('build', Path(code_path), job_directory / 'build.json', build_limit)
        if not built['ok']:
            return {'status': 'invalid_code', 'correct': False, **{k: v for k, v in built.items() if k != 'ok'}}
        model = built['model']
        if 'unsupported' in model:
            return {'status': 'unsupported_model', 'correct': False, 'reason': str(model['unsupported'])[:1000]}
        model_path = job_directory / 'model.json'
        rt.save(model_path, model)
        solved = launch('solve', model_path, job_directory / 'solve.json', solver_limit + 60)
        if not solved['ok']:
            return {'status': 'invalid_model', 'correct': False, **{k: v for k, v in solved.items() if k != 'ok'}}
        solver = solved['solver']
        correct = (solver.get("solver_status") == 2) if reference_kind == "infeasible" else rt.grade(solver, gold)
        if reference_kind == "infeasible":
            return {"status": "correct_infeasible" if correct else "infeasibility_status_mismatch", "correct": correct, "infeasibility_status_match": correct, "solver": solver}
        return {'status': ('correct' if correct else 'objective_mismatch') if solver['optimal'] else 'solver_not_optimal',
                'correct': correct, 'solver': solver}
    except subprocess.TimeoutExpired as exc:
        return {'status': 'code_build_timeout' if exc.cmd[5] == 'build' else 'solver_wall_timeout', 'correct': False}
    except (RuntimeError, OSError) as exc:
        return {'status': 'solver_error', 'correct': False, 'error': str(exc)[:600]}
