"""Compatibility entry for the same blind baseline as Fusion with planning disabled."""
from __future__ import annotations

from .r3_front import SEARCH_FIELDS
from .r3_fusion import FusionSettings, main as fusion_main, run as run_fusion
from .r3_rerank import _load_v3_rerank, _rerank_case  # Re-export existing helper names.
from .retrieval import Index


def run(work, ids, out, make_client, *, solver_limit=3600, build_limit=60,
        workers=1, metadata=None, anchors="rerank", budget="per_solve", rerank_cache=None):
    cfg = FusionSettings(planning="off", local_rag="off", completion="off",
                         solver_limit=solver_limit, build_limit=build_limit,
                         anchors=anchors, budget=budget)
    return run_fusion(work, ids, out, cfg, Index(fields=SEARCH_FIELDS), make_client,
                      workers=workers, metadata=metadata, rerank_cache=rerank_cache)


def main(argv=None):
    return fusion_main(argv, baseline=True)


if __name__ == "__main__":
    raise SystemExit(main())
