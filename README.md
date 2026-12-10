# PLE Harness

Open-source agent harness for Google's **Physical-Engineering's Last Exam (PLE)** on Kaggle.

It takes a raw engineering project folder and a task brief, runs a model through a plan, act, verify loop, and writes graded deliverables.

## Layout

```
src/ple_harness/
  config.py        run settings (model, budgets, paths)
  loop.py          main agent loop
  context.py       context management (summaries, file index)
  verify.py        verification stage (constraints, units, clauses)
  tools/
    files.py       list/read/search project files
    sheets.py      spreadsheet read/write
    calc.py        unit-safe calculations
    cad.py         IFC/CAD helpers (stub)
scripts/
  run_task.py      run one task
  run_dev.py       run all public tasks, write results
tasks/             public tasks + eval container (not committed)
runs/              per-run logs and outputs (not committed)
experiments/       ablation log (committed)
writeup/           Kaggle Writeup draft
tests/
```

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e .
export GEMINI_API_KEY=...        # or the key for your sponsored model
python scripts/run_task.py --task tasks/<task_dir>
```

## Method

1. **Baseline:** plain loop, no verification. Record score.
2. **One change at a time:** verification pass, calc tool, context index, etc.
3. **Log every run** in `experiments/log.md` with score, cost and notes.
4. **Writeup:** ablation table is the core of the Kaggle Writeup.

