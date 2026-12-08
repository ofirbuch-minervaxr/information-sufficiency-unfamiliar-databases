# Preregistration

Written 2026-12-07 by `Code/evaluation/preregister.py`, before any model was run.

## Frozen test split

- SHA-256 of the test rows of `Data/processed/suff_v1.jsonl`: `34057c9d86172e01b50ff46e3ec5524343d38e9a0f64a4cc90d31ad0b1c4a88b`
- 864 items, 181 base questions, 9 databases; ANSWERABLE 487, AMBIGUOUS 144, UNDERSPECIFIED 72, NOT_PRESENT 161
- The solver check read 327 negative items of the test and validation splits and removed 10 of them; each removed item took its paired control with it.
- The fixed 150-item subset for the large-model reference: `Data/processed/subset150.json` (SHA-256 `9f5e2ec81062c903...`).
- Real-database set: 90 items, SHA-256 `50eeecfb5fccb7596f8c36ad5750944a40972666276c6b02ec0c4121ef136a7f`. Questions written by the team are added later; each new version is logged.
- After this commit a test label changes only by a human decision written in the build log; the large-model score is then reported on the labels before and after the change.
- Earlier freeze of 2026-12-07 (`5c44d5b87188c3ab...`) replaced: Gate G1 failed on the first build: only ambiguous questions carried notes, and the context-only probe read that. The builder now puts an unrelated note on 40% of the other contexts; the solver check was repeated on the 87 negative items whose text changed. No model had been run.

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

## Amendment 1 (2026-12-07): the label scorer was faulty and is fixed

Added by hand after the first model runs. Nothing above this heading was changed.

- **The fault.** The two NOT_ANSWERABLE continuations stopped at the closing quote of the reason. In a written answer that
  quote and the comma after it are one token, so a model that answered correctly gave these two continuations almost no
  likelihood: the scorer could practically never choose NOT_ANSWERABLE.
- **How it was found.** On validation, the labels T1 wrote and the labels the scorer gave it disagreed. At that time T1
  had not been run on the test split. The untrained baselines had.
- **The fix** (commit `a5c7037`). All four continuations end with the comma after `reason`, and a run now stops if a
  continuation does not end at a token boundary of a real answer. The method (likelihood of four fixed continuations),
  the criteria, the reference rule and the test split are unchanged.
- **What was redone.** The prompt trials (same rule, same prompt chosen), B2, B2t, B3 and T1 on every set. The earlier
  numbers are in commit `c2e9868` and are not used.
- **One addition.** The 4-shot answers with a tuned threshold (B3t) are reported beside the three preregistered
  baselines. It was added after the freeze, so it takes no part in choosing the reference.
