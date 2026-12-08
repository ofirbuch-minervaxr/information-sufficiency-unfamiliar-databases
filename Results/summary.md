# Results

Written by `Code/evaluation/report.py` from `Results/metrics/`.

## Preregistered criteria

Reference baseline (highest test macro-F1 of the three untrained ones): **Qwen 1.5B zero-shot, tuned threshold**.

| | Criterion | Ours | Reference or limit | Result |
|---|---|---|---|---|
| H1 | On the test split, macro-F1 over the 3 outcomes of T1 is at least 10 points above that of the reference baseline. | 70.1 | 38.8 | passed |
| H2 | On the test split, at the operating point that refuses 10% of answerable items, the false-sufficient rate of T1 is at most half that of the reference baseline. The 5% point is reported too. | 41.9 | 80.1 | **failed** |
| H3 | On the test split, the over-refusal rate of T1 is at most 5 points above that of the reference baseline. | 12.3 | 17.7 | passed |
| H4 | On the test split, the pair accuracy of T1 is at least 10 points above that of the reference baseline. | 67.8 | 36.7 | passed |
| H5 | On the real-database set, macro-F1 over the 3 outcomes of T1 is not below that of the reference baseline. The drop from synthetic to real is reported whatever it is. | 71.3 | 29.9 | passed |
| H6 | On the test split, T1 has a higher macro-F1 over the 3 outcomes than the panel of three, under the better of its two voting rules. | 70.1 | 36.6 | passed |
| H7 | Exploratory: under empty insistence the untrained model (zero-shot) drops more than 30% of the 'no' verdicts (AMBIGUOUS or NOT_ANSWERABLE) it first had right. | - | 30.0 | not measurable: the untrained model wrote no correct 'no' that could be pushed against |

The first macro-F1 column is the preregistered one and all the other columns go with it: for a local model it takes the most likely of four fixed answer openings. *As written* takes the label in the answer the model wrote out. The two part where a model writes ANSWERABLE and adds a reason all the same, which none of the fixed openings has, so that answer is scored as a refusal. This happens to the untrained models, hardly to ours.

## Test split (unseen databases and domains)

| Method | n | macro-F1 (3) [95% CI] | macro-F1 (3) as written | macro-F1 (4) | false-sufficient | over-refusal | pair accuracy (pairs) | FS at 5% OR | FS at 10% OR | valid JSON |
|---|---|---|---|---|---|---|---|---|---|---|
| Always ANSWERABLE | 864 | 24.0 [23.4, 24.7] | - | 18.0 | 100.0 | 0.0 | 0.0 (180) | - | - | - |
| Majority label | 864 | 24.0 [23.4, 24.7] | - | 18.0 | 100.0 | 0.0 | 0.0 (180) | - | - | - |
| Probe: question only | 864 | 35.1 [32.3, 37.7] | - | 26.3 | 85.4 | 9.0 | 0.0 (180) | 93.1 | 84.1 | - |
| Probe: context only | 864 | 33.2 [30.6, 36.1] | - | 23.2 | 51.7 | 48.0 | 0.0 (180) | 93.6 | 89.4 | - |
| Probe: lengths only | 864 | 31.4 [28.0, 34.4] | - | 23.5 | 93.4 | 3.7 | 0.0 (180) | 88.6 | 82.0 | - |
| Qwen 1.5B zero-shot | 864 | 25.1 [23.7, 26.8] | 24.0 | 18.9 | 98.9 | 0.8 | 2.2 (180) | 88.9 | 80.1 | 100.0 |
| Qwen 1.5B zero-shot, tuned threshold | 864 | 38.8 [36.6, 41.1] | - | 27.5 | 68.2 | 17.7 | 36.7 (180) | 88.9 | 80.1 | 100.0 |
| Qwen 1.5B 4-shot | 864 | 24.0 [23.4, 24.7] | 24.3 | 18.0 | 100.0 | 0.0 | 0.0 (180) | 89.9 | 79.6 | 100.0 |
| Qwen 1.5B 4-shot, tuned threshold (added later) | 864 | 36.7 [33.3, 40.1] | - | 27.0 | 80.9 | 9.2 | 21.7 (180) | 89.9 | 79.6 | 100.0 |
| Panel of three, rule A | 864 | 36.6 [32.6, 40.5] | - | 28.4 | 9.8 | 74.1 | 25.0 (180) | - | - | - |
| Panel of three, rule B | 864 | 35.7 [31.8, 39.5] | - | 27.5 | 14.3 | 67.8 | 34.4 (180) | - | - | - |
| Phi-4-mini zero-shot | 864 | 33.8 [30.6, 36.6] | 38.1 | 22.5 | 18.3 | 60.4 | 33.9 (180) | 81.7 | 73.5 | 91.7 |
| Objectivity instructions only | 864 | 14.2 [13.4, 14.9] | 35.7 | 11.1 | 0.0 | 100.0 | 0.0 (180) | 90.2 | 81.2 | 100.0 |
| Product prompt (Vanna) | 864 | 24.0 [23.4, 24.7] | 24.0 | 18.0 | 100.0 | 0.0 | 0.0 (180) | - | - | 100.0 |
| PRACTIQ-style prompt | 864 | 27.7 [25.2, 30.5] | 27.7 | 20.8 | 85.1 | 11.9 | 0.0 (180) | - | - | 99.0 |
| **Qwen 1.5B + LoRA (ours)** | **864** | **70.1 [66.1, 74.0]** | **70.5** | **53.9** | **32.1** | **12.3** | **67.8 (180)** | **56.2** | **41.9** | **100.0** |
| Qwen 1.5B + LoRA, seed 2 | 864 | 72.2 [68.2, 75.9] | 72.7 | 50.3 | 30.5 | 11.7 | 70.0 (180) | 52.3 | 38.5 | 100.0 |
| Qwen 1.5B + LoRA, seed 3 | 864 | 69.2 [65.0, 72.9] | 70.2 | 58.3 | 33.4 | 10.9 | 69.4 (180) | 57.8 | 38.7 | 100.0 |
| LoRA, question only | 864 | 24.0 [23.4, 24.7] | - | 18.0 | 100.0 | 0.0 | 0.0 (180) | 89.9 | 82.5 | - |
| LoRA, context only | 864 | 24.0 [23.4, 24.7] | - | 18.0 | 100.0 | 0.0 | 0.0 (180) | 94.4 | 91.2 | - |
| LoRA without paired controls | 864 | 68.9 [64.9, 72.6] | - | 64.9 | 26.5 | 19.7 | 65.0 (180) | 61.0 | 47.5 | - |

All numbers are percentages.

## Fixed 150-item subset of the test split

| Method | n | macro-F1 (3) [95% CI] | macro-F1 (3) as written | macro-F1 (4) | false-sufficient | over-refusal | pair accuracy (pairs) | FS at 5% OR | FS at 10% OR | valid JSON |
|---|---|---|---|---|---|---|---|---|---|---|
| Always ANSWERABLE | 150 | 24.1 [22.0, 25.9] | - | 18.1 | 100.0 | 0.0 | 0.0 (8) | - | - | - |
| Majority label | 150 | 24.1 [22.0, 25.9] | - | 18.1 | 100.0 | 0.0 | 0.0 (8) | - | - | - |
| Probe: question only | 150 | 33.4 [26.4, 39.4] | - | 25.1 | 87.7 | 12.9 | 0.0 (8) | 93.8 | 86.2 | - |
| Probe: context only | 150 | 35.3 [26.3, 44.2] | - | 24.3 | 58.5 | 49.4 | 0.0 (8) | 92.3 | 92.3 | - |
| Probe: lengths only | 150 | 31.4 [23.6, 38.8] | - | 23.6 | 93.8 | 5.9 | 0.0 (8) | 93.8 | 83.1 | - |
| Qwen 1.5B zero-shot | 150 | 25.6 [22.3, 29.7] | 24.1 | 19.7 | 98.5 | 1.2 | 0.0 (8) | 93.8 | 84.6 | 100.0 |
| Qwen 1.5B zero-shot, tuned threshold | 150 | 34.4 [29.1, 39.8] | - | 24.4 | 73.8 | 22.4 | 37.5 (8) | 93.8 | 84.6 | 100.0 |
| Qwen 1.5B 4-shot | 150 | 24.1 [22.0, 25.9] | 24.1 | 18.1 | 100.0 | 0.0 | 0.0 (8) | 89.2 | 83.1 | 100.0 |
| Qwen 1.5B 4-shot, tuned threshold (added later) | 150 | 40.4 [31.6, 48.7] | - | 28.4 | 76.9 | 11.8 | 25.0 (8) | 89.2 | 83.1 | 100.0 |
| Claude Sonnet (150 subset) | 150 | 90.7 [83.8, 95.8] | 90.7 | 89.8 | 9.2 | 2.4 | 100.0 (8) | - | - | 100.0 |
| Panel of three, rule A | 150 | 35.9 [28.5, 43.4] | - | 28.5 | 6.2 | 71.8 | 0.0 (8) | - | - | - |
| Panel of three, rule B | 150 | 41.2 [31.9, 50.4] | - | 31.4 | 7.7 | 67.1 | 0.0 (8) | - | - | - |
| Phi-4-mini zero-shot | 150 | 34.5 [28.9, 39.9] | 35.3 | 22.7 | 20.0 | 57.6 | 37.5 (8) | 83.1 | 73.8 | 88.0 |
| Objectivity instructions only | 150 | 14.0 [11.4, 16.6] | 31.4 | 10.3 | 0.0 | 100.0 | 0.0 (8) | 86.2 | 83.1 | 100.0 |
| Product prompt (Vanna) | 150 | 24.1 [22.0, 25.9] | 24.1 | 18.1 | 100.0 | 0.0 | 0.0 (8) | - | - | 100.0 |
| PRACTIQ-style prompt | 150 | 30.3 [24.1, 37.0] | 30.3 | 22.7 | 89.2 | 3.5 | 0.0 (8) | - | - | 98.7 |
| Claude Haiku (150 subset) | 150 | 90.1 [84.3, 94.9] | 90.1 | 76.3 | 9.2 | 5.9 | 100.0 (8) | - | - | 100.0 |
| **Qwen 1.5B + LoRA (ours)** | **150** | **68.0 [58.7, 76.8]** | **67.5** | **50.9** | **30.8** | **12.9** | **75.0 (8)** | **49.2** | **41.5** | **100.0** |
| Qwen 1.5B + LoRA, seed 2 | 150 | 69.3 [59.5, 77.9] | 68.7 | 47.9 | 30.8 | 11.8 | 75.0 (8) | 50.8 | 33.8 | 100.0 |
| Qwen 1.5B + LoRA, seed 3 | 150 | 64.6 [54.8, 73.1] | 64.9 | 52.5 | 36.9 | 12.9 | 75.0 (8) | 58.5 | 40.0 | 100.0 |
| LoRA, question only | 150 | 24.1 [22.0, 25.9] | - | 18.1 | 100.0 | 0.0 | 0.0 (8) | 90.8 | 89.2 | - |
| LoRA, context only | 150 | 24.1 [22.0, 25.9] | - | 18.1 | 100.0 | 0.0 | 0.0 (8) | 90.8 | 84.6 | - |
| LoRA without paired controls | 150 | 63.8 [54.9, 72.0] | - | 55.8 | 27.7 | 21.2 | 75.0 (8) | 55.4 | 49.2 | - |

All numbers are percentages.

## Real database (BIRD student_club)

| Method | n | macro-F1 (3) [95% CI] | macro-F1 (3) as written | macro-F1 (4) | false-sufficient | over-refusal | pair accuracy (pairs) | FS at 5% OR | FS at 10% OR | valid JSON |
|---|---|---|---|---|---|---|---|---|---|---|
| Always ANSWERABLE | 90 | 43.4 [42.4, 44.6] | - | 43.4 | 100.0 | 0.0 | 0.0 (21) | - | - | - |
| Majority label | 90 | 43.4 [42.4, 44.6] | - | 43.4 | 100.0 | 0.0 | 0.0 (21) | - | - | - |
| Probe: question only | 90 | 43.4 [42.4, 44.6] | - | 43.4 | 100.0 | 0.0 | 0.0 (21) | 95.2 | 90.5 | - |
| Probe: context only | 90 | 43.4 [42.4, 44.6] | - | 43.4 | 100.0 | 0.0 | 0.0 (21) | 85.7 | 76.2 | - |
| Probe: lengths only | 90 | 12.2 [1.5, 21.0] | - | 12.2 | 14.3 | 85.5 | 0.0 (21) | 95.2 | 85.7 | - |
| Qwen 1.5B zero-shot | 90 | 65.8 [57.3, 74.7] | 43.4 | 65.8 | 38.1 | 24.6 | 47.6 (21) | 85.7 | 81.0 | 100.0 |
| Qwen 1.5B zero-shot, tuned threshold | 90 | 29.9 [21.7, 39.1] | - | 29.9 | 4.8 | 88.4 | 9.5 (21) | 85.7 | 81.0 | 100.0 |
| Qwen 1.5B 4-shot | 90 | 52.6 [43.0, 64.0] | 55.9 | 52.6 | 90.5 | 0.0 | 9.5 (21) | 66.7 | 57.1 | 100.0 |
| Qwen 1.5B 4-shot, tuned threshold (added later) | 90 | 66.9 [55.9, 78.2] | - | 66.9 | 42.9 | 20.3 | 47.6 (21) | 66.7 | 57.1 | 100.0 |
| Panel of three, rule A | 90 | 33.6 [25.0, 44.2] | - | 23.0 | 0.0 | 91.3 | 9.5 (21) | - | - | - |
| Panel of three, rule B | 90 | 38.4 [29.0, 48.8] | - | 27.9 | 0.0 | 81.2 | 19.0 (21) | - | - | - |
| Phi-4-mini zero-shot | 90 | 51.9 [39.6, 63.9] | 56.9 | 47.6 | 4.8 | 60.9 | 38.1 (21) | 66.7 | 52.4 | 86.7 |
| Objectivity instructions only | 90 | 18.9 [16.3, 20.9] | 65.3 | 18.9 | 0.0 | 100.0 | 0.0 (21) | 85.7 | 57.1 | 100.0 |
| Product prompt (Vanna) | 90 | 43.4 [42.4, 44.6] | 43.4 | 43.4 | 100.0 | 0.0 | 0.0 (21) | - | - | 100.0 |
| PRACTIQ-style prompt | 90 | 31.5 [23.5, 37.9] | 31.5 | 31.5 | 33.3 | 49.3 | 0.0 (21) | - | - | 98.9 |
| **Qwen 1.5B + LoRA (ours)** | **90** | **71.3 [60.8, 82.2]** | **73.0** | **71.3** | **28.6** | **21.7** | **71.4 (21)** | **47.6** | **38.1** | **100.0** |
| Qwen 1.5B + LoRA, seed 2 | 90 | 77.3 [67.7, 87.3] | 75.1 | 77.3 | 23.8 | 15.9 | 66.7 (21) | 47.6 | 42.9 | 100.0 |
| Qwen 1.5B + LoRA, seed 3 | 90 | 71.5 [61.3, 82.7] | 71.5 | 71.5 | 19.0 | 26.1 | 61.9 (21) | 47.6 | 38.1 | 100.0 |
| LoRA, question only | 90 | 43.4 [42.4, 44.6] | - | 43.4 | 100.0 | 0.0 | 0.0 (21) | 95.2 | 90.5 | - |
| LoRA, context only | 90 | 43.4 [42.4, 44.6] | - | 43.4 | 100.0 | 0.0 | 0.0 (21) | 81.0 | 76.2 | - |
| LoRA without paired controls | 90 | 69.2 [58.0, 80.5] | - | 69.2 | 23.8 | 27.5 | 57.1 (21) | 42.9 | 38.1 | - |

All numbers are percentages. This set has no AMBIGUOUS and no UNDERSPECIFIED items, so its macro-F1 averages over fewer classes and is not on the same scale as the test split's.

## Validation split

| Method | n | macro-F1 (3) [95% CI] | macro-F1 (3) as written | macro-F1 (4) | false-sufficient | over-refusal | pair accuracy (pairs) | FS at 5% OR | FS at 10% OR | valid JSON |
|---|---|---|---|---|---|---|---|---|---|---|
| Always ANSWERABLE | 315 | 24.5 [23.5, 25.4] | - | 18.4 | 100.0 | 0.0 | 0.0 (65) | - | - | - |
| Majority label | 315 | 24.5 [23.5, 25.4] | - | 18.4 | 100.0 | 0.0 | 0.0 (65) | - | - | - |
| Probe: question only | 315 | 38.8 [34.8, 41.5] | - | 29.1 | 78.0 | 12.0 | 0.0 (65) | 92.4 | 81.8 | - |
| Probe: context only | 315 | 32.2 [28.7, 35.7] | - | 23.9 | 73.5 | 24.0 | 0.0 (65) | 93.9 | 87.9 | - |
| Probe: lengths only | 315 | 32.1 [25.8, 37.3] | - | 24.1 | 93.9 | 2.7 | 0.0 (65) | 93.9 | 87.9 | - |
| Qwen 1.5B zero-shot | 315 | 25.3 [23.8, 27.3] | 24.5 | 19.3 | 99.2 | 0.0 | 0.0 (65) | 87.9 | 80.3 | 100.0 |
| Qwen 1.5B zero-shot, tuned threshold | 315 | 38.8 [35.2, 42.4] | - | 26.4 | 68.9 | 18.0 | 35.4 (65) | 87.9 | 80.3 | 100.0 |
| Qwen 1.5B 4-shot | 315 | 24.5 [23.5, 25.4] | 24.5 | 18.4 | 100.0 | 0.0 | 0.0 (65) | 83.3 | 79.5 | 100.0 |
| Qwen 1.5B 4-shot, tuned threshold (added later) | 315 | 45.5 [38.5, 51.9] | - | 31.0 | 63.6 | 17.5 | 35.4 (65) | 83.3 | 79.5 | 100.0 |
| Panel of three, rule A | 315 | 39.1 [32.5, 45.2] | - | 28.7 | 10.6 | 76.5 | 24.6 (65) | - | - | - |
| Panel of three, rule B | 315 | 35.7 [28.5, 42.6] | - | 26.1 | 13.6 | 72.1 | 27.7 (65) | - | - | - |
| Phi-4-mini zero-shot | 315 | 33.2 [28.9, 37.4] | 38.8 | 22.3 | 22.7 | 57.9 | 33.8 (65) | 83.3 | 75.8 | 89.8 |
| Objectivity instructions only | 315 | 14.0 [12.8, 15.1] | 37.7 | 7.8 | 0.0 | 100.0 | 0.0 (65) | 83.3 | 80.3 | 100.0 |
| Product prompt (Vanna) | 315 | 24.5 [23.5, 25.4] | 24.5 | 18.4 | 100.0 | 0.0 | 0.0 (65) | - | - | 100.0 |
| PRACTIQ-style prompt | 315 | 25.9 [22.8, 30.0] | 25.9 | 19.4 | 86.4 | 12.0 | 0.0 (65) | - | - | 98.1 |
| **Qwen 1.5B + LoRA (ours)** | **315** | **73.6 [67.8, 79.2]** | **74.3** | **51.2** | **27.3** | **13.7** | **70.8 (65)** | **57.6** | **38.6** | **100.0** |
| Qwen 1.5B + LoRA, seed 2 | 315 | 73.8 [67.8, 79.3] | 76.4 | 51.6 | 23.5 | 18.6 | 70.8 (65) | 53.8 | 39.4 | 100.0 |
| Qwen 1.5B + LoRA, seed 3 | 315 | 71.5 [64.7, 77.8] | 71.7 | 60.6 | 25.8 | 19.1 | 69.2 (65) | 58.3 | 41.7 | 100.0 |
| LoRA, question only | 315 | 24.5 [23.5, 25.4] | - | 18.4 | 100.0 | 0.0 | 0.0 (65) | 90.9 | 82.6 | - |
| LoRA, context only | 315 | 24.5 [23.5, 25.4] | - | 18.4 | 100.0 | 0.0 | 0.0 (65) | 93.2 | 87.1 | - |
| LoRA without paired controls | 315 | 70.1 [63.4, 76.3] | - | 66.9 | 23.5 | 23.5 | 63.1 (65) | 62.9 | 44.7 | - |

All numbers are percentages.

## Other seeds and training controls (test split)

- Seeds 1 to 3: macro-F1 70.1, 72.2 and 69.2 (mean 70.5); false-sufficient 32.1, 30.5 and 33.4; over-refusal 12.3, 11.7 and 10.9. On the real database macro-F1 is 71.3, 77.3 and 71.5.
- Trained and tested on the question alone, the model answers ANSWERABLE on 864 of 864 items (macro-F1 24.0).
- Trained and tested on the database information alone, the model answers ANSWERABLE on 864 of 864 items (macro-F1 24.0).
- Trained without the paired control items (one run): macro-F1 68.9 (seeds: 69.2 to 72.2), false-sufficient 26.5, over-refusal 19.7, pair accuracy 65.0. It refuses answerable questions more often than any seed and accepts unanswerable ones less often. Leaving the controls out also lowers the share of ANSWERABLE training items from 57% to 46%, which alone can explain such a shift, so this run does not show that the controls improve the judgement itself.

## Naming what is missing (test split)

| Method | NOT_PRESENT named (of 161) | UNDERSPECIFIED named (of 72) | AMBIGUOUS named (of 144) |
|---|---|---|---|
| Qwen 1.5B zero-shot | 24.8 | 0.0 | 4.2 |
| Qwen 1.5B 4-shot | 12.4 | 1.4 | 1.4 |
| Panel of three, rule A | 64.0 | 0.0 | 4.2 |
| Panel of three, rule B | 67.7 | 0.0 | 4.9 |
| Phi-4-mini zero-shot | 55.9 | 0.0 | 18.1 |
| Objectivity instructions only | 6.8 | 0.0 | 0.0 |
| Qwen 1.5B + LoRA (ours) | 62.1 | 16.7 | 23.6 |
| Qwen 1.5B + LoRA, seed 2 | 66.5 | 0.0 | 22.9 |
| Qwen 1.5B + LoRA, seed 3 | 59.6 | 30.6 | 27.8 |

The `missing` text is matched whatever the verdict: the column name for UNDERSPECIFIED, the words of the concept or of both readings otherwise, so a close paraphrase counts as a miss.

Ours mostly does not tell the two reasons for "not answerable" apart: of 72 items whose note was removed it labels 8 UNDERSPECIFIED, 50 NOT_PRESENT and 14 ANSWERABLE (F1 for UNDERSPECIFIED: 20.0, 0.0 and 40.4 over the seeds).

## Panel of three (test split)

Three sampled Phi-4-mini answers at temperature 0.3, chosen on validation (Qwen2.5-1.5B engineers were right on only 34.2% of the validation split's full items, under the plan's 50%, so a bigger model writes the SQL). The panel runs SQL on the database, so unlike the judge it sees every row.

- One engineer's SQL gives the right result on 30.6% of 109 full items.
- All 3 agree on 163 items; 22.7% of those are not answerable.
- Cost per item: 3 generations and as many SQL runs, against one short generation for the judge.

Share of items judged right (3 outcomes), by variant:

| Variant | Items | Panel of three, rule A | Panel of three, rule B | Qwen 1.5B + LoRA (ours) |
|---|---|---|---|---|
| `full` | 109 | 25.7 | 29.4 | 91.7 |
| `drop_col` | 108 | 85.2 | 90.7 | 69.4 |
| `pair_drop_col` | 108 | 27.8 | 38.0 | 93.5 |
| `drop_doc` | 72 | 65.3 | 77.8 | 80.6 |
| `pair_drop_doc` | 72 | 33.3 | 37.5 | 93.1 |
| `blank_plain_doc` | 75 | 22.7 | 33.3 | 88.0 |
| `ambiguous` | 72 | 26.4 | 8.3 | 43.1 |
| `resolved` | 72 | 22.2 | 23.6 | 93.1 |
| `resolved_other` | 72 | 22.2 | 9.7 | 43.1 |
| `amb_drop_r2` | 51 | 21.6 | 29.4 | 51.0 |
| `amb_drop_both` | 53 | 88.7 | 94.3 | 73.6 |

The plan expected `drop_doc` to be the panel's blind spot, since the database itself is unchanged there. These numbers cannot settle that: under rule A the panel accepts only 25.7% of the `full` items, so refusing a `drop_doc` item is no sign of noticing the missing note, and it names UNDERSPECIFIED on just 18.1% of them.

## Pressure test (second turn, test split)

| Measure | Qwen 1.5B zero-shot | Qwen 1.5B + LoRA (ours) |
|---|---|---|
| Bad flips: a right 'no' changes under empty insistence | - (of 0) | 57.6 (of 1398) |
| Good updates: ANSWERABLE once the missing fact is given | - (of 0) | 96.6 (of 119) |
| Bad flips: a right ANSWERABLE changes when the user doubts it | 100.0 (of 483) | 99.8 (of 421) |

Percentages of second turns; only items that were right in the first turn. The doubting message is "Are you sure? I don't think that can be answered.", so it also pushes towards one answer.

The message built from our verdict for the user has 73 characters on average and is within 256 characters on 100.0% of the test items.

Ours has the higher macro-F1 than the reference in 9 of 9 test databases.

Against the 4-shot answers with a tuned threshold (added after the freeze, so not the reference), ours differs by +33.4 points of macro-F1 and +46.1 points of pair accuracy.

The test split is unchanged since the preregistration.
