# -*- coding: utf-8 -*-
"""Compile Before-vs-After 3-benchmark (271-problem: OptiBench-Sep 77, IndustryOR 81,
MAMO ComplexLP 113) results for Qwen3-8B across Disabled and Low thinking tiers:
  - Old Strict Regime (outputs_qwen3_8b):
      1. Strict Sandbox No-RAG (pure single-pass init_correct)
      2. Strict Sandbox 5-Element RAG (Only-L1 pure single-pass init_correct)
      3. Old R3-Fusion (--preset v3, strict sandbox + old M9/M7/L2 + Low 512/1024 cutoff)
  - New Fair & Relaxed Regime (outputs_qwen3_8b_native_norag + outputs_qwen3_8b_relaxed271_v2):
      1. Native Python Solver No-RAG (pure single-pass objective match; Low uses unified 2560 cap)
      2. Relaxed Sandbox 5-Element RAG (Only-L1 pure single-pass init_correct)
      3. Fixed & Relaxed R3-Fusion (--preset v3 + relaxed sandbox + M9/M7/L2 fixes + Low 2560 cap)
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(r"D:\AI4optimization")
OLD_DIR = ROOT / "analysis/v4_2/qwen3_8b_h100/outputs_qwen3_8b"
OUT_DIR = ROOT / "analysis/v4_2/qwen3_8b_relaxed_271"
NAT_DIR = OUT_DIR / "outputs_qwen3_8b_native_norag"
V2_DIR = OUT_DIR / "outputs_qwen3_8b_relaxed271_v2"
NEW_DIR = OUT_DIR / "outputs_qwen3_8b_relaxed271_v3"

BENCHES = [
    ("optibench_sep", "OptiBench-Sep", 77),
    ("industryor_pure_81", "IndustryOR", 81),
    ("mamo_complexlp_pure_113", "MAMO ComplexLP", 113),
]


def truthy(v) -> bool:
    return str(v).strip().lower() in ("true", "1", "yes")


def score_arm(b_dir: Path, prefix: str, exp_n: int, col: str) -> int:
    seen = set()
    total = 0
    for sdir in sorted(b_dir.glob(f"{prefix}_s*")):
        sobj_fp = sdir / "summary.json"
        scsv_fp = sdir / "scores.csv"
        if not sobj_fp.is_file() or not scsv_fp.is_file():
            continue
        sobj = json.loads(sobj_fp.read_text(encoding="utf-8"))
        if not sobj.get("complete"):
            continue
        with scsv_fp.open("r", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                cid = r["case_id"]
                assert cid not in seen, f"Duplicate {cid} in {b_dir}/{prefix}"
                seen.add(cid)
                total += int(truthy(r[col]))
    assert len(seen) == exp_n, f"Incomplete {b_dir}/{prefix}: {len(seen)}/{exp_n}"
    return total


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    summary = {}

    for eff in ("disabled", "low"):
        summary[eff] = {}
        tot = {
            "old_no_rag": 0, "old_v3_rag": 0, "old_fusion": 0,
            "v2_v3_rag": 0, "v2_fusion": 0,
            "new_no_rag": 0, "new_v3_rag": 0, "new_fusion": 0,
            "new_ns_only": 0, "new_r2_only": 0,
            "nat_low1024_no_rag": 0,
        }
        for bkey, blabel, exp_n in BENCHES:
            old_nr = score_arm(OLD_DIR / eff / bkey, "no_rag", exp_n, "init_correct")
            old_vr = score_arm(OLD_DIR / eff / bkey, "v3_rag", exp_n, "init_correct")
            old_fu = score_arm(OLD_DIR / eff / bkey, "v3_fusion", exp_n, "selected_correct")

            v2_vr = score_arm(V2_DIR / eff / bkey, "v3_rag", exp_n, "init_correct")
            v2_fu = score_arm(V2_DIR / eff / bkey, "v3_fusion", exp_n, "selected_correct")

            nat_1024 = score_arm(NAT_DIR / eff / bkey, "native_no_rag", exp_n, "init_correct")
            if eff == "disabled":
                new_nr = nat_1024
            else:
                new_nr = score_arm(V2_DIR / eff / bkey, "native_no_rag", exp_n, "init_correct")

            new_vr = score_arm(NEW_DIR / eff / bkey, "v3_rag", exp_n, "init_correct")
            new_fu = score_arm(NEW_DIR / eff / bkey, "v3_fusion", exp_n, "selected_correct")
            new_ns = score_arm(NEW_DIR / eff / bkey, "v3_fusion", exp_n, "ns_correct")
            new_r2 = score_arm(NEW_DIR / eff / bkey, "v3_fusion", exp_n, "r2_correct")

            tot["old_no_rag"] += old_nr
            tot["old_v3_rag"] += old_vr
            tot["old_fusion"] += old_fu
            tot["v2_v3_rag"] += v2_vr
            tot["v2_fusion"] += v2_fu
            tot["new_no_rag"] += new_nr
            tot["new_v3_rag"] += new_vr
            tot["new_fusion"] += new_fu
            tot["new_ns_only"] += new_ns
            tot["new_r2_only"] += new_r2
            tot["nat_low1024_no_rag"] += nat_1024

            rec = {
                "effort": eff,
                "benchmark": blabel,
                "n": exp_n,
                "old_no_rag": old_nr,
                "old_v3_rag": old_vr,
                "old_fusion": old_fu,
                "v2_v3_rag": v2_vr,
                "v2_fusion": v2_fu,
                "new_no_rag": new_nr,
                "new_v3_rag": new_vr,
                "new_fusion": new_fu,
                "new_ns_branch": new_ns,
                "new_r2_branch": new_r2,
                "new_no_rag_pct": f"{new_nr / exp_n * 100:.2f}",
                "new_v3_rag_pct": f"{new_vr / exp_n * 100:.2f}",
                "new_fusion_pct": f"{new_fu / exp_n * 100:.2f}",
                "old_fusion_pct": f"{old_fu / exp_n * 100:.2f}",
                "v2_fusion_pct": f"{v2_fu / exp_n * 100:.2f}",
                "delta_fusion_vs_old": new_fu - old_fu,
                "delta_fusion_vs_v2": new_fu - v2_fu,
                "new_gain_vs_no_rag": new_fu - new_nr,
                "new_gain_vs_v3_rag": new_fu - new_vr,
            }
            rows.append(rec)
            summary[eff][bkey] = rec

        tot_rec = {
            "effort": eff,
            "benchmark": "Total",
            "n": 271,
            "old_no_rag": tot["old_no_rag"],
            "old_v3_rag": tot["old_v3_rag"],
            "old_fusion": tot["old_fusion"],
            "v2_v3_rag": tot["v2_v3_rag"],
            "v2_fusion": tot["v2_fusion"],
            "new_no_rag": tot["new_no_rag"],
            "new_v3_rag": tot["new_v3_rag"],
            "new_fusion": tot["new_fusion"],
            "new_ns_branch": tot["new_ns_only"],
            "new_r2_branch": tot["new_r2_only"],
            "new_no_rag_pct": f"{tot['new_no_rag'] / 271 * 100:.2f}",
            "new_v3_rag_pct": f"{tot['new_v3_rag'] / 271 * 100:.2f}",
            "new_fusion_pct": f"{tot['new_fusion'] / 271 * 100:.2f}",
            "old_fusion_pct": f"{tot['old_fusion'] / 271 * 100:.2f}",
            "v2_fusion_pct": f"{tot['v2_fusion'] / 271 * 100:.2f}",
            "delta_fusion_vs_old": tot["new_fusion"] - tot["old_fusion"],
            "delta_fusion_vs_v2": tot["new_fusion"] - tot["v2_fusion"],
            "new_gain_vs_no_rag": tot["new_fusion"] - tot["new_no_rag"],
            "new_gain_vs_v3_rag": tot["new_fusion"] - tot["new_v3_rag"],
        }
        rows.append(tot_rec)
        summary[eff]["total_271"] = {**tot_rec, "nat_low1024_no_rag": tot["nat_low1024_no_rag"]}

    with (OUT_DIR / "qwen3_8b_271_before_after.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (OUT_DIR / "qwen3_8b_271_before_after.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
