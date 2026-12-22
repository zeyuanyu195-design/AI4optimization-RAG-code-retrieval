"""Read-only, post-score paired comparison of A (control), B (symmetric) and C (complementary)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .data import read
from .r3_diagnose import _snapshot
from .r3_plus import _sha


def _changes(before, after):
    gained = sorted(after - before)
    lost = sorted(before - after)
    return dict(gained=gained, lost=lost, net=len(gained) - len(lost))


def compare(baseline, symmetric, complementary):
    roots = [Path(p).resolve() for p in (baseline, symmetric, complementary)]
    configs = [read(root / "configuration.json") for root in roots]
    for key in ("revision", "public_inputs", "model", "v3_inputs", "sandbox_mode"):
        if any(c.get(key) != configs[0].get(key) for c in configs[1:]):
            raise ValueError(f"Different {key} across arms")
    a, b, c = (cfg["settings"] for cfg in configs)
    if (a["planning"] != "off" or a["local_rag"] != "off" or a["completion"] != "off"
            or a["whole_rag"] != "on" or b["planning"] == "off"
            or b["branch_mode"] != "symmetric" or c["branch_mode"] != "complementary"):
        raise ValueError("Expected an R3 control, symmetric Fusion and complementary Fusion")
    if dict(b, branch_mode="complementary") != c:
        raise ValueError("B and C must differ only by branch mode")
    for key in ("anchors", "whole_rag", "solver_limit", "build_limit", "budget", "selection"):
        if a[key] != b[key]:
            raise ValueError(f"Different {key} across arms")

    ids = set(configs[0]["public_inputs"])
    correct, prompt_hashes, selections = [], [], []
    for root in roots:
        _, results = _snapshot(root)
        if set(results) != ids:
            raise ValueError("Run and configured question sets differ")
        correct.append({q for q, (_, record, _) in results.items() if record["correct"]})
        if len(correct[-1]) != read(root / "summary.json")["correct"]:
            raise ValueError("Score table disagrees with summary")
        hashes, choices = {}, {}
        for q in ids:
            folder = root / "cases" / q
            frozen = read(folder / "frozen.json")
            for name in ("anchors.json", "NS/request.json", "R2/request.json", "selected/public.json"):
                if _sha(folder / name) != frozen.get(name):
                    raise ValueError(f"Changed {name} for {q}")
            if results[q][1] != dict(read(folder / "selected/public.json"), correct=q in correct[-1]):
                raise ValueError(f"Scored and frozen candidates differ for {q}")
            anchor = read(folder / "anchors.json")
            choices[q] = (anchor["accepted_ids"], anchor["prompt_hashes"])
            hashes[q] = (frozen["NS/request.json"], frozen["R2/request.json"])
        selections.append(choices)
        prompt_hashes.append(hashes)

    if not selections[0] == selections[1] == selections[2]:
        raise ValueError("Different whole-case selections or original prompts")
    if any(prompt_hashes[0][q][1] != prompt_hashes[2][q][1] for q in ids):
        raise ValueError("C failed to preserve the original R2 prompt")
    # Independently sampled plans may differ even with identical selection caches.
    differences = sorted(q for q in ids if prompt_hashes[1][q][0] != prompt_hashes[2][q][0])
    return dict(n=len(ids), correct=dict(zip("ABC", map(len, correct))),
                B_vs_A=_changes(correct[0], correct[1]), C_vs_A=_changes(correct[0], correct[2]),
                C_vs_B=_changes(correct[1], correct[2]), different_ns_prompts_B_C=differences)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "symmetric", "complementary"):
        p.add_argument(name, type=Path)
    print(json.dumps(compare(**vars(p.parse_args())), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
