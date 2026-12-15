"""V4.2 evaluation report generator: Table 1 First-Pass, Table 2 Equal-Repair Blind, 2x2 Factorial, Cross-Family (160q), Tokens & Sign Tests."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from io import StringIO
import json
import math
from pathlib import Path
import tempfile

from .data import OUTPUT, RUNS, dump, problems, read

SUCCESS = {"correct", "correct_infeasible"}
DEFAULT_ARMS = ("A", "B", "S0", "S1", "S2", "S3", "D")


def exact_sign_p(gained: int, lost: int) -> float:
    n = gained + lost
    if n == 0:
        return 1.0
    k = min(gained, lost)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def paired_diff(lhs: set[str], rhs: set[str], n: int) -> dict:
    gained = sorted(lhs - rhs)
    lost = sorted(rhs - lhs)
    delta = len(gained) - len(lost)
    return {
        "delta": delta,
        "delta_pp": round(100.0 * delta / n, 2) if n else 0.0,
        "gained": len(gained),
        "lost": len(lost),
        "two_sided_p": round(exact_sign_p(len(gained), len(lost)), 6),
        "gained_ids": gained,
        "lost_ids": lost,
    }


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf8", newline="") as f:
        f.write(text)
        tmp = Path(f.name)
    tmp.replace(path)


def _usage_by_stage(folder: Path, valid_cases: set[str]) -> dict:
    path = folder / "api_usage.jsonl"
    if not path.is_file():
        return {"total_tokens": 0, "calls": 0, "by_stage": {}}
    by_stage: dict[str, dict] = {}
    total_tokens = 0
    calls = 0
    with path.open("rb") as fp:
        for line in fp:
            if not line.strip():
                continue
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if ev.get("cache_hit"):
                continue
            cid = ev.get("case_id", "")
            if cid and valid_cases and cid not in valid_cases:
                continue
            st = ev.get("stage") or "unknown"
            u = ev.get("usage") or {}
            tok = u.get("total_tokens")
            if tok is None and "prompt_tokens" in u and "completion_tokens" in u:
                tok = int(u["prompt_tokens"]) + int(u["completion_tokens"])
            tok = int(tok) if isinstance(tok, int) and tok >= 0 else 0
            rec = by_stage.setdefault(st, {"calls": 0, "tokens": 0})
            rec["calls"] += 1
            rec["tokens"] += tok
            total_tokens += tok
            calls += 1
    return {"total_tokens": total_tokens, "calls": calls, "by_stage": by_stage}


def _anchor_same_family_ids(root: Path, effort: str, ids: list[str], arms: list[str]) -> set[str]:
    """Identify cases whose Top-1 whole-case anchor comes from MIPLIB-NL (for cross-family reporting)."""
    same_family = set()
    for q in ids:
        for a in ("S3", "D", "S0", "S1", "S2", "B"):
            if a not in arms:
                continue
            ref_path = root / effort / a / "cases" / q / "references.json"
            if ref_path.is_file():
                refs = read(ref_path)
                if "MIPLIB-NL" in (refs.get("anchor_sources") or []):
                    same_family.add(q)
                break
    return same_family


def build_report(root: Path, effort: str, ids: list[str], arms: list[str] | tuple[str, ...] = DEFAULT_ARMS) -> dict:
    root = Path(root)
    arms = list(arms)
    records: dict[str, dict[str, dict]] = {a: {} for a in arms}
    for a in arms:
        cases_dir = root / effort / a / "cases"
        for q in ids:
            p = cases_dir / q / "result.json"
            if p.is_file():
                try:
                    records[a][q] = read(p)
                except ValueError:
                    continue

    # Per-arm progress + common intersections (core4 and all active arms)
    progress = {a: len(records[a]) for a in arms}
    active_arms = [a for a in arms if progress[a] > 0]
    common_all = sorted(set.intersection(*(set(records[a]) for a in active_arms))) if active_arms else []
    core4 = [a for a in ("A", "B", "S3", "D") if a in arms]
    common_core = sorted(set.intersection(*(set(records[a]) for a in core4))) if core4 and all(progress[a] > 0 for a in core4) else []
    same_family = _anchor_same_family_ids(root, effort, ids, arms)

    def summarize_set(subset_ids: list[str], target_arms: list[str]) -> dict:
        n = len(subset_ids)
        first_hits = {a: {q for q in subset_ids if records[a][q].get("first_status") in SUCCESS} for a in target_arms}
        blind_hits = {a: {q for q in subset_ids if records[a][q].get("status") in SUCCESS} for a in target_arms}
        repairs = {a: sum(bool(records[a][q].get("repaired")) for q in subset_ids) for a in target_arms}
        statuses = {a: dict(Counter(records[a][q].get("status", "") for q in subset_ids)) for a in target_arms}
        arm_stats = {}
        for a in target_arms:
            fc, bc = len(first_hits[a]), len(blind_hits[a])
            arm_stats[a] = {
                "n": n,
                "first_correct": fc,
                "first_pct": round(100.0 * fc / n, 2) if n else 0.0,
                "repaired_count": repairs[a],
                "repair_gain": bc - fc,
                "blind_correct": bc,
                "blind_pct": round(100.0 * bc / n, 2) if n else 0.0,
                "statuses": statuses[a],
            }
        pairs = {}
        for lhs, rhs in (("B", "A"), ("S3", "A"), ("S3", "B"), ("D", "A"), ("D", "B"), ("D", "S3"), ("S1", "S0"), ("S2", "S0"), ("S3", "S0")):
            if lhs in target_arms and rhs in target_arms and n > 0:
                pairs[f"{lhs}_vs_{rhs}"] = {
                    "first": paired_diff(first_hits[lhs], first_hits[rhs], n),
                    "blind": paired_diff(blind_hits[lhs], blind_hits[rhs], n),
                }
        return {"n": n, "arms": arm_stats, "pairs": pairs}

    core_summary = summarize_set(common_core, core4) if common_core else {}
    core_xfamily_ids = [q for q in common_core if q not in same_family]
    core_xfamily = summarize_set(core_xfamily_ids, core4) if core_xfamily_ids else {}
    all_summary = summarize_set(common_all, active_arms) if common_all else {}
    usage = {a: _usage_by_stage(root / effort / a, set(ids)) for a in arms}

    # Gated completion diagnostics for D
    d_gate = {"triggered": 0, "skipped": 0, "edited": 0, "unchanged": 0, "rejected_only": 0}
    if "D" in records:
        for q in records["D"]:
            pp = root / effort / "D" / "cases" / q / "plan.json"
            if not pp.is_file():
                continue
            pl = read(pp)
            g = pl.get("gate") or {}
            if g.get("triggered"):
                d_gate["triggered"] += 1
                hist = pl.get("history") or []
                if any(h.get("stage") == "edited" for h in hist):
                    d_gate["edited"] += 1
                elif any(h.get("stage") == "unchanged" for h in hist):
                    d_gate["unchanged"] += 1
                elif any(h.get("stage") == "rejected" for h in hist):
                    d_gate["rejected_only"] += 1
            else:
                d_gate["skipped"] += 1

    summary = {
        "effort": effort,
        "expected_cases": len(ids),
        "progress": progress,
        "same_family_anchors": len(same_family),
        "core4": core_summary,
        "core4_cross_family": core_xfamily,
        "all_active": all_summary,
        "usage": usage,
        "d_gate_stats": d_gate,
    }

    out_dir = root / effort / "report"
    out_dir.mkdir(parents=True, exist_ok=True)
    dump(out_dir / "summary.json", summary)

    # Write per-case CSV
    cols = ["case_id", "same_family_anchor"] + [f"{a}_{k}" for a in arms for k in ("first", "blind", "repaired")]
    buf = StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=cols)
    writer.writeheader()
    for q in ids:
        row = {"case_id": q, "same_family_anchor": int(q in same_family)}
        for a in arms:
            r = records[a].get(q)
            row[f"{a}_first"] = r.get("first_status", "") if r else ""
            row[f"{a}_blind"] = r.get("status", "") if r else ""
            row[f"{a}_repaired"] = int(bool(r.get("repaired"))) if r else ""
        writer.writerow(row)
    _atomic_write(out_dir / "cases.csv", buf.getvalue())

    # Render clean Markdown summary
    lines = [
        f"# V4.2 MIPLIB-NL 对照报告（`{effort}` 档）",
        "",
        f"目标题数：{len(ids)} 题。统一 `SANDBOX_RULES`，全组对等开放 1 次构建修复，关闭判分反馈复查，盲评求解上限 3,600 秒。",
        "",
        "## 完成进度与 Token 用量",
        "",
        "| 组别 | 已完成 | 总 Token | 补全 Token | 生成 Token | 修复 Token |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for a in arms:
        u = usage[a]
        bs = u["by_stage"]
        lines.append(
            f"| {a} | {progress[a]}/{len(ids)} | {u['total_tokens']:,} | "
            f"{bs.get('completion', {}).get('tokens', 0):,} | "
            f"{bs.get('generation', {}).get('tokens', 0):,} | "
            f"{bs.get('repair', {}).get('tokens', 0):,} |"
        )

    def append_block(title: str, blk: dict):
        if not blk or not blk.get("n"):
            return
        n = blk["n"]
        lines.extend([
            "",
            f"## {title}（共同完成 {n} 题）",
            "",
            "| 组别 | Table 1: 首份代码正确 | 构建修复触发 / 救回 | Table 2: 同修盲评正确 |",
            "|---|---:|---:|---:|",
        ])
        for a, st in blk["arms"].items():
            lines.append(
                f"| {a} | {st['first_correct']}/{n}（{st['first_pct']:.2f}%） | "
                f"{st['repaired_count']} / +{st['repair_gain']} | "
                f"{st['blind_correct']}/{n}（{st['blind_pct']:.2f}%） |"
            )
        if blk.get("pairs"):
            lines.extend([
                "",
                "| 配对比较 | 首轮净增（翻正/翻负, p） | 盲评净增（翻正/翻负, p） |",
                "|---|---|---|",
            ])
            for name, pd in blk["pairs"].items():
                f, b = pd["first"], pd["blind"]
                lines.append(
                    f"| {name} | {f['delta']:+d} 题（{f['gained']}/{f['lost']}, p={f['two_sided_p']:.4g}） | "
                    f"{b['delta']:+d} 题（{b['gained']}/{b['lost']}, p={b['two_sided_p']:.4g}） |"
                )

    append_block("Phase 1 核心四臂对照（A / B / S3 / D）", core_summary)
    append_block("跨题族泛化子集（排除 MIPLIB-NL 同族整案锚点）", core_xfamily)
    if len(active_arms) > len(core4):
        append_block("全量 2×2 因子对照（全部活跃组别）", all_summary)

    lines.extend([
        "",
        "## D 组门控补全统计",
        "",
        f"- 触发门控：{d_gate['triggered']} 题（采纳增补/修订 {d_gate['edited']}、无改动 {d_gate['unchanged']}、仅拒收 {d_gate['rejected_only']}）；跳过门控：{d_gate['skipped']} 题。",
        "",
    ])
    _atomic_write(out_dir / "README.md", "\n".join(lines))
    return summary


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=OUTPUT / "miplib194/matrix")
    p.add_argument("--effort", default="low")
    p.add_argument("--arms", nargs="+", default=list(DEFAULT_ARMS))
    args = p.parse_args(argv)
    ids = problems(RUNS["miplib"])
    s = build_report(args.root, args.effort, ids, args.arms)
    print(json.dumps(s["progress"], ensure_ascii=False))


if __name__ == "__main__":
    main()
