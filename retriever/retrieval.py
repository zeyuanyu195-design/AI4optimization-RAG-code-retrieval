"""Five independent sparse+dense channels, weighted RRF, then group diversity."""
import collections
import math
import re
from pathlib import Path
import numpy as np
import runtime as rt
from elements import FIELDS, WEIGHTS, VERSION, normalized_elements
from family_view import GRANULARITY_VERSION
from embeddings import CHUNK_TOKENS, encode_fields

INDEX = rt.ROOT.parent / 'data/index_five_elements'
STOP = set('the a an of to in and or is are be for with this that as by from on it its at which should can each all num'.split())


def terms(text):
    # NUM placeholders must not contribute common but meaningless BM25 matches.
    return [s for s in re.findall(r'[a-z][a-z0-9_]*|>=|<=|=', text.lower()) if s not in STOP]


class BM25:
    def __init__(self, texts):
        self.docs = [collections.Counter(terms(t)) for t in texts]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.avg = sum(self.lengths) / max(1, len(self.docs))
        self.df = collections.Counter(t for doc in self.docs for t in doc)

    def scores(self, query):
        result = []
        for doc, length in zip(self.docs, self.lengths):
            score = 0.
            for token in set(terms(query)):
                tf = doc[token]
                if tf:
                    idf = math.log(1 + (len(self.docs) - self.df[token] + .5) / (self.df[token] + .5))
                    score += idf * tf * 2.5 / (tf + 1.5 * (.25 + .75 * length / max(self.avg, 1)))
            result.append(score)
        return result


class Retriever:
    def __init__(self, encoder, directory=INDEX):
        self.encoder = encoder
        self.directory = Path(directory)
        self.manifest = rt.read(self.directory / 'manifest.json')
        if self.manifest['normalization_version'] != VERSION or self.manifest['chunk_tokens'] != CHUNK_TOKENS:
            raise ValueError('Index normalization/chunk policy differs; rebuild into a new directory')
        if self.manifest['normalizer_sha256'] != rt.sha(rt.ROOT / 'elements.py'):
            raise ValueError('Index evidence/normalization implementation differs from this package')
        if self.manifest['corpus_sha256'] != rt.sha(rt.CORPUS):
            raise ValueError('Derived corpus has changed')
        if self.manifest['granularity_version'] != GRANULARITY_VERSION or self.manifest['family_view_sha256'] != rt.sha(rt.ROOT / 'family_view.py'):
            raise ValueError('Index/query family rendering differs')
        for filename, digest in self.manifest['files'].items():
            if rt.sha(self.directory / filename) != digest:
                raise ValueError('Index file hash differs: ' + filename)
        self.docs = rt.read(self.directory / 'documents.json')
        self.ids = [d['case_id'] for d in self.docs]
        if self.ids != self.manifest['case_ids']:
            raise ValueError('Index row alignment mismatch')
        self.bm25 = {f: BM25([d['normalized_elements'][f] for d in self.docs]) for f in FIELDS}
        self.vectors = {f: np.load(self.directory / (f + '.npy'), allow_pickle=False) for f in FIELDS}
        for field, vectors in self.vectors.items():
            if vectors.shape != (len(self.docs), self.manifest['dimensions']):
                raise ValueError('Wrong vector shape: ' + field)

    def search(self, elements, candidates=60, rrf_k=60):
        if candidates < 1 or rrf_k <= 0:
            raise ValueError('Invalid ranking parameters')
        normalized = normalized_elements(elements)
        active = [f for f in FIELDS if normalized[f].strip()]
        if not active:
            raise ValueError('No evidence-supported element; raw question fallback is disabled')
        total = sum(WEIGHTS[f] for f in active)
        weights = {f: WEIGHTS[f] / total for f in active}
        qvectors, counts = encode_fields([normalized[f] for f in active], self.encoder)
        contributions = collections.defaultdict(dict)
        rankings = {}
        for field, qvector in zip(active, qvectors):
            sparse_scores = self.bm25[field].scores(normalized[field])
            dense_scores = (self.vectors[field] @ qvector).tolist()
            rankings[field] = {}
            for channel, scores in [('bm25', sparse_scores), ('bge_m3', dense_scores)]:
                eligible = [(i, value) for i, value in enumerate(scores)
                            if self.docs[i]['normalized_elements'][field].strip() and (channel != 'bm25' or value > 0)]
                ranked = sorted(eligible, key=lambda pair: (-pair[1], self.ids[pair[0]]))[:candidates]
                trace = []
                for rank, (index, value) in enumerate(ranked, 1):
                    contribution = weights[field] * .5 / (rrf_k + rank)
                    key = field + '/' + channel
                    contributions[index][key] = contribution
                    trace.append({'case_id': self.ids[index], 'rank': rank, 'raw_score': float(value), 'weighted_rrf': contribution})
                rankings[field][channel] = trace
        ranked = sorted(contributions, key=lambda i: (-sum(contributions[i].values()), self.ids[i]))
        unique = []
        duplicates = []
        seen = set()
        for index in ranked:
            doc = self.docs[index]
            entry = {'case_id': doc['case_id'], 'group_id': doc['group_id'],
                     'score': sum(contributions[index].values()), 'contributions': contributions[index]}
            if doc['group_id'] in seen:
                duplicates.append(entry)
                continue
            seen.add(doc['group_id'])
            unique.append(entry)
        return {'normalized_query_elements': normalized, 'active_fields': active, 'effective_weights': weights,
                'query_field_tokens_bge': dict(zip(active, counts)), 'per_channel_candidate_limit': candidates,
                'rrf_k': rrf_k, 'channel_weights': {'bm25': .5, 'bge_m3': .5},
                'rankings': rankings, 'group_deduplicated_candidates': unique, 'removed_same_group': duplicates}


def pack_context(ranking, corpus, tokenizer, top_k=3, budget=12288):
    selected = []
    packed = []
    skipped = []
    def serialize(values):
        return __import__('json').dumps(values, ensure_ascii=False, separators=(',', ':'))
    def count(text):
        return len(tokenizer.encode(text, add_special_tokens=False, truncation=False, verbose=False))
    for candidate in ranking['group_deduplicated_candidates']:
        row = corpus[candidate['case_id']]
        example = {'case_id': row['case_id'], 'problem': row['description'],
                   'mathematical_model': row['mathematical_model'], 'code': row['code']}
        proposed = serialize(packed + [example])
        size = count(proposed)
        if size > budget:
            skipped.append({'case_id': row['case_id'], 'reason': 'whole_example_exceeds_remaining_budget'})
            continue
        selected.append(candidate)
        packed.append(example)
        if len(selected) == top_k:
            break
    if not selected:
        raise ValueError('No full problem/model/code example fits the reference budget')
    context = serialize(packed)
    return {'ids': [x['case_id'] for x in selected], 'groups': [x['group_id'] for x in selected],
            'context': context, 'context_tokens_bge': count(context), 'budget_bge': budget,
            'selected': selected, 'skipped_for_budget': skipped, 'truncated': False,
            'requested_top_k': top_k, 'actual_top_k': len(selected), 'token_basis': 'BGE-M3 estimate, not DeepSeek token count'}
