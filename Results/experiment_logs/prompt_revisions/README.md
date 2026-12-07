# Prompt trials for the untrained baselines (validation split only)

The plan allows each prompted baseline up to three revisions, chosen on validation. `judge` is the shared system
prompt (also used for training). `checklist` and `strict` are in `Code/configs/prompts/`. The rule: the prompt with
the best validation macro-F1 with a tuned threshold. B2 and B2t use `strict`; B3 uses `strict` with the four
examples, because its plain decision (the one B3 reports) is the same under both prompts.

The trials were first run on 7 Dec 2026 with a faulty label scorer (see the amendment in
`Results/PREREGISTRATION.md`) and run again the same day with the corrected one. The numbers below are the
corrected ones. The choice of prompt did not change.

| Run | Prompt | Examples | macro-F1 (3) | false-sufficient | over-refusal | macro-F1 with tuned threshold |
|---|---|---|---|---|---|---|
| b2-rev0-judge | judge | 0 | 30.5 | 93.9 | 0.5 | 38.0 |
| b2-rev-checklist | checklist | 0 | 29.6 | 23.5 | 64.5 | 36.8 |
| b2-rev-strict | strict | 0 | 25.3 | 99.2 | 0.0 | 38.8 |
| b3-rev0-judge | judge | 4 | 24.5 | 100.0 | 0.0 | 46.4 |
| b3-rev-strict | strict | 4 | 24.5 | 100.0 | 0.0 | 45.5 |

All numbers are percentages. Metric and prediction files: `metrics/` and `predictions/`.
