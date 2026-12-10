from pathlib import Path


def build_file_index(task_dir: Path, max_files: int = 400) -> str:
    """Compact listing of the project folder so the model knows what exists."""
    lines = ["Project files:"]
    for i, p in enumerate(sorted(task_dir.rglob("*"))):
        if p.is_file():
            if i >= max_files:
                lines.append("... truncated")
                break
            lines.append(f"- {p.relative_to(task_dir)} ({p.stat().st_size} bytes)")
    return "\n".join(lines)


def compact_history(messages: list[dict], keep_last: int = 12) -> list[dict]:
    """Placeholder: keep system + brief + last N messages.

    Upgrade later: summarise dropped tool output into a running notes block.
    """
    if len(messages) <= keep_last + 2:
        return messages
    return messages[:2] + messages[-keep_last:]
