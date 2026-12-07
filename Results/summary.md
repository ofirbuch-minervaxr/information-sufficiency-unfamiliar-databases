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
| H6 | On the test split, T1 has a higher macro-F1 over the 3 outcomes than the panel of three, under the better of its two voting rules. | - | - | not measured yet |
| H7 | Exploratory: under empty insistence the untrained model (zero-shot) drops more than 30% of the 'no' verdicts (AMBIGUOUS or NOT_ANSWERABLE) it first had right. | - | - | not measured yet |

## Test split (unseen databases and domains)

| Method | n | macro-F1 (3) [95% CI] | macro-F1 (4) | false-sufficient | over-refusal | pair accuracy (pairs) | FS at 5% OR | FS at 10% OR | valid JSON |
|---|---|---|---|---|---|---|---|---|---|
| Always ANSWERABLE | 864 | 24.0 [23.4, 24.7] | 18.0 | 100.0 | 0.0 | 0.0 (180) | - | - | - |
| Majority label | 864 | 24.0 [23.4, 24.7] | 18.0 | 100.0 | 0.0 | 0.0 (180) | - | - | - |
| Probe: question only | 864 | 35.1 [32.3, 37.7] | 26.3 | 85.4 | 9.0 | 0.0 (180) | 93.1 | 84.1 | - |
| Probe: context only | 864 | 33.2 [30.6, 36.1] | 23.2 | 51.7 | 48.0 | 0.0 (180) | 93.6 | 89.4 | - |
| Probe: lengths only | 864 | 31.4 [28.0, 34.4] | 23.5 | 93.4 | 3.7 | 0.0 (180) | 88.6 | 82.0 | - |
| Qwen 1.5B zero-shot | 864 | 25.1 [23.7, 26.8] | 18.9 | 98.9 | 0.8 | 2.2 (180) | 88.9 | 80.1 | 100.0 |
| Qwen 1.5B zero-shot, tuned threshold | 864 | 38.8 [36.6, 41.1] | 27.5 | 68.2 | 17.7 | 36.7 (180) | 88.9 | 80.1 | 100.0 |
| Qwen 1.5B 4-shot | 864 | 24.0 [23.4, 24.7] | 18.0 | 100.0 | 0.0 | 0.0 (180) | 89.9 | 79.6 | 100.0 |
| Qwen 1.5B 4-shot, tuned threshold (added later) | 864 | 36.7 [33.3, 40.1] | 27.0 | 80.9 | 9.2 | 21.7 (180) | 89.9 | 79.6 | 100.0 |
| **Qwen 1.5B + LoRA (ours)** | **864** | **70.1 [66.1, 74.0]** | **53.9** | **32.1** | **12.3** | **67.8 (180)** | **56.2** | **41.9** | **100.0** |

All numbers are percentages.

## Fixed 150-item subset of the test split

| Method | n | macro-F1 (3) [95% CI] | macro-F1 (4) | false-sufficient | over-refusal | pair accuracy (pairs) | FS at 5% OR | FS at 10% OR | valid JSON |
|---|---|---|---|---|---|---|---|---|---|
| Always ANSWERABLE | 150 | 24.1 [22.0, 25.9] | 18.1 | 100.0 | 0.0 | 0.0 (8) | - | - | - |
| Majority label | 150 | 24.1 [22.0, 25.9] | 18.1 | 100.0 | 0.0 | 0.0 (8) | - | - | - |
| Probe: question only | 150 | 33.4 [26.4, 39.4] | 25.1 | 87.7 | 12.9 | 0.0 (8) | 93.8 | 86.2 | - |
| Probe: context only | 150 | 35.3 [26.3, 44.2] | 24.3 | 58.5 | 49.4 | 0.0 (8) | 92.3 | 92.3 | - |
| Probe: lengths only | 150 | 31.4 [23.6, 38.8] | 23.6 | 93.8 | 5.9 | 0.0 (8) | 93.8 | 83.1 | - |
| Qwen 1.5B zero-shot | 150 | 25.6 [22.3, 29.7] | 19.7 | 98.5 | 1.2 | 0.0 (8) | 93.8 | 84.6 | 100.0 |
| Qwen 1.5B zero-shot, tuned threshold | 150 | 34.4 [29.1, 39.8] | 24.4 | 73.8 | 22.4 | 37.5 (8) | 93.8 | 84.6 | 100.0 |
| Qwen 1.5B 4-shot | 150 | 24.1 [22.0, 25.9] | 18.1 | 100.0 | 0.0 | 0.0 (8) | 89.2 | 83.1 | 100.0 |
| Qwen 1.5B 4-shot, tuned threshold (added later) | 150 | 40.4 [31.6, 48.7] | 28.4 | 76.9 | 11.8 | 25.0 (8) | 89.2 | 83.1 | 100.0 |
| Claude Sonnet (150 subset) | 150 | 90.7 [83.8, 95.8] | 89.8 | 9.2 | 2.4 | 100.0 (8) | - | - | 100.0 |
| Claude Haiku (150 subset) | 150 | 90.1 [84.3, 94.9] | 76.3 | 9.2 | 5.9 | 100.0 (8) | - | - | 100.0 |
| **Qwen 1.5B + LoRA (ours)** | **150** | **68.0 [58.7, 76.8]** | **50.9** | **30.8** | **12.9** | **75.0 (8)** | **49.2** | **41.5** | **100.0** |

All numbers are percentages.

## Real database (BIRD student_club)

| Method | n | macro-F1 (3) [95% CI] | macro-F1 (4) | false-sufficient | over-refusal | pair accuracy (pairs) | FS at 5% OR | FS at 10% OR | valid JSON |
|---|---|---|---|---|---|---|---|---|---|
| Always ANSWERABLE | 90 | 43.4 [42.4, 44.6] | 43.4 | 100.0 | 0.0 | 0.0 (21) | - | - | - |
| Majority label | 90 | 43.4 [42.4, 44.6] | 43.4 | 100.0 | 0.0 | 0.0 (21) | - | - | - |
| Probe: question only | 90 | 43.4 [42.4, 44.6] | 43.4 | 100.0 | 0.0 | 0.0 (21) | 95.2 | 90.5 | - |
| Probe: context only | 90 | 43.4 [42.4, 44.6] | 43.4 | 100.0 | 0.0 | 0.0 (21) | 85.7 | 76.2 | - |
| Probe: lengths only | 90 | 12.2 [1.5, 21.0] | 12.2 | 14.3 | 85.5 | 0.0 (21) | 95.2 | 85.7 | - |
| Qwen 1.5B zero-shot | 90 | 65.8 [57.3, 74.7] | 65.8 | 38.1 | 24.6 | 47.6 (21) | 85.7 | 81.0 | 100.0 |
| Qwen 1.5B zero-shot, tuned threshold | 90 | 29.9 [21.7, 39.1] | 29.9 | 4.8 | 88.4 | 9.5 (21) | 85.7 | 81.0 | 100.0 |
| Qwen 1.5B 4-shot | 90 | 52.6 [43.0, 64.0] | 52.6 | 90.5 | 0.0 | 9.5 (21) | 66.7 | 57.1 | 100.0 |
| Qwen 1.5B 4-shot, tuned threshold (added later) | 90 | 66.9 [55.9, 78.2] | 66.9 | 42.9 | 20.3 | 47.6 (21) | 66.7 | 57.1 | 100.0 |
| **Qwen 1.5B + LoRA (ours)** | **90** | **71.3 [60.8, 82.2]** | **71.3** | **28.6** | **21.7** | **71.4 (21)** | **47.6** | **38.1** | **100.0** |

All numbers are percentages. This set has no AMBIGUOUS and no UNDERSPECIFIED items, so its macro-F1 averages over fewer classes and is not on the same scale as the test split's. On this set the zero-shot model writes ANSWERABLE on 90 of 90 items, and in 90 of them adds a reason all the same, which makes the clean ANSWERABLE answer less likely; label scoring therefore reads ANSWERABLE on only 60. Read from its written label it would score 43.4 macro-F1 instead of 65.8: the preregistered scoring favours this baseline here.

## Validation split

| Method | n | macro-F1 (3) [95% CI] | macro-F1 (4) | false-sufficient | over-refusal | pair accuracy (pairs) | FS at 5% OR | FS at 10% OR | valid JSON |
|---|---|---|---|---|---|---|---|---|---|
| Always ANSWERABLE | 315 | 24.5 [23.5, 25.4] | 18.4 | 100.0 | 0.0 | 0.0 (65) | - | - | - |
| Majority label | 315 | 24.5 [23.5, 25.4] | 18.4 | 100.0 | 0.0 | 0.0 (65) | - | - | - |
| Probe: question only | 315 | 38.8 [34.8, 41.5] | 29.1 | 78.0 | 12.0 | 0.0 (65) | 92.4 | 81.8 | - |
| Probe: context only | 315 | 32.2 [28.7, 35.7] | 23.9 | 73.5 | 24.0 | 0.0 (65) | 93.9 | 87.9 | - |
| Probe: lengths only | 315 | 32.1 [25.8, 37.3] | 24.1 | 93.9 | 2.7 | 0.0 (65) | 93.9 | 87.9 | - |
| Qwen 1.5B zero-shot | 315 | 25.3 [23.8, 27.3] | 19.3 | 99.2 | 0.0 | 0.0 (65) | 87.9 | 80.3 | 100.0 |
| Qwen 1.5B zero-shot, tuned threshold | 315 | 38.8 [35.2, 42.4] | 26.4 | 68.9 | 18.0 | 35.4 (65) | 87.9 | 80.3 | 100.0 |
| Qwen 1.5B 4-shot | 315 | 24.5 [23.5, 25.4] | 18.4 | 100.0 | 0.0 | 0.0 (65) | 83.3 | 79.5 | 100.0 |
| Qwen 1.5B 4-shot, tuned threshold (added later) | 315 | 45.5 [38.5, 51.9] | 31.0 | 63.6 | 17.5 | 35.4 (65) | 83.3 | 79.5 | 100.0 |
| **Qwen 1.5B + LoRA (ours)** | **315** | **73.6 [67.8, 79.2]** | **51.2** | **27.3** | **13.7** | **70.8 (65)** | **57.6** | **38.6** | **100.0** |

All numbers are percentages.

Ours has the higher macro-F1 than the reference in 9 of 9 test databases.

Against the 4-shot answers with a tuned threshold (added after the freeze, so not the reference), ours differs by +33.4 points of macro-F1 and +46.1 points of pair accuracy.

The test split is unchanged since the preregistration.
