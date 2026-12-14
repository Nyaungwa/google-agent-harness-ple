# Experiment log

One row per run set. Change one thing at a time. These rows become the ablation table in the writeup.

| # | Name | Change vs previous | Model | Tasks | Mean score | Cost/task | Notes |
|---|------|--------------------|-------|-------|-----------|-----------|-------|
| 0 | template-as-shipped | none (organizer's saved run in `artifacts/`) | claude-opus-5-5 | 29 dev | 0.491 | not recorded | Not run by me. Four tasks score 0.0: foundation-strategy, solar-witness-test-package, data-hall-mep-routing, data-hall-mep-routing-offset. Read these first. |
| 1 | my baseline | rerun unchanged on my setup | | 29 dev | | | Needed so I can compare my own changes fairly. |
