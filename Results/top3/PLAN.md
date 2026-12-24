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

