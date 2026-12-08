# EDA findings

Written by `Code/evaluation/eda.py`; every number is in `Results/eda.json`.

**1. Sanity: is the data correct?** 3018 items have 0 missing fields, 0 duplicate (question, context) pairs, 0 invalid labels and 0 items that fail an execution check. Reading 30 random items found 0 wrong labels and 2 borderline cases (read by the build agent (Claude), not a team member). Nothing to change in the builder.

**2. Coverage: is everything included?** 11 variants across 10 domain groups leave 0 empty cells. Removals hit both WHERE and SELECT roles, so the results can be split by role in the error analysis.

**3. Realism: does it look like real data?** Synthetic databases have 5.5 tables of 5.1 columns, descriptions of 5.8 words and questions of 9.3 words; the real student_club database has 8 tables of 6.0 columns, 13.6-word descriptions and 13.9-word questions. The gap is why the real set is reported separately.

**4. Variability: is it repetitive?** 616 base questions have 615 distinct texts and 4 near-duplicate pairs; the commonest first word ("how") opens 28% of them. Splits are by database, so a repeated phrasing cannot carry an answer across splits.

**5. Label quality: can the labels be trusted?** 100% of items pass the execution checks. The solver check read 327 negative items of test and val and removed 10 (3%) that could be answered another way. Human agreement is added when the labels arrive.

**6. Leakage: can the model cheat?** 0 databases and 0 domain groups appear in two splits, 0 question texts repeat across splits, and the strongest surface feature (question length) separates ANSWERABLE with AUC 0.59. On validation the question-only probe reaches macro-F1 0.388 and the context-only probe 0.322, against 0.245 for the majority label. Macro-F1 pays for any answer in a rare class: guessing in the right proportions already scores 0.333. Against its own answers shuffled across items, the question-only probe gains 10.7 points (p = 0.0002) and the context-only probe 1.3 (p = 0.2601). Gate G1 failed: see gate_g1.json.

**7. Bias and balance** ANSWERABLE is 57% of train, 58% of val, 56% of test; across author models the ANSWERABLE share differs from train by at most 1 point. Metrics are macro-averaged, so the class sizes do not set the headline.

**8. Difficulty: does it separate weak from strong?** Three-outcome accuracy on the 150-item subset: b2-zero-qwen15 57%, b3-fewshot-qwen15 57%, t1-seed1 75%, b4-claude-sonnet 93%; 6 items are wrong for every method.
