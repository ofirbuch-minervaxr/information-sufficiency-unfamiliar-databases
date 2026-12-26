# How the system was developed

Everything here was measured on development questions only: `val` (87 questions, 3 databases) and `train120` (120 questions
from the 18 training databases). Right = the strict rule of `evaluate.py`. The sets are small, so a difference of 5 points or
less says little. The numbers come from `rounds/<round>/development.json` and `development.json`, written by `choose.py`.
What was corrected in the check, and when, is told under "The check of our own check", "The second check" and "A last correction". The
last one moved single questions only, so the sections before "Round 3: the judges" keep the numbers that we saw when we decided.

## Round 1 (24 December, morning)

- Writers: the existing model (Qwen2.5-Coder-7B) with one answer, the same model asked for up to three meanings, and our
  trained small writer (Qwen2.5-1.5B). Adding Phi-4-mini as a writer changed nothing, so it is not one.
- One judge (Qwen3-8B) voted on both sets. On `val` its first choice was right on 75.9% of the questions, against 69.0% for the
  existing model; on `train120` it was right on 74.2%, against 79.2%. So on `train120` the system was **worse**.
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
- On `val` the same judge is now right on 83.9%, and a second one (Ministral 3 8B) on 83.9% as well.
- Repeating the notes for the existing model's one answer changes little overall: 71.3% instead of 69.0% (measured again with the
  corrected prompt, see "The second check"). It is better on settled questions (83% instead of 63%) and worse on clear ones (67%
  instead of 74%), so the comparison with the existing model is not decided by that trick.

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

With these corrections the existing model went from 69.0% to 67.8% on `val`, the system of round 2 from 83.9% to 82.8%. (The second
check, below, brought both back by one question.)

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

- **Training helps a lot.** The big model gives the right first answer on 69.0% of `val` before our training (60 of 87) and on 86.2%
  after it (75 of 87).
- **How long (rule 7).** After one pass it is right on 74 questions, after two passes on 75. The version after two passes stays.
- **Habit (rule 5).** With a note for the other meaning the big writer falls from 21 to 18 right answers of 24 (88% to 75%). That is
  within the limit, so it stays; still, in 5 of the 24 it gave the first meaning against the note. The small writer falls from 14 to
  7 (58% to 29%): it has learned the habit. No set of writers that rule 1 would choose needs it, so we left it out of the system
  instead of training it again.
- **Writers (rule 1).** The best set shows the user's meaning on 84.5%. Within 2 points of it, the set with the fewest answers is
  the existing model's one answer plus the big trained model asked for two meanings: 83.3%, with 1.8 answers per question, and both
  meanings on 58% of the questions that have two (all sets: `development_writers.json`).

Three decisions before any judge voted on these answers (13:56 to 14:00):

- **A step away from rule 1.** The trained model is right more often with its one answer (86.2%) than with the first of its two
  meanings (81.6%). So its one answer joins the writers too. That is the set with the highest share of all (84.5%), and it shows
  1.86 answers per question instead of 1.83. Rule 1 had preferred the other set only because of these 0.03 answers.
- **Whose query stands for an answer.** When two writers' queries give the same rows, they become one answer, and one of the
  queries stands for it. Until now that was the existing model's; now it is the trained model's, which is right more often. So a
  right answer is among the candidates on 79 of the 87 questions instead of 78.
8. **Who comes first.** If the five votes put a right answer first on fewer `val` questions than the trained model does alone (75 of
   87), then the one answer of the trained model comes first, unless at least four of the five judges choose the same other answer.
   Four of five is the same clear majority that we use for the mark.

## The second check (24 December, 14:16, before any judge voted in round 3 and before any test question was run)

Another AI session that had taken no part in the work searched once more: the scoring, the fairness of the comparison, leaks, the
votes, the kappa, and what can go wrong in a long run. It found no leak, and no error that makes the new system look much
better than it is. We corrected everything it found:

1. **The existing model's best prompt was missing.** Asked for up to three meanings, the existing model is right first on 64 of the
   87 questions; with the prompts that we compared, on 60 and 61. Now a rule decides: of all the ways to ask the existing model for
   several answers, the main comparison uses the one that shows the user's meaning most often on `val` (`choose.py --existing`).
   All the others stay in the full table. **Result (14:49): "up to three meanings"**, with the user's meaning shown on 73.6% and a
   right first answer on 73.6%. Asking eight times shows it equally often, with fewer right first answers (69.0%); three answers
   give 73.0%, and 69.5% with the notes repeated (`development_existing.json`).
2. **The prompts with repeated notes** did not say what the notes are for, while our writers were told. Now they say it, and they
   were measured again.
3. **A row that is listed twice** made an answer wrong (the same names, one of them two times). It is no mistake any more; the
   [check that belongs to the BIRD questions](https://raw.githubusercontent.com/AlibabaResearch/DAMO-ConvAI/main/bird/llm/src/evaluation.py)
   does not count repeated rows either. The existing model gained one question by it (60
   right first answers instead of 59, and one more with its other prompts too), and so did our small model. The big trained model
   stays at 75.
4. **Rounding.** SQLite rounds 0.625 to 0.63, our check rounded it to 0.62. Now both round in the same way.
5. **Names in the copies.** A new building was called "Cedar Court 2", so a query with `LIKE '%Cedar Court%'` found too much there.
   New names no longer contain an old one.
6. **"None of the answers is right"** is a clear vote. It was counted as unreadable; now it is counted by itself.
7. **Kappa.** The usual formula (Fleiss) takes "answer 2" of one question and "answer 2" of the next for the same category, so its
   value depended on the order in which we store the answers. We report the kappa whose chance level is a blind choice among the
   answers of each question ([Randolph, 2005](https://files.eric.ed.gov/fulltext/ED490661.pdf)), and the usual one beside it.
8. **Long replies.** 2 of 77 votes of one judge were cut before the last line. The judges may now write 512 tokens instead of 320.
9. **A restart could mix old and new files.** Now every stored step remembers what it was made from, and the run stops when that has
   changed.
10. **Five of the 158 real questions** have no single right answer (four ties, one empty value). They are left out; 153 stay.
11. **14 of the 42 questions that a person had labelled** are test questions too. They are answered once, in the test run.

With the corrected check the existing model is right first on 69.0% of `val` (before: 67.8%), round 1 on 75.9% (74.7%), round 2 on
83.9% (82.8%), and the trained model on 86.2% (86.2%).

One more number for the reader, decided at the same time: a **softer check**, in which one right column is enough when the right
query has several (the room without its hotel). It shows whether the training only taught the model which columns to show. On
`val` it gives the existing model 72.4% and the trained one 90.8%, so the gain is not only that.

## Round 3: the judges (24 December, 15:35, before any test question was run)

Five judges voted on the 66 `val` questions that have two or three answers. Right first answers, of all 87 questions:

| Who votes | Right | | Before the last correction (see below) |
|---|---|---|---|
| nobody: our trained model alone | 76 | 87.4% | 75 |
| Qwen3-8B alone | 79 | 90.8% | 79 |
| Ministral 3 8B alone | 78 | 89.7% | 77 |
| Gemma 4 E4B alone | 78 | 89.7% | 77 |
| OLMo 3 7B alone | 75 | 86.2% | 74 |
| Phi-4-mini alone | 62 | 71.3% | 61 |
| three judges, average of all ten groups | 78 | 89.7% | 77 |
| **all five** | **78** | **89.7%** | **77** |

- **Judges (rule 2).** The five stay. Six votes cannot be read (five of OLMo, 8% of its votes, and one of Phi), because the reply was
  cut before its last line. The limit was 10%.
- **Five judges are not better than the best single one.** The difference is one question, and before the vote nobody knew which judge
  would be the best. The rule was written before, so five go to the test.
- **Who comes first (rule 8).** The five votes are right on more questions than the trained model alone. So the votes decide.
- **The mark (rule 3).** We started from the idea that judges who split 3-2 or wider show a question with two meanings. That finds only
  5 of the 24, and marks 2 of the other 63 by mistake: the judges mostly agree on the more usual meaning, also when there is a second
  one. Our own two models know it better. The interim model and the trained writer each give a probability that the question has two
  meanings; when the average of the two is at least 0.3, the question gets the mark. That finds 18 of the 24, with 1 mistake (F1 84).
  The best pair of signs reaches F1 88. That is less than 5 points better, so the single sign stays.
- **Go or stay (rule 4).** First answer right 89.7% and meaning shown 86.2%, against 83.9% and 81.6% in round 2. So round 3 goes to the test.
- **What is still wrong.** 9 first answers. In 8 of them no writer wrote a right query, so no judge could have found it. In 9 of the 24
  questions with two meanings the second meaning is missing, because nobody wrote it.

All panels and all rules for the mark: `development.json`.

**Words for the reader.** On 6 of these 66 questions two answers had the same description, so a user could not tell them apart. One more
step now writes a few words on how each answer understands the question (`prompts/differences.md`). Only the reader sees them: the judges
do not, and no answer, order or mark depends on them.

## A last correction (24 December, 15:45, before any test question was run)

We read all first answers of the new system that counted as wrong on `val`, and the wrong answers of the existing model. One was no
mistake: "8.3" percent, where the right query gives 8.33. An answer that is rounded to one decimal is right now, for every system; 8 or
8.4 is still wrong. When two queries give 8.3 and 8.33, they also become one answer (on `val` that would join two answers of one
question; its votes were not repeated).

The correction gives one more right first answer on `val` to our trained model and to the system, and one more on `train120` to the existing model
(79.2% to 80.0%) and to round 1 (74.2% to 75.0%). The existing model stays at 69.0% on `val`. All choices were made again with
the corrected check: the same writers, the same prompt for the existing model, the same mark, the same order.

## Round 4: a writer that also learned from questions that people wrote (25 December). It failed

**Why.** In the test our trained model alone was weaker than the existing model on 153 questions that people wrote (66.7% against 74.5%). It had learned only
from questions and databases that we made. So we trained it once more, with 1,025 more questions that people wrote about 43 other real databases (2,370
questions together, 102 minutes, the same settings). The rule was written before (`PLAN.md`): the new writer is taken when the whole system gets
better on `real_val` (120 real questions, 3 databases) and loses at most 2 questions on `val`.

Right first answers:

| | `val` (87), before | with the new writer | `real_val` (120), before | with the new writer |
|---|---|---|---|---|
| Existing model, one answer | 60 | 61 | 83 | 83 |
| Our trained model alone | 76 | 74 | 77 | 76 |
| Three writers, no judges | 75 | 76 | 80 | 86 |
| **The whole system** | **78** | **80** | **90** | **87** |
| A query of the trained model that does not run | 2 | 5 | 12 | 5 |

- **Not taken.** On `real_val` the system got worse on 10 questions and better on 7 (95% interval -9.2 to +4.2 points). That can be chance, but the rule asks for more
  right answers, not for as many. The system of the test stays.
- **What the new training did.** The queries for real databases run more often: 5 of 120 do not run, before 12. But they are not right more often (76, before 77). A query that runs is
  not yet the right one.
- **What is missing.** 25 of the 120 questions get no right query from any writer, before and after. No judge can repair that.
- **The judges help more than the training here.** Without them the old writers are right on 80, with them on 90.
- The existing model wrote its answers on `val` once more for this round. One of the 87 came out with another result (61 right, not 60): the same model does not
  always write the same words when the questions run in other groups.
- The limit of the mark was chosen again on `val`: with the new writer its own probability is enough (at least 0.3; 19 of 24 found, 1 mistake in 63).
- **The system as it is, on the same 120 questions** (it had been fixed before): first answer right 75.0% against 69.2% (11 fixed, 4 broken, 0.0 to +11.7 points), the right answer is shown in 78.3% against
  69.2% (+4.2 to +15.0). These questions had a say in the choice above, so they are not a test. The test on unseen real databases is `real_test` (`PLAN.md`).

All numbers: `rounds/4/decision.json`, `rounds/4/development.json`, `rounds/4/*/metrics.json`, `real_val/metrics.json`.
