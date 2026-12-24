# How the system was developed

Everything here was measured on development questions only: `val` (87 questions, 3 databases) and `train120` (120 questions
from the 18 training databases). Right = the strict rule of `evaluate.py`. The sets are small, so a difference of 5 points or
less says little. The numbers come from `rounds/<round>/development.json` and `development.json`, written by `choose.py`.
All of them use the check as it is now; what was corrected in it, and when, is told under "The check of our own check".

## Round 1 (24 December, morning)

- Writers: the existing model (Qwen2.5-Coder-7B) with one answer, the same model asked for up to three meanings, and our
  trained small writer (Qwen2.5-1.5B). Adding Phi-4-mini as a writer changed nothing, so it is not one.
- One judge (Qwen3-8B) voted on both sets. On `val` its first choice was right on 74.7% of the questions, against 67.8% for the
  existing model; on `train120` it was right on 73.3%, against 78.3%. So on `train120` the system was **worse**.
- Reading the mistakes showed three causes:
  1. The judge overlooked the note that settles the meaning ("Revenue includes every invoice we send, whether or not it has
     been paid"), which sits in the middle of a long description.
  2. The one-sentence descriptions quoted values that were not the result ("the total is 210,000 shekels" for a query that
     returns 651,000), because the describing model saw sample rows.
  3. The judge preferred an id number with a count over the name the user asked for.

## Round 2

- The notes of the database are repeated beside the question, for the judges and for the "up to three meanings" prompt.
- The describing model no longer sees sample rows and is told not to state values.
- The judge is told that notes win, that names are better than ids, and that a small database proves nothing.
- On `val` the same judge is now right on 82.8%, and a second one (Ministral 3 8B) on 82.8% as well.
- Repeating the notes for the existing model's one answer changes little overall (67.8% before, 69.0% after: better on settled
  questions, worse on clear ones), so the comparison with the existing model is not decided by that trick.

What was still missing: on 13 of the 24 `val` questions with two meanings, the answers did not hold both of them.

## Round 3: the rules, written before its results were seen (24 December, 12:38, while the training ran)

The big model (Qwen2.5-Coder-7B) is trained on the same 1,345 practice questions as the small one, with the notes beside the
question. It gives its answer and, asked a second time, always two meanings. `train120` cannot be used here, because this
model learned from those databases. So on `val`:

1. **Writers.** The existing model's one answer is always in. To it we add some of: its "up to three meanings", the trained small
   model, the trained big model, the trained big model asked for two meanings. The set with the largest share of meanings shown
   among the first three answers wins, before any judge votes. If two sets differ by less than 2 points, the one that gives
   fewer answers wins.
2. **Judges.** They stay five, each from another maker, unless one of them cannot be read on more than 10% of the questions.
3. **The mark.** The rule with the highest F1 against clear and settled questions. Two signs together are taken only when they
   are more than 5 points better than the best single sign, because 87 questions are few for so many rules.
4. **Go or stay.** If the first answer (after five votes) and the share of meanings shown are together lower than in round 2,
   the system of round 2 goes to the test.

## The check of our own check (24 December, 13:05, before any test question was run)

A second AI session that had taken no part in the work searched the code for leaks and for errors in the scoring. It found no
way for a right answer, a label or the name of a writer to reach a model. It found four errors, which we corrected at once:

1. **Ties.** On some of the ten copies two rows were equally good ("the guest with the most visits"), so a right query could show
   the other one and count as wrong. Copies with a tie are now passed over, and another copy is taken.
2. **Empty results.** On some copies the right query found nothing, zero or NULL, which many wrong queries give too. Such copies
   are passed over as well.
3. **Votes that cannot be read** counted as a disagreement between the judges. Now they say nothing.
4. Comparing two long results with many equal rows could take minutes. It now takes a fraction of a second, with the same verdicts.

The existing model went from 69.0% to 67.8% on `val`, the system of round 2 from 83.9% to 82.8%.

The session also asked a good question. In our data the note that settles a question points to the **first** of its two
meanings, so a model could be right by habit, without reading the note. We test that: 72 test questions and 24 `val` questions
get a note for the **other** meaning (`test_second`, `val_second`; the notes are in `Data/top3/second_meaning_notes.json`).
The notes were written by one AI session that saw neither the system nor a result.

Writing them showed two mistakes in our own test data: the notes of `fulfilment_warehouse:a04` ("a bin's fullness is the plain
number of units") and `motor_insurance:a07` ("business fleet cars, taxis and rentals alike") settle the **second** meaning, not the
first. We corrected the right answer of these two settled questions before the test ran (`core.py`, `NOTE_GIVES_THE_SECOND`).
Then another AI session read every note of `val` and test, the usual and the new ones, in mixed order and without our labels: for
all 192 it named the meaning that we count as right.

Two more decisions, written before any model saw such a question:

5. **Habit.** If a trained writer is right on `val_second` less often than on the same questions with the usual note, by more than
   20 points, it has learned the habit. Then it is trained again, with both kinds of notes for the training questions, and round 3
   is measured with that writer.
6. The existing model is also asked for three answers with the notes repeated beside the question, as our writers see them.
7. **How long to train** (13:32, before the big writer has answered a question). Its error on the validation questions rose from
   0.154 after the first pass over the practice questions to 0.190 after the second one, a sign of learning by heart. So the versions
   after one pass and after two both answer `val`. The one with more right first answers stays; on a tie, the one after one pass.

## Round 3: what came out

- **Training helps a lot.** The big model gives the right first answer on 67.8% of `val` before our training (59 of 87) and on 86.2%
  after it (75 of 87).
- **How long (rule 7).** After one pass it is right on 74 questions, after two passes on 75. The version after two passes stays.
- **Habit (rule 5).** With a note for the other meaning the big writer falls from 21 to 18 right answers of 24 (88% to 75%). That is
  within the limit, so it stays; still, in 5 of the 24 it gave the first meaning against the note. The small writer falls from 14 to
  7 (58% to 29%): it has learned the habit. No set of writers that rule 1 would choose needs it, so we left it out of the system
  instead of training it again.
- **Writers (rule 1).** The best set shows the user's meaning on 83.3%. Within 2 points of it, the set with the fewest answers is
  the existing model's one answer plus the big trained model asked for two meanings: 82.2%, with 1.8 answers per question, and both
  meanings on 58% of the questions that have two (all sets: `development_writers.json`).

Three decisions before any judge voted on these answers (13:56 to 14:00):

- **A step away from rule 1.** The trained model is right more often with its one answer (86.2%) than with the first of its two
  meanings (81.6%). So its one answer joins the writers too. That is the set with the highest share of all (83.3%), and it shows
  1.86 answers per question instead of 1.83. Rule 1 had preferred the other set only because of these 0.03 answers.
- **Whose query stands for an answer.** When two writers' queries give the same rows, they become one answer, and one of the
  queries stands for it. Until now that was the existing model's; now it is the trained model's, which is right more often. So a
  right answer is among the candidates on 79 of the 87 questions instead of 77.
8. **Who comes first.** If the five votes put a right answer first on fewer `val` questions than the trained model does alone (75 of
   87), then the one answer of the trained model comes first, unless at least four of the five judges choose another one. Four of
   five is the same clear majority that we use for the mark.
