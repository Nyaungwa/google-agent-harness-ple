from pathlib import Path

from openpyxl import load_workbook


def read_sheet(root: Path, path: str, sheet: str | None = None, max_rows: int = 200) -> str:
    wb = load_workbook(root / path, data_only=True, read_only=True)
    ws = wb[sheet] if sheet else wb.active
    rows = []
    for i, row in enumerate(ws.iter_rows(values_only=True)):
        if i >= max_rows:
            rows.append("... truncated")
            break
        rows.append(" | ".join("" if c is None else str(c) for c in row))
    return "\n".join(rows)
