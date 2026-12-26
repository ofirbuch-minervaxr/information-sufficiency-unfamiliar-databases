# What we fixed before the test ran

Written on 24 December 2026, before any answer of the new system on the test questions existed.

## The question

A usual Text-to-SQL model gives one answer. Does the user find what they meant more often when a system shows the closest
answer, up to two more, and a mark for questions with more than one meaning?

## The questions we test on

| Set | Questions | Databases | Used for |
|---|---|---|---|
| validation | 87 (39 clear, 24 settled by a note, 24 with two meanings) | 3 | all choices |
| train120 | 120 (a fixed sample) | 18 | the first round of choices; our trained writers have no say here, because they learned from these databases |
| **test** | **253** (109 clear, 72 settled by a note, 72 with two meanings) | 9 | **one run, after this file** |
| audit | 28 | 9 | together with 14 test questions: agreement with the labels that a team member gave earlier |
| test_second | the 72 settled test questions, with a note for the other meaning | 9 | does the system read the note, or is it right by habit? |
| student_club | 153 questions written by people (BIRD) | 1 | a second test, on a real database |

The test databases were used for no choice, no prompt and no training. They are the ones of the interim (`test` split of
`Data/processed/suff_v1.jsonl`), and never changed since. The interim model, which gives half of the mark now, was measured on them
then; no choice here used that result. One correction, made before the test ran: for two settled questions
the note gives the second meaning, so that one is the right answer (see `DEVELOPMENT.md`).

## What we compare

- **Existing model:** Qwen2.5-Coder-7B with a usual prompt, one answer. The interim had no model that answers the user, so
  this is a stand-in. The small writer of the interim (Phi-4-mini) is measured too.
- **Existing model with up to three answers:** the same model, asked for several answers. So three answers are compared with three
  answers, and one with one. We tried four ways to ask: three answers; three answers with the notes of the database repeated beside
  the question; up to three different meanings, also with the notes; and the usual prompt asked eight times with some chance
  (temperature 0.8), where equal results are joined and the most frequent answers are shown. The main comparison uses the way that
  did best on `val`; all four are in the full table.
- **Existing model with one answer and the notes repeated:** is it only that our writers see the notes twice?
- **The trained model alone:** how much comes from our training, and how much from the other writers and the judges?
- **New system:** see `Code/top3/README.md` and `Code/top3/config.json`.

## What is tested

Fixed on 24 December 2026, 16:18, before the run. The same thing for the computer: `Code/top3/config.json`, `Code/top3/prompts/` and
`Code/configs/models.json` (exact versions). How each choice was made: `DEVELOPMENT.md`.

- **Writers.** The big model that we trained (Qwen2.5-Coder-7B with our LoRA, seed 1, two passes) writes its one answer and, asked a
  second time, two meanings. The existing model writes its usual one answer. When two queries give the same rows, the query of the
  trained model stands for that answer.
- **Judges.** Qwen3-8B, Ministral 3 8B, Gemma 4 E4B, OLMo 3 7B and Phi-4-mini, one vote each.
- **Who comes first.** The answer with the most votes. On a tie, the one that more judges also call possible, then the one that more queries lead to,
  then the one that the trained model wrote first.
- **The mark.** Our interim model and our trained writer each give a probability that the question has two meanings. When the average of the
  two is at least 0.3, the question gets the mark. The votes of the judges play no part in it.
- **The main comparison with several answers.** The existing model asked for up to three meanings, with the notes of the database
  repeated beside the question.
- **For the reader only.** One more step writes a few words on how each answer understands the question ("by the number of seats").
  The judges do not see them, and they change no answer, no order and no mark.

What these settings give on the 87 development questions:

| | First answer right | User's meaning shown | Both meanings shown | Answers |
|---|---|---|---|---|
| Existing model, one answer | 69.0% | 59.8% | 0.0% | 1.00 |
| Existing model, up to three meanings | 73.6% | 73.6% | 33.3% | 3.00 |
| Trained model alone | 87.4% | 75.3% | 8.3% | 1.03 |
| **New system** | 89.7% | 86.2% | 62.5% | 1.86 |

On the same questions the mark is on 18 of the 24 questions with two meanings, and by mistake on 1 of the other 63 (F1 84).

These numbers helped to choose, so the test will probably come out lower. We report what comes out, also if the new system is not
better. The three parts of the run (`core`, `side`, `rest`) exist only because the graphics card is shared; nothing is changed
between them.

## What we measure

1. **First answer right.** The first query returns the same rows as the right query, on the real database and on at least 8 of 10
   larger copies with other values. Extra columns are allowed; a row that is listed twice, or a number that is rounded to one
   decimal, is no mistake. For a question with two meanings, either one counts.
   A copy on which the right query has a tie, or gives nothing, zero or NULL, is replaced by another copy.
2. **The user's meaning is shown.** The share of what the user may have meant that is among the answers shown: for a question
   with two meanings, showing one of them counts half.
3. **Fixed and broken.** How many first answers became right, and how many right ones were lost, over all questions.
4. **The mark.** How many questions with two meanings get it, and how many others get it by mistake.
5. **Agreement.** Between the judges, for "which answer is best": the share of pairs that agree, and a kappa whose chance level is a
   blind choice among the answers of the question ([Randolph, 2005](https://files.eric.ed.gov/fulltext/ED490661.pdf)); Fleiss' kappa and Krippendorff's alpha beside it. Between the system and a
   person, for "more than one meaning or not": Cohen's kappa.
6. **Every database by itself.** In how many of the 9 test databases the new system has more right first answers.
7. **Reading or habit.** The first answers on `test_second`, beside those on the same questions with the usual note.
8. **A softer check.** As number 1, but one right column is enough when the right query has several. Is the gain more than the
   choice of columns?

The differences are reported with a 95% interval (2,000 resamplings of the questions; the two versions of one question, with
and without the note that settles it, are drawn together). No improvement is a result too.

# Round 4: questions that people wrote

Written on 25 December 2026, 03:30, before the new writer was trained and before any model saw `real_val` or `real_test`. Everything above stays as it
was, and so do its results.

**Why.** On the 253 test questions the first answer of the new system is right much more often. On the 153 questions that people wrote (`student_club`)
the model that we trained is weaker than before its training when it works alone: 66.7% against 74.5%, 3 fixed and 15 broken. 11 of the 15 lost queries
do not even run: it looks for a column in the wrong table, or uses a function that SQLite does not have. It learned only from questions and small databases that we made.

**What changes.** Only the writer that we train. It gets the same training as before, with the same settings, and with 1,025 more questions that people
wrote about 43 other real databases (`bird_train`, from the training part of BIRD). The prompts, the judges, the order and all rules stay. The limit of the mark is
chosen once more on `val`, in the same way as before, because it uses a probability of this writer.

**What it is chosen on.** `val` (our 87 questions) and `real_val` (120 real questions, 3 databases). The new writer is taken when, for the first answer of the
whole system, `real_val` gets better and `val` loses at most 2 questions. Otherwise the system stays as it is, and we report that the round failed.

**What it is tested on, once.**

| Set | Questions | Databases | Seen before? |
|---|---|---|---|
| **real_test** | 196 questions that people wrote (BIRD) | 4 | no, by no model of ours |
| student_club | 153 questions that people wrote (BIRD) | 1 | second time: it showed the weakness |
| test | 253 of ours | 9 | second time, to see that nothing is lost |

The comparison is the same as above: the existing model with one answer and with up to three meanings, the trained model alone, and the whole system. `real_test` is the
number that counts for this round, because nothing was decided on it.

**How it ended, and what `real_test` is used for now.** Written on 25 December 2026, 21:50, before any model saw `real_test`.

- The round failed. With the new writer the whole system is right first on 87 of the 120 questions of `real_val`; before on 90. (`val`: 80 of 87,
  before 78.) So the system stays as it is, and nothing is run a second time on `student_club` and `test`. Details: `DEVELOPMENT.md`, round 4.
- `real_test` is still unseen, and nothing was decided on it. It is used once now, for the system as it is: does it help on real databases,
  not only on one? The comparison is the same as above: the existing model with one answer and with up to three meanings, the trained model alone, the new system.
- The main number for questions that people wrote is then the one over `student_club` and `real_test` together: 349 questions, 5 databases, with an
  interval over the questions and one over whole databases. Each of the two is reported by itself, too.
- `real_val` does not count here, because it had a say in the choice between two systems.
- Nothing is changed after this run. We report what comes out, also when the new system is not better.
