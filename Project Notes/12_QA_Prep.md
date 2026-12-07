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

**10. Why split by domain group?**
So that no database and no domain is seen in both training and test. The claim is about unfamiliar databases.

**11. Did you check for shortcuts?**
Yes, with probes that see one cue only. The question words alone beat the majority label by more than our limit (Gate
G1 failed): ambiguous questions are worded more loosely. We did not hide it: the question-only probe is the floor to
beat, and a question-only LoRA is trained as a control.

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
One run can be lucky. All seeds are reported; the preregistered model is seed 1.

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
before any model ran (`Results/PREREGISTRATION.md`).

## The extra ideas and the limits

**25. Is the panel of three a fair comparison?**
No, and we say so: it runs SQL, so it sees every row, while the judge sees a description. It answers a different
question: can agreement between attempts replace a trained judge?

**26. What does the pressure test measure?**
Whether a right verdict survives empty insistence, and whether it changes when the user gives the missing fact. Both
directions are needed; never changing is not a virtue.

**27. What are the main limits?**
Synthetic databases written by one model family; one real database without UNDERSPECIFIED items; BIRD may be in the
base model's pre-training; English only; human agreement still to be measured.

## The results (fill in after the final runs)

**28. Does training help, and by how much?**

**29. Does the gain hold on the real database?**

**30. Where does your model still fail, and what would you try next?**
