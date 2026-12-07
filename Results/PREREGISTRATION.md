# Preregistration

Written 2026-12-07 by `Code/evaluation/preregister.py`, before any model was run.

## Frozen test split

- SHA-256 of the test rows of `Data/processed/suff_v1.jsonl`: `5c44d5b87188c3ab0830d1c43189eaa786e18eb5b47986b279a25ca1286f35c1`
- 866 items, 181 base questions, 9 databases; ANSWERABLE 488, AMBIGUOUS 144, UNDERSPECIFIED 73, NOT_PRESENT 161
- The solver check read 327 negative items of the test and validation splits and removed 9 of them; each removed item took its paired control with it.
- The fixed 150-item subset for the large-model reference: `Data/processed/subset150.json` (SHA-256 `53fa4d062e416882...`).
- Real-database set: 90 items, SHA-256 `50eeecfb5fccb7596f8c36ad5750944a40972666276c6b02ec0c4121ef136a7f`. Questions written by the team are added later; each new version is logged.
- After this commit a test label changes only by a human decision written in the build log; the large-model score is then reported on the labels before and after the change.

## Success criteria

- **H1.** On the test split, macro-F1 over the 3 outcomes of T1 is at least 10 points above that of the reference baseline.
- **H2.** On the test split, at the operating point that refuses 10% of answerable items, the false-sufficient rate of T1 is at most half that of the reference baseline. The 5% point is reported too.
- **H3.** On the test split, the over-refusal rate of T1 is at most 5 points above that of the reference baseline.
- **H4.** On the test split, the pair accuracy of T1 is at least 10 points above that of the reference baseline.
- **H5.** On the real-database set, macro-F1 over the 3 outcomes of T1 is not below that of the reference baseline. The drop from synthetic to real is reported whatever it is.
- **H6.** On the test split, T1 has a higher macro-F1 over the 3 outcomes than the panel of three, under the better of its two voting rules.
- **H7.** Exploratory: under empty insistence the untrained model (zero-shot) drops more than 30% of the 'no' verdicts (AMBIGUOUS or NOT_ANSWERABLE) it first had right.

## How they are judged

- T1 is Qwen2.5-1.5B-Instruct with LoRA, seed 1, the adapter after the last epoch; seeds 2 and 3 are reported beside it, never instead of it.
- The reference baseline is whichever of b2-zero-qwen15, b2t-qwen15, b3-fewshot-qwen15 has the highest test macro-F1 (3 outcomes): the hardest one to beat. The same baseline is used for H1 to H5.
- Local models are scored by the log-likelihood of the four fixed label continuations; Claude by its generated answer. An unreadable reply counts as wrong in every metric.
- Intervals are 95% bootstrap intervals over base questions. A criterion is judged on the point estimate, and the interval of the difference is printed beside it.
- Prompts are revised at most three times, on validation only, and are frozen before the test split is read.
- Every criterion is reported, passed or failed.
