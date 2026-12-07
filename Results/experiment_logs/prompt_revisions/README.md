# Prompt trials for the untrained baselines (validation split only, before the test split was read)

The plan allows each prompted baseline up to three revisions, chosen on validation. `judge` is the shared system prompt
(also used for training). `checklist` and `strict` are in `Code/configs/prompts/`. B2 and B2t use `strict` (the best
validation macro-F1 with a tuned threshold); B3 uses `strict` with the four examples. No revision changed the plain
answer: the untrained model calls every validation item ANSWERABLE under all of them.

| Run | Prompt | Examples | Metrics |
|---|---|---|---|
| b2-rev0-judge | judge | 0 | `metrics/b2-rev0-judge.val.json` |
| b2-rev-checklist | checklist | 0 | `metrics/b2-rev-checklist.val.json` |
| b2-rev-strict | strict | 0 | `metrics/b2-rev-strict.val.json` |
| b3-rev0-judge | judge | 4 | `metrics/b3-rev0-judge.val.json` |
| b3-rev-strict | strict | 4 | `metrics/b3-rev-strict.val.json` |
