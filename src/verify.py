"""Verification stage -> Returns a list of issues; empty list means pass
"""
from pathlib import Path


def verify_deliverables(out_dir: Path, task_dir: Path) -> list[str]:
    issues: list[str] = []
    files = [p for p in out_dir.iterdir() if p.is_file() and p.name != "run_log.json"]
    if not files:
        issues.append("No deliverable files were written to the output directory.")
    for p in files:
        if p.suffix in {".md", ".txt"} and not p.read_text().strip():
            issues.append(f"{p.name} is empty.")
    return issues
