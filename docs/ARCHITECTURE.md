# How this repo works (plain-English map)

**The big idea.** The competition gives your program an engineering job. Your program talks to an AI model, and the model reads project files and writes the answer files. The graders then score those files. Your repo is the "program in the middle".

## Top-level files

- **`submission.yaml`** is the entry form. It names your entry, the AI model you use, and the commands to install and start your program.
- **`serve.py`** is the front door. The grader connects here for each task. It hands the task to `harness.py`.
- **`harness.py`** is the brain's manager. It starts a coding agent called Pi, gives it the task and a short instruction (the `NOTE`), and returns Pi's last message. **This is the main file you will change.**
- **`taskbridge.py`** is the phone line to the grader. It handles the protocol: run a command, read a file, write a file, report cost, say "done". You should rarely edit it.
- **`task-tools.ts`** gives Pi its hands. Pi's read, write, edit and bash tools are rerouted so they act on the task's computer, not yours.
- **`package.json` / `package-lock.json`** pin the exact Pi version. **`requirements.txt`** pins the Python library for the phone line.
- **`LICENSE`** is the Apache-2.0 licence the competition requires. **`AGENTS.md`** is the full rulebook.

## Folders

- **`artifacts/`** holds the saved results of the template's run on the 29 dev tasks: the files it produced, a step-by-step record (`trajectory.json`) for each, and `manifest.json` with scores. The grader checks this folder. You regenerate it with `eval/run.py` once you change the harness. Never edit it by hand. It is also your best study material.
- **`experiments/`** is your lab notebook. One row per run. These rows become the results table in the writeup.
- **`writeup/`** is the outline for the 2,000-word Kaggle writeup.
- **`docs/`** is this map, the reading pack of 5 tasks, and your daily journal.
- **`lab/`** has `local_smoke.py`. It runs the real harness end to end on your laptop with a fake model. No key, no Docker. Use it after every edit to catch breakage.
- **`legacy/t1_scratch/`** is the earlier AI-written starter (`t1`). Its loop is not used by the competition, so it is kept for reference only. Its useful ideas (calc tool, file index, verify step) will be rebuilt inside `harness.py`.

## How the pieces connect

```
Grader  --WebSocket-->  serve.py  --calls-->  harness.solve()  (harness.py)
                                                  |
                                       starts Pi (the agent) with task-tools.ts
                                                  |
        Pi <--> AI model (via the competition's model proxy)
        Pi's tools --> taskbridge Relay --> back to the grader --> the task computer
                                                  |
                          files Pi writes in the task computer get scored
```

Dev-run results are saved into `artifacts/`, and `experiments/log.md` records what you changed and what happened.

## What `t1` was and why it does not plug in directly

`t1` assumed the task files sit on your own disk and it called the model itself. In the real competition, the task files live on another computer and you only reach them through the phone line. So `t1`'s loop cannot run in the competition. We keep its ideas, not its code.
