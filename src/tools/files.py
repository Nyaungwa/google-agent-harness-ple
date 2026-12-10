import re
from pathlib import Path


def _safe(root: Path, rel: str) -> Path:
    p = (root / rel).resolve()
    if root.resolve() not in p.parents and p != root.resolve():
        raise ValueError("Path escapes project directory")
    return p


def list_files(root: Path, subdir: str = "") -> str:
    base = _safe(root, subdir)
    return "\n".join(str(p.relative_to(root)) for p in sorted(base.rglob("*")) if p.is_file()) or "(empty)"


def read_file(root: Path, path: str, offset: int = 0, limit: int = 200) -> str:
    lines = _safe(root, path).read_text(errors="replace").splitlines()
    chunk = lines[offset : offset + limit]
    return "\n".join(f"{offset + i + 1}\t{l}" for i, l in enumerate(chunk)) + (
        f"\n[{len(lines)} lines total]" if len(lines) > offset + limit else ""
    )


def search_files(root: Path, pattern: str, max_hits: int = 50) -> str:
    rx = re.compile(pattern, re.I)
    hits = []
    for p in root.rglob("*"):
        if p.is_file() and p.suffix.lower() in {".txt", ".md", ".csv", ".json", ".xml", ".ifc"}:
            for n, line in enumerate(p.read_text(errors="replace").splitlines(), 1):
                if rx.search(line):
                    hits.append(f"{p.relative_to(root)}:{n}: {line[:160]}")
                    if len(hits) >= max_hits:
                        return "\n".join(hits)
    return "\n".join(hits) or "no matches"


def write_output(out_dir: Path, name: str, content: str) -> str:
    out_dir.mkdir(parents=True, exist_ok=True)
    p = _safe(out_dir, name)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content)
    return f"wrote {name} ({len(content)} chars)"
