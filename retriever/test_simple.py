import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import runtime as rt
import evaluate as ev
from five_elements import normalize,EXTRACTION_SYSTEM
from response_cache import ResponseCache
from public_inputs import loaders,parse_literal
import api_transport as transport

def formulation():
    return {'sets':['Products I.'],'parameters':['c: unit cost; d: minimum production.'],
            'variables':['x: production quantity.'],'objective':['Minimize c*x+2.'],
            'constraints':['x >= d: meet minimum production.']}

class Simple(unittest.TestCase):
    def test_simple_format_and_genuinely_empty_field(self):
        data=formulation();data['sets']=[]
        out=normalize(data)
        self.assertNotIn('sets',out['active_fields'])
        self.assertEqual(out['families']['variables'],data['variables'])
        with self.assertRaises(ValueError):normalize({'variables':['x']})
        with self.assertRaises(ValueError):normalize({f:[] for f in data})

    def test_all_saved_extractions_reusable_without_evidence_gate(self):
        p=rt.ROOT/'runs/full194/extraction_responses';n=0
        for f in p.glob('*.json'):
            raw=ev.response_object(rt.read(f));result=normalize(raw)
            for field in result['families']:
                self.assertEqual(result['families'][field],[v['text'].strip() for v in raw[field]])
            if f.stem=='gmu-35-40':self.assertTrue(result['families']['variables'])
            if f.stem=='drayage-25-27':self.assertTrue(result['families']['constraints'])
            n+=1
        self.assertEqual(n,121)

    def test_same_parameters(self):
        a=ev.parser().parse_args([])
        self.assertEqual((a.reasoning_effort,a.max_tokens,a.api_workers,a.solver_workers,a.solver_time_limit,a.build_time_limit,a.rag_token_budget,a.rag_top_k,a.candidate_limit,a.rrf_k),('low',393216,16,8,1800,60,12288,3,60,60))

    def test_pipeline_uses_one_extraction_and_two_generations_and_resumes(self):
        model={'variables':[{'name':'x','type':'continuous','lb':0,'ub':None}],
               'objective':{'sense':'min','coefficients':{'x':3},'constant':2},
               'constraints':[{'name':'d','coefficients':{'x':1},'sense':'>=','rhs':2.5}]}
        code='def build_model():\n    return '+repr(model)
        def response(value):return {'choices':[{'finish_reason':'stop','message':{'content':json.dumps(value)}}]}
        item={'id':'synthetic','question':'Minimize 3*x+2 with x >= 2.5.','gold':9.5,'input_files':{},'reference_kind':'finite_objective','scalar_comparable':True}
        class Retriever:
            def __init__(self,*args):pass
            def search(self,*args):return {'effective_weights':ev.WEIGHTS}
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);corpus=root/'corpus.jsonl';corpus.write_text('',encoding='utf8')
            original_read=rt.read
            def read(path):return [item] if Path(path)==rt.ROOT/'test_set.json' else original_read(path)
            a=ev.parser().parse_args(['--run','--api-workers','1','--solver-workers','1','--output',str(root/'run')])
            pack={'ids':['example'],'context':'[{"problem":"reference","code":"example"}]','actual_top_k':1,'context_tokens_bge':20}
            with patch('public_inputs.preflight',return_value={'passed':True}),patch.object(rt,'read',side_effect=read),patch.object(rt,'CORPUS',corpus),patch.object(rt,'get_key',return_value='fake'),patch.object(ev,'load_encoder',return_value=(SimpleNamespace(tokenizer=None),{})),patch.object(ev,'Retriever',Retriever),patch.object(ev,'pack_context',return_value=pack),patch.object(rt,'call_api',side_effect=[response(formulation()),response({'code':code}),response({'code':code})]) as api,contextlib.redirect_stdout(io.StringIO()):
                ev.run(a);ev.run(a)
                self.assertEqual(api.call_count,3)
                self.assertEqual(api.call_args_list[0].args[0]['messages'][0]['content'],EXTRACTION_SYSTEM)
                self.assertTrue(all(c.args[0]['reasoning_effort']=='low' for c in api.call_args_list))
            summary=rt.read(root/'run/summary.json')
            self.assertTrue(summary['complete']);self.assertEqual(summary['paired']['both_correct'],1)
            self.assertFalse((root/'run/verification_prompts').exists())
            self.assertEqual(rt.read(root/'run/prompts/no_rag/synthetic.json')['messages'][1]['content'],'TARGET QUESTION:\n'+item['question'])

    def test_real_headerless_files(self):
        item=next(i for i in rt.read(rt.ROOT/'test_set.json') if i['id']=='gmu-35-40')
        with tempfile.TemporaryDirectory() as temp:
            m=Path(temp)/'inputs.json';rt.save(m,{'public_root':str(rt.ROOT/'benchmark/public/gmu-35-40'),'input_files':item['input_files']})
            read=loaders(m)
            self.assertEqual(len(read['read_csv_rows']('data/C1.csv')),403)
            self.assertEqual(len(read['read_csv_rows']('data/C3.csv')),8)
            self.assertEqual(parse_literal(read['read_csv_rows']('data/C1.csv')[0][0]),(1,0))
            with self.assertRaises(ValueError):read['read_csv']('data/C1.csv')
            with self.assertRaises(ValueError):parse_literal('__import__("os").getcwd()')

    def test_partial_stream_logged_and_cache_bound(self):
        data=b'data: {"choices":[{"delta":{"content":"partial"},"finish_reason":null}]}\n'
        rt.API_STOP.clear()
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            with transport.diagnostics(root/'logs'),patch.object(rt.urllib.request,'urlopen',side_effect=lambda *a,**kw:io.BytesIO(data)),patch.object(rt.time,'sleep'):
                with self.assertRaises(rt.TransientAPI):rt.call_api({'stream':True},'fake')
            self.assertEqual(len(list((root/'logs').glob('*.partial.json'))),3)
            cache=ResponseCache(root,'fake')
            with patch.object(rt,'call_api',return_value={'answer':1}) as api:
                cache.get({'x':1},root/'responses/q.json');cache.get({'x':1},root/'responses/q.json')
                self.assertEqual(api.call_count,1)
                with self.assertRaises(ValueError):cache.get({'x':2},root/'responses/q.json')

    def test_incomplete_status_is_not_successful_exit(self):
        with tempfile.TemporaryDirectory() as temp:
            def fake(a):rt.save(a.output/'summary.json',{'complete':False,'no_rag':{'pending':1},'rag':{'pending':1}})
            with patch.object(ev,'run',side_effect=fake),patch('sys.argv',['evaluate.py','--run','--output',temp]):
                with self.assertRaises(SystemExit) as e:ev.main()
                self.assertEqual(e.exception.code,2)

if __name__=='__main__':unittest.main()
