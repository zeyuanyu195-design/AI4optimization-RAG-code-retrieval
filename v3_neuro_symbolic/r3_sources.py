"""Resolve the actual programs used by the MIPLIB NS and R2 branches."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
BRANCH = {"NS": "ablation_a_ns", "R2": "round2_cegar_refined", "R3": "round3_comparative_ns"}


def program(root: Path, qid: str, branch: str, record: dict) -> Path:
    if not qid or Path(qid).name != qid or ":" in qid:
        raise ValueError("Invalid problem ID")
    if branch == "NS":
        if not record.get("ns_repaired"):
            sub = "rag_repair" if record.get("repaired") else "rag"
            return HERE.parent / "v3_miplib_high/generated_code" / sub / f"{qid}.py"
        folder = root / BRANCH[branch] / "repaired_code"
    elif branch == "R2":
        repaired = {"build_recovery": "recovered_build_code", "cegar_accepted": "cegar_repaired_code"}
        mode = record.get("r2_mode")
        if mode not in repaired:
            sub = "generated_code_L1" if record.get("repaired_L1") else "generated_code"
            return HERE / "ablation_b_pitfalls_ns" / sub / f"{qid}.py"
        folder = root / BRANCH[branch] / repaired[mode]
    else:
        raise ValueError("Expected NS or R2")
    retry = folder / f"{qid}_b.py"
    return retry if retry.is_file() else folder / f"{qid}.py"
