"""Run every public task with the chosen flags and append a row to experiments/log.md
"""
import argparse
from pathlib import Path

from ple_harness.config import Config
from ple_harness.loop import run_task

ap = argparse.ArgumentParser()
ap.add_argument("--name", required=True, help="experiment name, e.g. baseline")
ap.add_argument("--verify", action="store_true")
ap.add_argument("--calc", action="store_true")
ap.add_argument("--index", action="store_true")
ap.add_argument("--summaries", action="store_true")
a = ap.parse_args()

cfg = Config(use_verify=a.verify, use_calc_tool=a.calc, use_file_index=a.index, use_summaries=a.summaries)
for task in sorted(p for p in Path("tasks").iterdir() if p.is_dir()):
    print(task.name, run_task(cfg, task, cfg.runs_dir / a.name / task.name))
