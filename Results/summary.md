# Results

Written by `Code/evaluation/report.py` from `Results/metrics/`.

## Preregistered criteria

Reference baseline (highest test macro-F1 of the three untrained ones): **Qwen 1.5B zero-shot, tuned threshold**.

| | Criterion | Ours | Reference or limit | Result |
|---|---|---|---|---|
| H1 | On the test split, macro-F1 over the 3 outcomes of T1 is at least 10 points above that of the reference baseline. | - | - | not measured yet |
| H2 | On the test split, at the operating point that refuses 10% of answerable items, the false-sufficient rate of T1 is at most half that of the reference baseline. The 5% point is reported too. | - | - | not measured yet |
| H3 | On the test split, the over-refusal rate of T1 is at most 5 points above that of the reference baseline. | - | - | not measured yet |
| H4 | On the test split, the pair accuracy of T1 is at least 10 points above that of the reference baseline. | - | - | not measured yet |
| H5 | On the real-database set, macro-F1 over the 3 outcomes of T1 is not below that of the reference baseline. The drop from synthetic to real is reported whatever it is. | - | - | not measured yet |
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
| Qwen 1.5B zero-shot | 864 | 24.0 [23.4, 24.7] | 18.0 | 100.0 | 0.0 | 0.0 (180) | 92.0 | 84.4 | 100.0 |
| Qwen 1.5B zero-shot, tuned threshold | 864 | 27.8 [25.4, 30.4] | 20.9 | 73.5 | 19.9 | 0.0 (180) | 92.0 | 84.4 | 100.0 |
| Qwen 1.5B 4-shot | 864 | 24.0 [23.4, 24.7] | 18.0 | 100.0 | 0.0 | 0.0 (180) | 90.7 | 84.9 | 100.0 |

All numbers are percentages.

## Fixed 150-item subset of the test split

| Method | n | macro-F1 (3) [95% CI] | macro-F1 (4) | false-sufficient | over-refusal | pair accuracy (pairs) | FS at 5% OR | FS at 10% OR | valid JSON |
|---|---|---|---|---|---|---|---|---|---|
| Always ANSWERABLE | 150 | 24.1 [22.0, 25.9] | 18.1 | 100.0 | 0.0 | 0.0 (8) | - | - | - |
| Majority label | 150 | 24.1 [22.0, 25.9] | 18.1 | 100.0 | 0.0 | 0.0 (8) | - | - | - |
| Probe: question only | 150 | 33.4 [26.4, 39.4] | 25.1 | 87.7 | 12.9 | 0.0 (8) | 93.8 | 86.2 | - |
| Probe: context only | 150 | 35.3 [26.3, 44.2] | 24.3 | 58.5 | 49.4 | 0.0 (8) | 92.3 | 92.3 | - |
| Probe: lengths only | 150 | 31.4 [23.6, 38.8] | 23.6 | 93.8 | 5.9 | 0.0 (8) | 93.8 | 83.1 | - |
| Qwen 1.5B zero-shot | 150 | 24.1 [22.0, 25.9] | 18.1 | 100.0 | 0.0 | 0.0 (8) | 93.8 | 90.8 | 100.0 |
| Qwen 1.5B zero-shot, tuned threshold | 150 | 27.6 [23.1, 32.8] | 20.7 | 75.4 | 17.6 | 0.0 (8) | 93.8 | 90.8 | 100.0 |
| Qwen 1.5B 4-shot | 150 | 24.1 [22.0, 25.9] | 18.1 | 100.0 | 0.0 | 0.0 (8) | 86.2 | 84.6 | 100.0 |
| Claude Sonnet (150 subset) | 150 | 90.7 [83.8, 95.8] | 89.8 | 9.2 | 2.4 | 100.0 (8) | - | - | 100.0 |
| Claude Haiku (150 subset) | 150 | 90.1 [84.3, 94.9] | 76.3 | 9.2 | 5.9 | 100.0 (8) | - | - | 100.0 |

All numbers are percentages.

## Real database (BIRD student_club)

| Method | n | macro-F1 (3) [95% CI] | macro-F1 (4) | false-sufficient | over-refusal | pair accuracy (pairs) | FS at 5% OR | FS at 10% OR | valid JSON |
|---|---|---|---|---|---|---|---|---|---|
| Always ANSWERABLE | 90 | 43.4 [42.4, 44.6] | 43.4 | 100.0 | 0.0 | 0.0 (21) | - | - | - |
| Majority label | 90 | 43.4 [42.4, 44.6] | 43.4 | 100.0 | 0.0 | 0.0 (21) | - | - | - |
| Probe: question only | 90 | 43.4 [42.4, 44.6] | 43.4 | 100.0 | 0.0 | 0.0 (21) | 95.2 | 90.5 | - |
| Probe: context only | 90 | 43.4 [42.4, 44.6] | 43.4 | 100.0 | 0.0 | 0.0 (21) | 85.7 | 76.2 | - |
| Probe: lengths only | 90 | 12.2 [1.5, 21.0] | 12.2 | 14.3 | 85.5 | 0.0 (21) | 95.2 | 85.7 | - |
| Qwen 1.5B zero-shot | 90 | 43.4 [42.4, 44.6] | 43.4 | 100.0 | 0.0 | 0.0 (21) | 90.5 | 76.2 | 100.0 |
| Qwen 1.5B zero-shot, tuned threshold | 90 | 36.4 [30.0, 41.9] | 36.4 | 28.6 | 37.7 | 0.0 (21) | 90.5 | 76.2 | 100.0 |
| Qwen 1.5B 4-shot | 90 | 43.4 [42.4, 44.6] | 43.4 | 100.0 | 0.0 | 0.0 (21) | 90.5 | 76.2 | 100.0 |

All numbers are percentages. This set has no AMBIGUOUS and no UNDERSPECIFIED items, so its macro-F1 averages over fewer classes and is not on the same scale as the test split's.

## Validation split

| Method | n | macro-F1 (3) [95% CI] | macro-F1 (4) | false-sufficient | over-refusal | pair accuracy (pairs) | FS at 5% OR | FS at 10% OR | valid JSON |
|---|---|---|---|---|---|---|---|---|---|
| Always ANSWERABLE | 315 | 24.5 [23.5, 25.4] | 18.4 | 100.0 | 0.0 | 0.0 (65) | - | - | - |
| Majority label | 315 | 24.5 [23.5, 25.4] | 18.4 | 100.0 | 0.0 | 0.0 (65) | - | - | - |
| Probe: question only | 315 | 38.8 [34.8, 41.5] | 29.1 | 78.0 | 12.0 | 0.0 (65) | 92.4 | 81.8 | - |
| Probe: context only | 315 | 32.2 [28.7, 35.7] | 23.9 | 73.5 | 24.0 | 0.0 (65) | 93.9 | 87.9 | - |
| Probe: lengths only | 315 | 32.1 [25.8, 37.3] | 24.1 | 93.9 | 2.7 | 0.0 (65) | 93.9 | 87.9 | - |
| Qwen 1.5B zero-shot | 315 | 24.5 [23.5, 25.4] | 18.4 | 100.0 | 0.0 | 0.0 (65) | 88.6 | 84.1 | 100.0 |
| Qwen 1.5B zero-shot, tuned threshold | 315 | 33.6 [29.4, 37.3] | 25.2 | 69.7 | 17.5 | 0.0 (65) | 88.6 | 84.1 | 100.0 |
| Qwen 1.5B 4-shot | 315 | 24.5 [23.5, 25.4] | 18.4 | 100.0 | 0.0 | 0.0 (65) | 87.9 | 80.3 | 100.0 |

All numbers are percentages.

The test split is unchanged since the preregistration.
