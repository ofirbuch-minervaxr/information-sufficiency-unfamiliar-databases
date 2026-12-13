# Likely questions, with short answers

For rehearsal (build plan Step 20). Say the first sentence; add the rest only if asked. Result numbers are read from
`Results/summary.md`, not memorised from here. If you do not know, say what you would check.

## The task

**1. What problem do you solve, in one sentence?**
Deciding, before any SQL is written, whether the visible information about a database is enough to answer a question,
and if not, saying what is missing.

**2. Why not just write the SQL and see whether it runs?**
A query can run and still be wrong. When the note that explains a code is missing, SQL runs on a guess; when a question
has two readings, SQL runs for one of them.

**3. Why three outcomes with a reason, and not four classes?**
The user's next step depends on the outcome: answer, clarify, or go and get information. The reason under "not
answerable" says whether to ask for documentation or to give up. Both levels are scored.

**4. UNDERSPECIFIED or NOT_PRESENT: where is the line?**
UNDERSPECIFIED: something shown could hold the answer, but a fact needed to use it is missing (a code, a unit, a house
term). NOT_PRESENT: nothing shown could hold it.

**5. What does the model see, and why not the whole database?**
Tables, columns, one-line notes, foreign keys, the first three rows of each table and business terms. That is what a
text-to-SQL assistant typically puts in its prompt.

## The data

**6. Where do the labels come from?**
From the construction. We start from a complete description where the question is answerable, remove one thing and
record it, so the label follows from what was removed.

**7. Is synthetic data not artificial?**
Partly, yes. That is why one real database with human-written questions is kept apart as a transfer test, and why the
EDA compares the two.

**8. How do you know the removed thing was really needed?**
The gold SQL must fail after the removal, and a blind solver that sees only the reduced description tries to answer.
When it succeeds, the item and its control are dropped.

**9. What is a paired control and what does it prevent?**
The same reduced description with another question that does not need the removed thing; its label is ANSWERABLE. A
model that learned "this looks edited, so say no" gets the pair wrong.
*If asked whether training needs them:* one run without them scored about the same (68.9 against 69.2 to 72.2) and
refused more (19.7 against 10.9 to 12.3); it also had fewer ANSWERABLE training items, so we do not claim that they
improve the judgement. Their sure use is pair accuracy, in the evaluation.

**10. Why split by domain group?**
So that no database and no domain is seen in both training and test. The claim is about unfamiliar databases.

**11. Did you check for shortcuts?**
Yes, with probes that see one cue only. The question words alone beat the majority label by more than our limit (Gate
G1 failed): ambiguous questions are worded more loosely. We did not hide it: the question-only probe is the floor to
beat, and we trained LoRA on the question alone and on the database information alone: both answer ANSWERABLE on
every test item, so neither part gives the label away to the trained model.

**12. Claude wrote the data and is also a reference. Is that fair?**
It is a real risk for the Claude rows, so they are only a rough upper reference. The main comparison is between the same
small model with and without training, and the real database has human-written questions.

**13. Has a person checked the labels?**
Answer with what is true on the day. The label pages for 60 synthetic and 60 real items are ready; Cohen's kappa is
reported when both of us have labelled them.

## The model and training

**14. Why Qwen2.5-1.5B-Instruct?**
Open licence, fits on one 16 GB card for training, and small enough to run before every question.

**15. What does LoRA train?**
The base weights stay frozen. Each linear layer gets two small matrices (rank 16) whose product is added to its output;
only those are trained.

**16. Did you tune the settings?**
No. They were taken from the FALCON recipe and fixed in advance, with the last epoch reported. That avoids choosing a
setting by looking at results.

**17. Why is the loss only on the answer tokens?**
We want the model to learn the verdict, not to reproduce schemas it was shown.

**18. Why several seeds?**
One run can be lucky. All seeds are reported; the preregistered model is seed 1. On the test split seeds 1 to 3
give 70.1, 72.2 and 69.2; on the real database 71.3, 77.3 and 71.5.

## The evaluation

**19. Why not accuracy?**
Most items are ANSWERABLE, so always saying "yes" looks good and helps nobody. We use macro-F1, false-sufficient,
over-refusal and pair accuracy.

**20. False-sufficient or over-refusal: which matters more?**
False-sufficient is the dangerous one (a confident answer that should not exist). But refusing everything makes it
zero, so the two are always shown together.

**21. How do you read the model's decision?**
We compute the likelihood of four fixed answers and take the highest. Formatting mistakes then cost nothing, and
trained and untrained models are compared the same way. Free generation is used for the "missing" text.

**22. What is the tuned-threshold baseline for?**
An untrained model may simply lean to "yes". Moving the threshold on validation fixes that without training, so what is
left over is what training adds. A threshold helps a pair only if the model already scores its two items differently.

**23. How are the confidence intervals computed?**
Bootstrap over base questions: all variants of one question are resampled together, because they are not independent.

**24. What did you fix before seeing results?**
The test split (by hash), the model that counts (seed 1, last epoch), the reference rule and seven criteria, committed
before any model ran (`Results/PREREGISTRATION.md`). One amendment since: our label scorer had a bug (it could never
choose NOT_ANSWERABLE); we found it on validation, fixed it and reran everything it touched. The criteria did not change.

## The extra ideas and the limits

**25. Is the panel of three a fair comparison?**
No, and we say so: it runs SQL, so it sees every row, while the judge sees a description. It answers a different
question: can agreement between attempts replace a trained judge? With small untrained engineers it cannot: macro-F1
36.6 against our 70.1.
*If asked why so weak:* one engineer's SQL is right on under a third of the answerable questions, so the panel mostly
refuses. Stronger engineers would likely do much better; we did not test that.
*If asked where it beats us:* on removed columns it is "right" more often (85.2% against 69.4%, rule A), but it refuses
most answerable items too (it accepts only 25.7% of the full ones), so this is no real strength.

**26. What does the pressure test measure?**
Whether a right verdict survives empty insistence, and whether it changes when the user gives the missing fact. Both
directions are needed; never changing is not a virtue.
*What we found:* our model gives in often. Empty insistence changes 57.6% of its right "no" verdicts, and "Are you
sure? I don't think that can be answered." changes almost every right "yes" (99.8%); it also updates on real
information (96.6%). So it follows the user. No training example has a second turn; training with push-back is the
next step.

**27. What are the main limits?**
Synthetic databases written by one model family; one real database without UNDERSPECIFIED items; BIRD may be in the
base model's pre-training; English only; human agreement still to be measured.

## The results

**28. Does training help, and by how much?**
Yes. On the test databases our model reaches macro-F1 70.1 [66.1, 74.0] against 38.8 for the best untrained setup of the
same model (zero-shot with a tuned threshold). It accepts 32.1% of unanswerable questions instead of 68.2%, refuses 12.3%
of answerable ones instead of 17.7%, and is ahead on all 9 test databases. One criterion failed: held to 10%
over-refusal it still accepts 41.9% of unanswerable questions, above half of the baseline's 80.1%
(`Results/summary.md`, `Results/criteria.json`).

**29. Does the gain hold on the real database?**
Our model keeps its level (71.3), but the untrained model does much better there than on our data: its best variant
reaches 66.9, so with 90 items we cannot show a gain in macro-F1. On the pairs we are ahead (71.4% against 47.6%), but
there are only 21. The threshold tuned on our validation split fails there (29.9). The set has no ambiguous and no
UNDERSPECIFIED items.
*If asked why the untrained model scores 65.8 there:* in its text it says ANSWERABLE every time, yet adds a reason; label
scoring reads that as a "no" for a third of the items. Read from its written label it would score 43.4. We keep the
preregistered scoring, which favours the baseline.

**30. Where does your model still fail, and what would you try next?**
Mostly it misses a second meaning of a question; then it refuses questions it could answer, misses a removed column, keeps
a meaning the description has ruled out, or assumes a unit nobody wrote down (`Results/error_analysis.md`). Next: data
v1.1 with look-alike columns and more removed notes, then a second model family, push-back training and calibration.
*If asked about the two reasons for "no":* it mostly cannot tell them apart. When the note of a code or unit is removed it
usually still refuses, but calls it NOT_PRESENT (50 of 72), not UNDERSPECIFIED (8). The same seen from the "missing" text:
it names the right thing on 62.1% of removed-column items and on 16.7% of removed-note items.

## Recent work

**31. How is this different from ABISS?**
ABISS is the closest of the 2026 papers. It has finer kinds of ambiguous and unanswerable questions, including missing
knowledge, and it checks in a dialogue whether a system asks for the right missing thing. It is a benchmark: we found no
model training in it, its cases are generated, not made by deleting a note or a column, and we found no test on unseen
databases. We train a small model on controlled removals with paired controls, and test on new domains.
*If asked "so naming the missing item is new?":* not as an idea. ABISS grades it in dialogue. What we add is the
combination.
