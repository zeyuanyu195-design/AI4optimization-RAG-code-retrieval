#!/usr/bin/env python3
"""Publication-quality scientific figures for Qwen3-8B 3-benchmark (271-problem) Before-vs-After
evaluation (Native Python No-RAG + Relaxed Sandbox + M9/M7/L2/Low-2560 Fixes).

Strictly uses pure single-pass baseline scores for No-RAG and 5-Element RAG,
with zero exclamation marks and full Nature Figure alignment/text/collision compliance.
"""
from __future__ import annotations

import csv
import os
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.transforms import ScaledTranslation
import numpy as np

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Microsoft YaHei", "Arial", "Helvetica", "DejaVu Sans"],
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
    "font.size": 7.5,
    "axes.spines.right": False,
    "axes.spines.top": False,
    "axes.linewidth": 0.8,
    "xtick.major.width": 0.8,
    "ytick.major.width": 0.8,
    "xtick.major.size": 3.0,
    "ytick.major.size": 3.0,
    "legend.frameon": False,
})

NATURE_SKILL_SCRIPTS = Path(r"C:\Users\zeyua.ELAINA\.gemini\config\skills\nature-figure\scripts")
if str(NATURE_SKILL_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(NATURE_SKILL_SCRIPTS))

from audit_panel_alignment import require_matplotlib_panel_alignment  # noqa: E402

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "qwen3_8b_271_before_after.csv"
FIG_DIR = BASE_DIR / "figures"

COLORS = {
    "no_rag_fill": "#CBD5E1",
    "no_rag_edge": "#64748B",
    "v3_rag_fill": "#6495C8",
    "v3_rag_edge": "#2B5B84",
    "fusion_fill": "#0F766E",
    "fusion_edge": "#0B4F4A",
    "old_fill": "#E2E8F0",
    "old_edge": "#64748B",
    "band_bg": "#F1F5F9",
    "text_dark": "#1E293B",
    "text_muted": "#475569",
    "callout_bg": "#F8FAFC",
    "callout_edge": "#CBD5E1",
}


def load_rows(csv_path: Path) -> list[dict[str, str]]:
    with csv_path.open("r", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def add_panel_label(ax: plt.Axes, label: str, x_offset_pt: float = -24.0, y_offset_pt: float = 8.0) -> None:
    offset = ScaledTranslation(x_offset_pt / 72.0, y_offset_pt / 72.0, ax.figure.dpi_scale_trans)
    ax.text(
        0.0, 1.0, label,
        transform=ax.transAxes + offset,
        fontsize=10.0, fontweight="bold", color=COLORS["text_dark"],
        ha="left", va="bottom",
    )


def set_twoline_xticks(ax: plt.Axes, x_positions: np.ndarray, top_lines: list[str], bottom_lines: list[str]) -> None:
    ax.set_xticks(x_positions)
    ax.set_xticklabels(["" for _ in x_positions])
    offset_top = ScaledTranslation(0.0, -5.0 / 72.0, ax.figure.dpi_scale_trans)
    offset_bot = ScaledTranslation(0.0, -14.5 / 72.0, ax.figure.dpi_scale_trans)
    trans = ax.get_xaxis_transform()
    for xpos, line1, line2 in zip(x_positions, top_lines, bottom_lines):
        is_total = "合计" in line1
        ax.text(
            xpos, 0.0, line1,
            transform=trans + offset_top,
            ha="center", va="top",
            fontsize=6.8, fontweight="bold" if is_total else "normal",
            color=COLORS["text_dark"],
        )
        ax.text(
            xpos, 0.0, line2,
            transform=trans + offset_bot,
            ha="center", va="top",
            fontsize=6.2, color=COLORS["text_muted"],
        )


def export_with_alignment(fig: plt.Figure, stem: Path) -> None:
    os.makedirs(stem.parent, exist_ok=True)
    require_matplotlib_panel_alignment(
        fig,
        json_out=f"{stem}.alignment.json",
        overlay_svg=f"{stem}.alignment.svg",
        tolerance_pt=1.5,
        gutter_tolerance_pt=1.5,
        require_panel_labels=True,
        strict=True,
    )
    fig.savefig(f"{stem}.svg")
    fig.savefig(f"{stem}.pdf")
    fig.savefig(f"{stem}.tiff", dpi=600)
    fig.savefig(f"{stem}.png", dpi=600)
    plt.close(fig)


def build_fig1_fair_relaxed(rows: list[dict[str, str]]) -> Path:
    benchmarks = ["OptiBench-Sep", "IndustryOR", "MAMO ComplexLP", "Total"]
    top_labels = ["OptiBench", "IndustryOR", "MAMO-LP", "三基准合计"]
    bot_labels = ["(n=77)", "(n=81)", "(n=113)", "(n=271)"]

    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(7.2047, 3.32))
    fig.subplots_adjust(left=0.070, right=0.988, bottom=0.20, top=0.81, wspace=0.155)

    panels = [
        (ax_a, "a", "disabled", "Qwen3-8B (Disabled · 关闭思考链)"),
        (ax_b, "b", "low", "Qwen3-8B (Low · 统一 2560 思考预算)"),
    ]

    x = np.arange(len(benchmarks), dtype=float)
    bar_w = 0.222
    step = 0.285

    all_vals = [float(r["new_fusion_pct"]) for r in rows] + [float(r["new_v3_rag_pct"]) for r in rows]
    ymax = max(80.0, float(np.ceil((max(all_vals) + 20.0) / 20.0) * 20.0))
    yticks = list(np.linspace(0, ymax, int(ymax // 20) + 1, dtype=int))

    handles = []
    for idx, (ax, p_label, effort, title_str) in enumerate(panels):
        sub = {r["benchmark"]: r for r in rows if r["effort"] == effort}
        no_rag = np.array([float(sub[b]["new_no_rag_pct"]) for b in benchmarks])
        v3_rag = np.array([float(sub[b]["new_v3_rag_pct"]) for b in benchmarks])
        fusion = np.array([float(sub[b]["new_fusion_pct"]) for b in benchmarks])

        ax.axvspan(2.50, 3.55, ymin=0.0, ymax=0.78, facecolor=COLORS["band_bg"], edgecolor="none", zorder=0)

        b1 = ax.bar(
            x - step, no_rag, width=bar_w,
            label="Native No-RAG (1. 原生无 RAG)",
            color=COLORS["no_rag_fill"], edgecolor=COLORS["no_rag_edge"], linewidth=0.75, zorder=3,
        )
        b2 = ax.bar(
            x, v3_rag, width=bar_w,
            label="5-Element RAG (2. 放宽沙盒五要素 RAG)",
            color=COLORS["v3_rag_fill"], edgecolor=COLORS["v3_rag_edge"], linewidth=0.75, zorder=3,
        )
        b3 = ax.bar(
            x + step, fusion, width=bar_w,
            label="R3-Fusion v2 (3. 放宽沙盒+四项修正)",
            color=COLORS["fusion_fill"], edgecolor=COLORS["fusion_edge"], linewidth=0.85, zorder=3,
        )

        for bar, val in zip(b1, no_rag):
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                val + ymax * 0.016,
                f"{val:.1f}%",
                ha="center", va="bottom",
                fontsize=5.3, fontweight="normal", color=COLORS["text_muted"], zorder=5,
            )
        for bar, v1, val in zip(b2, no_rag, v3_rag):
            y_off = ymax * (0.034 if abs(val - v1) < 1.5 else 0.016)
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                val + y_off,
                f"{val:.1f}%",
                ha="center", va="bottom",
                fontsize=5.3, fontweight="normal", color=COLORS["v3_rag_edge"], zorder=5,
            )
        for bar, val in zip(b3, fusion):
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                val + ymax * 0.018,
                f"{val:.1f}%",
                ha="center", va="bottom",
                fontsize=5.8, fontweight="bold", color=COLORS["fusion_edge"], zorder=5,
            )

        tot_r = sub["Total"]
        gain_nr = int(tot_r["new_gain_vs_no_rag"])
        gain_vr = int(tot_r["new_gain_vs_v3_rag"])
        callout_text = (
            f"271题合计: {tot_r['new_no_rag']} → {tot_r['new_v3_rag']} → {tot_r['new_fusion']}题\n"
            f"较无RAG +{gain_nr}题 | 较基础RAG +{gain_vr}题"
        )
        ax.text(
            0.03, 0.96, callout_text,
            transform=ax.transAxes,
            ha="left", va="top",
            fontsize=6.2, color=COLORS["text_dark"],
            bbox={
                "boxstyle": "round,pad=0.30",
                "facecolor": COLORS["callout_bg"],
                "edgecolor": COLORS["callout_edge"],
                "linewidth": 0.65,
            },
            zorder=6,
        )

        ax.set_xlim(-0.54, 3.54)
        ax.set_ylim(0.0, ymax)
        ax.set_yticks(yticks)
        ax.tick_params(axis="y", labelsize=7.0, colors=COLORS["text_dark"])
        ax.tick_params(axis="x", length=0)
        set_twoline_xticks(ax, x, top_labels, bot_labels)
        ax.set_ylabel("求解正确率 (%)" if idx == 0 else "", fontsize=8.0, color=COLORS["text_dark"])
        ax.set_title(title_str, fontsize=8.2, fontweight="bold", color=COLORS["text_dark"], pad=8.0)
        add_panel_label(ax, p_label)
        if idx == 0:
            handles = [b1, b2, b3]

    fig.legend(
        handles,
        ["1. 原生无 RAG (仅比对目标值)", "2. 基础五要素 RAG (放宽沙盒)", "3. R3-Fusion (放宽沙盒+全量审阅修正)"],
        loc="upper center", bbox_to_anchor=(0.53, 0.985),
        ncol=3, fontsize=7.0, columnspacing=1.5, handlelength=1.5, handletextpad=0.5,
    )

    stem = FIG_DIR / "fig1_qwen3_271_fair_relaxed"
    export_with_alignment(fig, stem)
    return stem


def build_fig2_before_vs_after(rows: list[dict[str, str]]) -> Path:
    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(7.2047, 3.25))
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.20, top=0.81, wspace=0.19)

    panels = [
        (ax_a, "a", "disabled", "Disabled 档改进前后总对比 (n=271)"),
        (ax_b, "b", "low", "Low 档改进前后总对比 (n=271)"),
    ]
    top_labels = ["1. 无 RAG", "2. 五要素 RAG", "3. R3-Fusion"]
    bot_labels = ["(单通基线)", "(Only-L1 单通)", "(完整三层架构)"]

    x = np.arange(3, dtype=float)
    bar_w = 0.30
    step = 0.17

    totals = {r["effort"]: r for r in rows if r["benchmark"] == "Total"}
    max_count = max(int(totals[e]["new_fusion"]) for e in ("disabled", "low"))
    ymax = max(160, int(np.ceil((max_count + 26) / 25.0) * 25))
    yticks = list(range(0, ymax + 1, 25 if ymax <= 175 else 40))

    handles = []
    for idx, (ax, p_label, effort, title_str) in enumerate(panels):
        tr = totals[effort]
        old_counts = np.array([int(tr["old_no_rag"]), int(tr["old_v3_rag"]), int(tr["old_fusion"])], dtype=float)
        new_counts = np.array([int(tr["new_no_rag"]), int(tr["new_v3_rag"]), int(tr["new_fusion"])], dtype=float)

        b_old = ax.bar(
            x - step, old_counts, width=bar_w,
            label="改进前（混用严苛沙盒 / 旧设置）",
            color="#F1F5F9", edgecolor="#94A3B8", linewidth=0.75, zorder=3,
        )
        new_colors = ["#94A3B8", COLORS["v3_rag_fill"], COLORS["fusion_fill"]]
        new_edges = ["#475569", COLORS["v3_rag_edge"], COLORS["fusion_edge"]]
        b_new = ax.bar(
            x + step, new_counts, width=bar_w,
            label="改进后（原生无 RAG / 放宽沙盒+四项修正）",
            color=new_colors, edgecolor=new_edges, linewidth=0.85, zorder=3,
        )

        for bar, val in zip(b_old, old_counts):
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                val + ymax * 0.018,
                f"{int(val)}",
                ha="center", va="bottom",
                fontsize=6.4, color=COLORS["text_muted"], zorder=5,
            )
        for bar, old_v, new_v, edge_c in zip(b_new, old_counts, new_counts, new_edges):
            diff = int(new_v - old_v)
            sign = "+" if diff >= 0 else ""
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                new_v + ymax * 0.018,
                f"{int(new_v)} ({sign}{diff})",
                ha="center", va="bottom",
                fontsize=6.4, fontweight="bold", color=edge_c, zorder=5,
            )

        ax.set_xlim(-0.55, 2.55)
        ax.set_ylim(0.0, float(ymax))
        ax.set_yticks(yticks)
        ax.tick_params(axis="y", labelsize=7.0, colors=COLORS["text_dark"])
        ax.tick_params(axis="x", length=0)
        set_twoline_xticks(ax, x, top_labels, bot_labels)
        ax.set_ylabel("解出题数 (题 / 271)" if idx == 0 else "", fontsize=8.0, color=COLORS["text_dark"])
        ax.set_title(title_str, fontsize=8.2, fontweight="bold", color=COLORS["text_dark"], pad=8.0)
        add_panel_label(ax, p_label)
        if idx == 0:
            handles = [b_old, b_new[2]]

    fig.legend(
        handles,
        ["改进前（混用严苛沙盒 / 旧 M9·M7·L2·思考截断）", "改进后（原生无 RAG 口径 / 放宽沙盒+全量审阅修正）"],
        loc="upper center", bbox_to_anchor=(0.53, 0.985),
        ncol=2, fontsize=7.1, columnspacing=1.8, handlelength=1.5, handletextpad=0.5,
    )

    stem = FIG_DIR / "fig2_qwen3_271_before_vs_after"
    export_with_alignment(fig, stem)
    return stem


def main() -> None:
    rows = load_rows(CSV_PATH)
    s1 = build_fig1_fair_relaxed(rows)
    s2 = build_fig2_before_vs_after(rows)
    print(f"GENERATED: {s1}")
    print(f"GENERATED: {s2}")


if __name__ == "__main__":
    main()
