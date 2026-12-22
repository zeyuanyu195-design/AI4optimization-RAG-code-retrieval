"""Read only the current case's declared, hash-checked public CSV/JSON inputs."""
import csv
import ast
import io
import json
import os
import re
from pathlib import Path, PurePosixPath
if __package__:
    from . import runtime as rt
else:
    import runtime as rt


def loaders(manifest_path):
    manifest_p = Path(manifest_path).resolve()
    manifest = rt.read(manifest_p)
    raw_root = str(manifest['public_root'])
    parts = PurePosixPath(raw_root.replace('\\', '/')).parts
    root = None
    for k in (2, 3):
        if len(parts) >= k:
            alt = (manifest_p.parents[2] / Path(*parts[-k:])).resolve()
            if alt.is_dir():
                root = alt
                break
    if root is None:
        root = Path(raw_root).resolve()
    allowed = manifest['input_files']

    def content(name):
        relaxed = os.environ.get('AI4OPT_RELAXED_SANDBOX') == '1'
        if relaxed and isinstance(name, str):
            name = name.strip().replace('\\', '/')
        if not isinstance(name, str) or '\\' in name or ':' in name:
            raise ValueError('Use a declared relative input path')
        rel = PurePosixPath(name)
        if rel.is_absolute() or '..' in rel.parts:
            raise ValueError('Input path escapes case directory')
        name = str(rel)
        if name not in allowed and relaxed:
            if name.startswith('data/') and name[5:] in allowed:
                name = name[5:]
            elif ('data/' + name) in allowed:
                name = 'data/' + name
            else:
                bmatches = [k for k in allowed if PurePosixPath(k).name == rel.name]
                if len(bmatches) == 1:
                    name = bmatches[0]
        if name not in allowed:
            raise ValueError('Input file is not declared: ' + name)
        path = (root / name).resolve()
        if not path.is_relative_to(root) or rt.sha(path) != allowed[name]:
            raise ValueError('Input path or hash mismatch')
        return path.read_text(encoding='utf-8-sig')

    def read_csv(name):
        if not name.endswith('.csv'):
            raise ValueError('read_csv requires a declared CSV')
        rows=read_csv_rows(name)
        if not rows:return []
        header=rows[0]
        # Fail visibly instead of discarding a real first constraint as a header.
        if (not header or len(set(header))!=len(header) or any(not s.strip() for s in header)
            or re.match(r'^\s*(?:[\[(]|[-+]?\d|[-+]?\.\d)',header[0])):
            raise ValueError('Header absent/ambiguous: use read_csv_rows to retain the first data row')
        if any(len(row)!=len(header) for row in rows[1:]):
            raise ValueError('Ragged table: use read_csv_rows for variable-length constraint rows')
        return [dict(zip(header,row)) for row in rows[1:]]

    def read_csv_rows(name):
        if not name.endswith('.csv'):
            raise ValueError('read_csv_rows requires a declared CSV')
        return list(csv.reader(io.StringIO(content(name))))

    def read_json(name):
        if not name.endswith('.json'):
            raise ValueError('read_json requires a declared JSON')
        return json.loads(content(name))

    return {'read_csv': read_csv, 'read_csv_rows': read_csv_rows, 'read_json': read_json,
            'parse_literal':parse_literal}


def parse_literal(text):
    """Parse tuple/list cells without eval, code execution, or file access."""
    if not isinstance(text,str) or len(text)>2000000:
        raise ValueError('Expected a bounded literal string')
    tree=ast.parse(text.strip(),mode='eval')
    if sum(1 for _ in ast.walk(tree))>200000:
        raise ValueError('Literal exceeds AST limit')
    return ast.literal_eval(tree)


def preflight():
    items = rt.read(rt.ROOT / 'test_set.json')
    m = rt.read(rt.ROOT / 'benchmark/manifest.json')
    assert len(items) == 194 and m['source_total'] == 223
    overlap = rt.read(rt.ROOT / 'benchmark/overlap_v4.json')
    assert len(overlap['excluded']) == 27
    excluded = {r['question_id'] for r in overlap['excluded']}
    assert {i['id'] for i in items} == {r['question_id'] for r in m['records']} - excluded
    corpus = [json.loads(line) for line in rt.CORPUS.read_text(encoding='utf8').splitlines()]
    source_ids = {str(r['source_id']) for r in corpus if r['source_dataset'].lower() == 'miplib-nl'}
    assert len(corpus) == 600 and not ({i['id'] for i in items} & source_ids)
    assert excluded == source_ids & {r['question_id'] for r in m['records']}
    assert len({i['id'] for i in items}) == len(items)
    originals = {r['question_id']: r for r in m['records']}
    count = 0
    for item in items:
        r = originals[item['id']]
        assert item['question'] == r['question'] and item['input_files'] == r['input_files']
        assert item['reference_kind'] == r['reference_kind']
        assert item['scalar_comparable'] == (r['reference_kind'] == 'finite_objective' and item['id'] not in ('radiationm18-12-05', 'b-ball'))
        assert item['gold'] == (float(r['reference_value']) if r['reference_kind'] == 'finite_objective' else None)
        root = rt.ROOT / 'benchmark/public' / item['id']
        for rel, expected in item['input_files'].items():
            path = (root / rel).resolve()
            assert path.is_relative_to(root.resolve()) and rt.sha(path) == expected, str(path)
            count += 1
    return {'passed': True, 'input_ready': 221, 'source_total': 223, 'files_checked': count,
            'test_count': len(items), 'overlap_excluded': 27,
            'finite_objective': sum(i['reference_kind'] == 'finite_objective' for i in items),
            'primary_scalar_comparable': sum(i['scalar_comparable'] for i in items),
            'infeasible': sum(i['reference_kind'] == 'infeasible' for i in items),
            'overlap_audit_hash': rt.sha(rt.ROOT / 'benchmark/overlap_v4.json'),
            'separate_objective_conventions': ['radiationm18-12-05', 'b-ball'],
            'missing_input_exclusions': ['ex1010-pi', 'neos-3610173-itata'],
            'public_manifest_hash': rt.digest({i['id']: i['input_files'] for i in items})}
