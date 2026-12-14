"""Main agent loop: plan, act with tools, verify, finish.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from .config import Config
from .context import build_file_index, compact_history
from .tools import TOOLS, call_tool
from .verify import verify_deliverables


def call_model(cfg: Config, messages: list[dict], tools: list[dict]) -> dict:
    """Return {'text': str, 'tool_calls': [{'name': str, 'args': dict}]}."""
    raise NotImplementedError("Model provider integration is not implemented")


def run_task(cfg: Config, task_dir: Path, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    brief = (task_dir / "brief.md").read_text() if (task_dir / "brief.md").exists() else ""
    system = (
        "You are an engineering agent. Work only from the project files. "
        "State units on every number. Cite the drawing sheet or code clause "
        "behind each decision. Save deliverables to the output directory."
    )
    messages = [{"role": "system", "content": system}, {"role": "user", "content": brief}]
    if cfg.use_file_index:
        messages.append({"role": "user", "content": build_file_index(task_dir)})

    log = []
    start = time.time()
    for step in range(cfg.max_steps):
        if cfg.use_summaries:
            messages = compact_history(messages)
        reply = call_model(cfg, messages, TOOLS)
        log.append({"step": step, "reply": reply})
        if not reply["tool_calls"]:
            if cfg.use_verify:
                issues = verify_deliverables(out_dir, task_dir)
                if issues:
                    messages.append({"role": "user", "content": "Fix these issues:\n" + "\n".join(issues)})
                    continue
            break
        for tc in reply["tool_calls"]:
            result = call_tool(tc["name"], tc["args"], task_dir, out_dir)
            messages.append({"role": "tool", "name": tc["name"], "content": result})

    summary = {"steps": len(log), "seconds": round(time.time() - start, 1)}
    (out_dir / "run_log.json").write_text(json.dumps({"summary": summary, "log": log}, indent=2, default=str))
    return summary
