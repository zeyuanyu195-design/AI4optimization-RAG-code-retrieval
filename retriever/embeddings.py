"""BGE-M3 field encodings, including nontruncating chunk pooling."""
import os
import numpy as np
import runtime as rt

CHUNK_TOKENS = 2048


def load_encoder(device='cuda', cache=rt.CACHE):
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['TRANSFORMERS_OFFLINE'] = '1'
    from sentence_transformers import SentenceTransformer
    manifest = rt.read(rt.RAG / 'data/index/manifest.json')
    encoder = SentenceTransformer(manifest['dense_model'], revision=manifest['dense_revision'],
                                  cache_folder=str(cache), device=device, local_files_only=True)
    encoder.max_seq_length = manifest['dense_max_seq_length']
    return encoder, manifest


def encode_fields(texts, encoder, batch_size=8):
    chunks = []
    ownership = []
    token_counts = []
    for index, text in enumerate(texts):
        tokens = encoder.tokenizer.encode(text, add_special_tokens=False, truncation=False, verbose=False)
        token_counts.append(len(tokens))
        if not text.strip():
            continue
        for start in range(0, len(tokens), CHUNK_TOKENS):
            part = tokens[start:start + CHUNK_TOKENS]
            chunks.append(text if len(tokens) <= CHUNK_TOKENS else encoder.tokenizer.decode(part, skip_special_tokens=True))
            ownership.append((index, len(part)))
    width = encoder.get_sentence_embedding_dimension()
    result = np.zeros((len(texts), width), dtype=np.float32)
    if chunks:
        vectors = encoder.encode(chunks, batch_size=batch_size, normalize_embeddings=True, show_progress_bar=False)
        for (index, weight), vector in zip(ownership, vectors):
            result[index] += weight * vector
        norms = np.linalg.norm(result, axis=1, keepdims=True)
        result /= np.where(norms > 0, norms, 1)
    return result, token_counts
