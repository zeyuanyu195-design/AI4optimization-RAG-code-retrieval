"""Reuse old five-element contents; keep prior reviews as historical records only."""
import shutil
from pathlib import Path
import runtime as rt
import evaluate as ev
from five_elements import EXTRACTION_SYSTEM,normalize

SOURCE=rt.ROOT.parent/'deepseek_miplib_nl_v4_low_20261113'

def migrate():
    out=rt.ROOT/'runs/full194';old=SOURCE/'runs/full194'
    items={i['id']:i for i in rt.read(rt.ROOT/'test_set.json')}
    assert rt.sha(SOURCE/'test_set.json')==rt.sha(rt.ROOT/'test_set.json')
    assert rt.sha(SOURCE/'data/reviewed_corpus.jsonl')==rt.sha(rt.CORPUS)
    cfg=rt.read(old/'config.json');a=ev.parser().parse_args([])
    assert (cfg['model'],cfg['reasoning_effort'],cfg['max_tokens'])==(a.model,a.reasoning_effort,a.max_tokens)
    records=[]
    for src in sorted((old/'extraction_responses').glob('*.json')):
        sid=src.stem;original=rt.read(old/'extraction_prompts'/src.name)
        assert original['messages'][1]['content']==items[sid]['question']
        response=rt.read(src);normalize(ev.response_object(response))
        rel=Path('extraction_responses')/src.name;dest=out/rel;dest.parent.mkdir(parents=True,exist_ok=True)
        if dest.exists():assert rt.sha(dest)==rt.sha(src)
        else:shutil.copy2(src,dest)
        target=ev.payload(a,EXTRACTION_SYSTEM,items[sid]['question'])
        rt.save(out/'cache_requests'/rel,original)
        receipt={'compatible_request_hash':rt.digest(target),'wire_request_hash':rt.digest(original),
                 'response_sha256':rt.sha(dest),'origin':'migrated_paid_extraction',
                 'source_path':str(src),'source_prompt_differs':True,
                 'compatibility':'same original question and five content fields; legacy id/evidence/status discarded; no semantic text edits; not claimed to be a response to the new prompt'}
        rt.save(out/'cache_receipts'/rel,receipt)
        records.append({'id':sid,'sha256':rt.sha(src)})
    for name in ['verification_responses','verification_prompts']:
        target=out/'provenance'/name
        if not target.exists():shutil.copytree(old/name,target)
    rt.save(out/'provenance/source_config.json',cfg)
    rt.save(out/'provenance/source_summary.json',rt.read(old/'summary.json'))
    report={'source':str(old),'api_called':False,'extraction_responses_reused':len(records),
            'verification_responses_archived_not_used':len(list((old/'verification_responses').glob('*.json'))),
            'records':records,'old_failures_and_rankings_migrated':False}
    rt.save(out/'provenance/migration.json',report)
    print({k:v for k,v in report.items() if k!='records'})

if __name__=='__main__':migrate()
