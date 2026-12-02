"""No API: public file boundary, all-row construction, real HiGHS, dataset split."""
import tempfile
import unittest
from pathlib import Path
import runtime as rt
from public_inputs import loaders, preflight
from code_worker import construct
from code_eval import evaluate_code

CODE = '''def build_model():
    rows = read_csv("./data/demand.csv")
    p = read_json("instance.json")
    return {"variables":[{"name":"x","type":"continuous","lb":0,"ub":None}],
      "objective":{"sense":"min","coefficients":{"x":float(p["parameters"]["cost"])},"constant":0},
      "constraints":[{"name":f"d{i}","coefficients":{"x":1},"sense":">=","rhs":float(r["demand"])} for i,r in enumerate(rows)]}
'''


class Adapter(unittest.TestCase):
    def fixture(self, root):
        (root / 'public/data').mkdir(parents=True)
        (root / 'public/data/demand.csv').write_text('demand\n1\n2\n3\n11\n', encoding='utf8')
        rt.save(root / 'public/instance.json', {'parameters': {'cost': 2}})
        paths = ['data/demand.csv', 'instance.json']
        rt.save(root / 'inputs.json', {'public_root': str(root / 'public'),
            'input_files': {p: rt.sha(root / 'public' / p) for p in paths}})
        return root / 'inputs.json'

    def test_all_rows_and_json_real_highs(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); manifest = self.fixture(root)
            source = root / 'model.py';source.write_text(CODE, encoding='utf8')
            result = evaluate_code(source, root / 'job', 22, 1800, 60, manifest)
            self.assertTrue(result['correct'], result)
            self.assertEqual(result['solver']['time_limit_seconds'], 1800)
            self.assertEqual(result['solver']['threads'], 1)
            self.assertEqual(len(rt.read(root / 'job/model.json')['constraints']), 4)

    def test_reject_undeclared_escape_and_changed_file(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); manifest = self.fixture(root); reader = loaders(manifest)
            for p in ['../instance.json', '/instance.json', 'C:/secret.json', 'private_reference/solve.json', 'data\\secret.csv']:
                with self.subTest(path=p), self.assertRaises(ValueError):
                    reader['read_json'](p)
            (root / 'public/data/demand.csv').write_text('demand\n99\n', encoding='utf8')
            with self.assertRaises(ValueError):reader['read_csv']('data/demand.csv')

    def test_helpers_require_explicit_input_manifest(self):
        with self.assertRaises(ValueError):construct(CODE)

    def test_infeasible_is_separate_status(self):
        code = 'def build_model():\n    return '+repr({'variables':[{'name':'x','type':'continuous','lb':0,'ub':1}],
            'objective':{'sense':'min','coefficients':{'x':1},'constant':0},
            'constraints':[{'name':'d','coefficients':{'x':1},'sense':'>=','rhs':2}]})
        with tempfile.TemporaryDirectory() as d:
            root = Path(d);source = root / 'model.py';source.write_text(code, encoding='utf8')
            result = evaluate_code(source, root / 'job', None, 1800, 60, reference_kind='infeasible')
            self.assertTrue(result['infeasibility_status_match'], result)

    def test_dataset_and_split(self):
        report = preflight()
        self.assertEqual((report['test_count'], report['primary_scalar_comparable'], report['infeasible']), (194,182,10))


if __name__ == '__main__':unittest.main()
