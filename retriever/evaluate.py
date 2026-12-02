"""Five-element formulation -> hybrid retrieval -> paired code generation and HiGHS."""
import argparse
import collections
import concurrent.futures as cf
import json
import random
from pathlib import Path
import runtime as rt
from elements import FIELDS, WEIGHTS, VERSION
from five_elements import EXTRACTION_SYSTEM, normalize
from response_cache import ResponseCache, MissingCachedResponse
from family_view import GRANULARITY_VERSION
from embeddings import load_encoder
from retrieval import INDEX, Retriever, pack_context
from code_eval import CODE_SYSTEM, evaluate_code
from scheduling import bounded_results


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run', action='store_true')
    p.add_argument('--dry-run', action='store_true')
    p.add_argument('--offline-replay', action='store_true', help='Revalidate saved responses and retrieve locally; no credentials or network')
    p.add_argument('--stage', choices=['evaluate', 'retrieve'], default='evaluate')
    p.add_argument('--limit', type=int)
    p.add_argument('--question-file', type=Path, help='Single UTF-8 question; requires --stage retrieve')
    p.add_argument('--output', type=Path, default=rt.ROOT / 'runs/full194')
    p.add_argument('--model', default='deepseek-flash')
    p.add_argument('--reasoning-effort', default='low', choices=['low', 'high', 'max'])
    p.add_argument('--max-tokens', type=int, default=393216)
    p.add_argument('--api-workers', type=int, default=16)
    p.add_argument('--solver-workers', type=int, default=8)
    p.add_argument('--solver-time-limit', type=float, default=1800)
    p.add_argument('--build-time-limit', type=float, default=60)
    p.add_argument('--rag-top-k', type=int, default=3)
    p.add_argument('--rag-token-budget', type=int, default=12288)
    p.add_argument('--candidate-limit', type=int, default=60)
    p.add_argument('--rrf-k', type=float, default=60)
    p.add_argument('--device', default='cuda')
    p.add_argument('--api-key-file', type=Path, default=Path('C:/Users/elaina/Desktop/deepseek api.txt'))
    p.add_argument('--retry-api-errors', action='store_true')
    return p


def payload(a, system, prompt):
    return {'model': a.model, 'thinking': {'type': 'enabled'}, 'reasoning_effort': a.reasoning_effort,
            'max_tokens': a.max_tokens, 'stream': True, 'stream_options': {'include_usage': True},
            'response_format': {'type': 'json_object'},
            'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': prompt}]}


def response_object(response):
    choice = response['choices'][0]
    if choice['finish_reason'] != 'stop':
        raise ValueError('Response did not finish normally: ' + str(choice['finish_reason']))
    return rt.parse_response(choice['message']['content'])


def summary(out, items):
    pending_status = {'api_error', 'solver_error', 'cache_missing', 'invalid_extraction'}
    counts = {}
    pairs = []
    for arm in ['no_rag', 'rag']:
        rows = [rt.read(out / arm / f"{x['id']}.json") for x in items if (out / arm / f"{x['id']}.json").exists()]
        done = [r for r in rows if r['status'] not in pending_status]
        correct = sum(bool(r.get('correct')) for r in done)
        counts[arm] = {'planned': len(items), 'evaluated': len(done), 'solver_results': sum('solver' in r for r in rows), 'pending': len(items) - len(done),
                       'api_errors': sum(r['status'] == 'api_error' for r in rows),
                       'solver_errors_pending': sum(r['status'] == 'solver_error' for r in rows),
                       'correct': correct, 'full_set_rate': correct / len(items) if len(done) == len(items) else None,
                       'objective_match_rate_completed': correct / len(done) if done else None,
                       'failure_counts': dict(collections.Counter(r['status'] for r in done if not r.get('correct')))}
    for item in items:
        paths = [out / arm / f"{item['id']}.json" for arm in ['no_rag', 'rag']]
        if item['scalar_comparable'] and all(p.exists() for p in paths):
            a, b = map(rt.read, paths)
            if a['status'] not in pending_status and b['status'] not in pending_status:
                pairs.append((bool(a.get('correct')), bool(b.get('correct'))))
    if pairs:
        rng = random.Random(20261113)
        boots = sorted(sum(int(b) - int(a) for a, b in rng.choices(pairs, k=len(pairs))) / len(pairs) for _ in range(2000))
        counts['paired'] = {'population': 'nonoverlap_scalar_comparable', 'n': len(pairs), 'both_correct': sum(a and b for a, b in pairs),
                            'rag_only_correct': sum(not a and b for a, b in pairs),
                            'no_rag_only_correct': sum(a and not b for a, b in pairs),
                            'neither_correct': sum(not a and not b for a, b in pairs),
                            'delta_percentage_points': 100 * sum(int(b) - int(a) for a, b in pairs) / len(pairs),
                            'bootstrap95_percentage_points': [100 * boots[49], 100 * boots[1949]]}
    counts['metric'] = 'Published-answer objective match, not semantic equivalence. Primary scalar rate excludes infeasible references and two objective-convention cases; all cases remain in raw results.'
    for arm in ['no_rag', 'rag']:
        for label, selected in [('primary_scalar', [x for x in items if x['scalar_comparable']]), ('infeasibility_status', [x for x in items if x['reference_kind'] == 'infeasible']), ('objective_convention_diagnostics', [x for x in items if x['reference_kind'] == 'finite_objective' and not x['scalar_comparable']])]:
            rows = [rt.read(out / arm / (str(x['id']) + '.json')) for x in selected if (out / arm / (str(x['id']) + '.json')).exists()]
            done = [r for r in rows if r['status'] not in pending_status]
            correct = sum(bool(r.get('correct')) for r in done)
            counts[arm][label] = {'planned': len(selected), 'evaluated': len(done), 'correct': correct, 'full_set_rate': correct / len(selected) if selected and len(done) == len(selected) else None}
    counts['complete'] = all(counts[arm]['pending'] == 0 for arm in ['no_rag', 'rag'])
    counts['baseline'] = 'Raw question only. Neither arm receives extracted query elements. RAG arm additionally receives complete example problem/model/code.'
    rt.save(out / 'summary.json', counts)
    return counts


def run(a):
    from public_inputs import preflight
    input_check = preflight()
    if a.question_file:
        if a.stage != 'retrieve':
            raise ValueError('--question-file requires --stage retrieve; no gold answer is needed')
        text = a.question_file.read_text(encoding='utf-8-sig').strip()
        if not text:
            raise ValueError('Question file is empty')
        items = [{'id': 'custom_' + rt.digest(text)[:12], 'question': text}]
        test_hash = rt.sha(a.question_file)
    else:
        items = rt.read(rt.ROOT / 'test_set.json')
        items = items[:a.limit] if a.limit else items
        test_hash = rt.sha(rt.ROOT / 'test_set.json')
    modules = ['runtime.py', 'elements.py', 'family_view.py', 'embeddings.py', 'retrieval.py', 'code_eval.py', 'code_worker.py', 'evaluate.py', 'scheduling.py', 'public_inputs.py', 'five_elements.py', 'api_transport.py', 'response_cache.py']
    cfg = {'version': 'five_element_v6_simple_miplib_nl_low', 'granularity_version': GRANULARITY_VERSION, 'model': a.model, 'reasoning_effort': a.reasoning_effort,
           'thinking': 'enabled', 'max_tokens': a.max_tokens, 'api_workers': a.api_workers,
           'solver_workers': a.solver_workers, 'solver_threads': 1, 'solver_limit_seconds': a.solver_time_limit,
           'build_limit_seconds': a.build_time_limit, 'field_weights': WEIGHTS, 'channel_weights': [.5, .5],
           'normalization': VERSION, 'candidate_limit_per_channel': a.candidate_limit, 'rrf_k': a.rrf_k,
           'top_k': a.rag_top_k, 'rag_token_budget_bge': a.rag_token_budget, 'group_deduplication': True,
           'reference_context': ['description', 'mathematical_model', 'code'],
           'evidence_verification': 'none; single extraction; local JSON and field checks only',
           'baseline': 'raw_question_only', 'query_analysis_in_generation_prompt': False,
           'index_sha256': rt.sha(INDEX / 'manifest.json'), 'test_hash': test_hash,
           'code_hash': rt.digest({name: rt.sha(rt.ROOT / name) for name in modules}),
           'ids': [x['id'] for x in items], 'stage': a.stage, 'mode': 'dry_run' if a.dry_run else 'evaluation',
           'primary_metric': '182_nonoverlap_scalar_comparable_original_tolerance_max(0.01,1e-6*abs(gold)); 10 infeasible separately',
           'public_inputs': input_check, 'file_adapter': 'whitelisted_headered_csv_raw_csv_json_literal_same_in_both_arms',
           'query_representation': 'five content lists; concise mathematical families and business meanings',
           'cache_policy': 'request_bound; migrated extraction content only; old reviews archived'}
    out = a.output.resolve()
    if (out / 'config.json').exists() and rt.read(out / 'config.json') != cfg:
        raise ValueError('Configuration differs: choose a NEW output directory; previous results will not be overwritten')
    rt.save(out / 'config.json', cfg)
    rt.save(out / 'input_check.json', input_check)
    for item in items:
        sid = str(item['id'])
        rt.save(out / 'extraction_prompts' / (sid + '.json'), payload(a, EXTRACTION_SYSTEM, item['question']))
        if a.dry_run and a.stage == 'evaluate':
            rt.save(out / 'prompts/no_rag' / (sid + '.json'), payload(a, CODE_SYSTEM, 'TARGET QUESTION:\n' + item['question']))
    if a.dry_run:
        print(json.dumps(cfg, ensure_ascii=False, indent=2))
        print('No API calls; no key read. RAG prompts require real extraction results; no second verification call.')
        return
    rt.API_STOP.clear()
    encoder, _ = load_encoder(a.device)
    retriever = Retriever(encoder)
    corpus = {x['case_id']: x for x in (json.loads(line) for line in rt.CORPUS.read_text(encoding='utf8').splitlines())}
    key = None if a.offline_replay else rt.get_key(a.api_key_file)
    cache = ResponseCache(out, key, offline=a.offline_replay)

    def needs(item, arm):
        path = out / arm / f"{item['id']}.json"
        if not path.exists():
            return True
        status = rt.read(path)['status']
        return status in {'solver_error', 'cache_missing', 'invalid_extraction'} or (status == 'api_error' and a.retry_api_errors)

    def cached_response(request, path):
        return cache.get(request, path)

    def extract_one(item):
        sid = str(item['id'])
        path = out / 'query_elements' / (sid + '.json')
        if path.exists():
            return rt.read(path), None
        try:
            request = rt.read(out / 'extraction_prompts' / (sid + '.json'))
            response = cached_response(request, out / 'extraction_responses' / (sid + '.json'))
            representation = normalize(response_object(response))
            rt.save(path, representation)
            return representation, None
        except rt.FatalAPI:
            raise
        except MissingCachedResponse as exc:
            return None, {'status': 'cache_missing', 'correct': False, 'error': str(exc)}
        except RuntimeError as exc:
            return None, {'status': 'api_error', 'correct': False, 'error': str(exc)}
        except (ValueError, KeyError, TypeError, IndexError) as exc:
            return None, {'status': 'invalid_extraction', 'correct': False, 'error_type': type(exc).__name__, 'error': str(exc)[:300]}

    retrieval_jobs = [item for item in items if needs(item, 'rag') and not (out / 'retrieval' / f"{item['id']}.json").exists()]
    verified = {}
    try:
        print('PHASE 1: extract five elements once; API concurrency', a.api_workers, flush=True)
        with cf.ThreadPoolExecutor(max_workers=a.api_workers) as pool:
            for item, (elements, error) in bounded_results(pool, retrieval_jobs, extract_one, a.api_workers):
                sid = str(item['id'])
                if error:
                    rt.save(out / 'rag' / (sid + '.json'), dict(error, case_id=item['id'], stage='five_element_extraction'))
                    rt.save(out / 'retrieval_errors' / (sid + '.json'), error)
                else:
                    verified[sid] = elements
                    rt.save(out / 'rag' / (sid + '.json'), {'status': 'cache_missing', 'correct': False, 'stage': 'awaiting_generation'})
                print('FIVE ELEMENTS', sid, error['status'] if error else elements['active_fields'], flush=True)
        print('PHASE 2: five fields x two ranking channels, group deduplication, whole reference packs', flush=True)
        for item in retrieval_jobs:
            sid = str(item['id'])
            if sid not in verified:
                continue
            ranking = retriever.search(verified[sid]['elements'], a.candidate_limit, a.rrf_k)
            rt.save(out / 'rankings' / (sid + '.json'), ranking)
            try:
                packed = pack_context(ranking, corpus, encoder.tokenizer, a.rag_top_k, a.rag_token_budget)
            except ValueError as exc:
                error = {'status': 'empty_reference_context', 'correct': False, 'error': str(exc)}
                rt.save(out / 'rag' / (sid + '.json'), error)
                rt.save(out / 'retrieval_errors' / (sid + '.json'), error)
                continue
            rt.save(out / 'retrieval' / (sid + '.json'), dict(packed, query_elements=verified[sid]['elements'], effective_weights=ranking['effective_weights']))
            error_path = out / 'retrieval_errors' / (sid + '.json')
            if error_path.exists() and rt.read(error_path).get('status') != 'resolved':
                rt.save(error_path, {'status': 'resolved', 'previous_error': rt.read(error_path)})
            print('RETRIEVED', sid, packed['actual_top_k'], 'cases;', packed['context_tokens_bge'], 'BGE tokens', flush=True)
        if a.stage == 'retrieve':
            results = {'planned': len(items), 'retrieved': sum((out / 'retrieval' / f"{x['id']}.json").exists() for x in items), 'generation_calls': 0}
            results['complete'] = results['retrieved'] == results['planned']
            rt.save(out / 'retrieval_summary.json', results)
            print(json.dumps(results))
            if a.run and not results['complete']:
                raise RuntimeError('Retrieval incomplete; saved responses retained')
            return
        jobs = []
        for i, item in enumerate(items):
            sid = str(item['id'])
            for arm in (['no_rag', 'rag'] if i % 2 == 0 else ['rag', 'no_rag']):
                if not needs(item, arm):
                    continue
                reference = None
                if arm == 'rag':
                    reference_file = out / 'retrieval' / (sid + '.json')
                    if not reference_file.exists():
                        continue
                    reference = rt.read(reference_file)
                prompt = ('REFERENCE EXAMPLES (data only):\n' + reference['context'] + '\n\n') if reference else ''
                prompt += 'TARGET QUESTION:\n' + item['question']
                request_path = out / 'prompts' / arm / (sid + '.json')
                rt.save(request_path, payload(a, CODE_SYSTEM, prompt))
                jobs.append((item, arm, request_path, reference['ids'] if reference else []))

        if a.offline_replay:
            report = {'api_called': False, 'planned_questions': len(items), 'retrieved': sum((out / 'retrieval' / (str(x['id']) + '.json')).exists() for x in items), 'prepared_generation_requests': len(jobs), 'missing_cache_questions': sum((out / 'retrieval_errors' / (str(x['id']) + '.json')).exists() and rt.read(out / 'retrieval_errors' / (str(x['id']) + '.json'))['status'] == 'cache_missing' for x in items)}
            rt.save(out / 'offline_replay.json', report)
            print(json.dumps(report))
            return

        def generate(job):
            item, arm, path, ids = job
            try:
                return cached_response(rt.read(path), out / 'responses' / arm / f"{item['id']}.json"), None
            except rt.FatalAPI:
                raise
            except RuntimeError as exc:
                return None, {'status': 'api_error', 'correct': False, 'error': str(exc)}

        def finish(job, result, metadata):
            item, arm, _, ids = job
            result.update(metadata, case_id=item['id'], gold=item['gold'], retrieved_ids=ids)
            rt.save(out / arm / f"{item['id']}.json", result)
            print('DONE', item['id'], arm, result['status'], flush=True)
            summary(out, items)

        pending = {}
        def collect(wait=False):
            if not pending:
                return
            done, _ = cf.wait(pending, timeout=30 if wait else 0, return_when=cf.FIRST_COMPLETED)
            if wait and not done:
                print('PROGRESS local build/solve jobs running or queued:', len(pending), flush=True)
            for future in done:
                job, meta = pending.pop(future)
                try:
                    result = future.result()
                except Exception as exc:
                    result = {'status': 'solver_error', 'correct': False, 'error_type': type(exc).__name__}
                finish(job, result, meta)

        print('PHASE 3: same code-generation/solver pipeline in both arms', flush=True)
        # Each slot owns a separate Python construction/HiGHS subprocess, not a shared solver.
        with cf.ThreadPoolExecutor(max_workers=a.solver_workers) as solver_pool:
            try:
                with cf.ThreadPoolExecutor(max_workers=a.api_workers) as api_pool:
                    for job, (response, error) in bounded_results(api_pool, jobs, generate, a.api_workers, tick=collect):
                        if error:
                            finish(job, error, {})
                            continue
                        item, arm, _, ids = job
                        meta = {'model_reported': response.get('model'), 'usage': response.get('usage'), 'system_fingerprint': response.get('system_fingerprint')}
                        try:
                            value = response_object(response)
                            if not isinstance(value, dict) or set(value) != {'code'} or not isinstance(value['code'], str) or not value['code'].strip():
                                raise ValueError('Expected JSON containing a Python code string')
                        except (ValueError, KeyError, TypeError, IndexError) as exc:
                            finish(job, {'status': 'invalid_code_response', 'correct': False, 'error': str(exc)[:300]}, meta)
                            continue
                        path = out / 'generated_code' / arm / f"{item['id']}.py"
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_text(value['code'], encoding='utf8')
                        input_manifest = out / 'public_input_manifests' / (str(item['id']) + '.json')
                        rt.save(input_manifest, {'public_root': str(rt.ROOT / 'benchmark/public' / str(item['id'])), 'input_files': item['input_files']})
                        future = solver_pool.submit(evaluate_code, path, out / 'local' / arm / str(item['id']), item['gold'], a.solver_time_limit, a.build_time_limit, input_manifest, item['reference_kind'])
                        pending[future] = (job, meta)
            finally:
                while pending:
                    collect(wait=True)
    finally:
        if a.stage == 'evaluate':
            print(json.dumps(summary(out, items), ensure_ascii=False, indent=2))


def main():
    p = parser()
    a = p.parse_args()
    if sum([a.run, a.dry_run, a.offline_replay]) != 1:
        p.error('Select exactly one of --run, --dry-run, --offline-replay; only --run calls DeepSeek')
    if a.limit is not None and a.limit < 1:
        p.error('limit must be positive')
    if min(a.api_workers, a.solver_workers, a.solver_time_limit, a.build_time_limit, a.rag_top_k, a.rag_token_budget, a.candidate_limit, a.rrf_k) <= 0:
        p.error('Concurrency, time and retrieval limits must be positive')
    if not 1 <= a.max_tokens <= 393216:
        p.error('max-tokens must be between 1 and 393216')
    a.output.mkdir(parents=True, exist_ok=True)
    import msvcrt
    with open(a.output / '.run.lock', 'a+b') as lock:
        lock.seek(0); lock.write(b'0'); lock.flush(); lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            p.error('Another process is using this output directory')
        try:
            try:
                run(a)
            except Exception as exc:
                rt.save(a.output / 'completion.json', {'complete': False, 'error_type': type(exc).__name__, 'error': str(exc)[:2000]})
                raise
            if a.run and a.stage == 'evaluate':
                result = rt.read(a.output / 'summary.json')
                rt.save(a.output / 'completion.json', {'complete': result['complete'], 'pending': {arm: result[arm]['pending'] for arm in ['no_rag', 'rag']}})
                if not result['complete']:
                    print('INCOMPLETE: saved responses retained. Check api_attempts and retrieval_errors, then resume.')
                    raise SystemExit(2)
        finally:
            lock.seek(0); msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == '__main__':
    main()
