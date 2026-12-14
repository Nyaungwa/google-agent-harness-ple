import argparse
from pathlib import Path

from ple_harness.config import Config
from ple_harness.loop import run_task

ap = argparse.ArgumentParser()
ap.add_argument("--task", required=True)
ap.add_argument("--verify", action="store_true")
ap.add_argument("--calc", action="store_true")
ap.add_argument("--index", action="store_true")
ap.add_argument("--summaries", action="store_true")
a = ap.parse_args()

cfg = Config(use_verify=a.verify, use_calc_tool=a.calc, use_file_index=a.index, use_summaries=a.summaries)
task = Path(a.task)
print(run_task(cfg, task, cfg.runs_dir / task.name))
