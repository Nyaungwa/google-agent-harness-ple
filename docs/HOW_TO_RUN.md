# How to run

## Check it works (no key, no Docker)
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: use WSL2
pip install websockets==15.0.1
npm ci
python lab/local_smoke.py        # expect 4 PASS lines
```

## Official checks (needs Docker, uv, the competition repo)
```bash
git clone https://github.com/google-research/ple
cd ple
uv tool install harbor==0.20.0 --with websockets
uv run python -m kit check ../ple-entry
uv run python eval/run.py ../ple-entry --tasks lv-cable-sizing     # one task
```
Before `kit check`: run `git init` in this folder, set `name` in `submission.yaml` (a-z, 0-9, hyphen).
For a `google-cloud/` model locally, start `kit/model_proxy/start.sh` (see `AGENTS.md` section 8), or use your own API key with an `anthropic/`, `openai/` or `gemini/` model_api while experimenting.
Switch `model_api` back to your target `google-cloud/<id>` before the final commit.
