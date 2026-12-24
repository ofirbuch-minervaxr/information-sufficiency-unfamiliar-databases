# How the system was developed

Everything here was measured on development questions only: `val` (87 questions, 3 databases) and `train120` (120 questions
from the 18 training databases). Right = the strict rule of `evaluate.py`. The sets are small, so a difference of 5 points or
less says little. The numbers come from `rounds/<round>/development.json` and `development.json`, written by `choose.py`.

## Round 1 (24 December, morning)

- Writers: the existing model (Qwen2.5-Coder-7B) with one answer, the same model asked for up to three meanings, and our
  trained small writer (Qwen2.5-1.5B). Adding Phi-4-mini as a writer changed nothing, so it is not one.
- One judge (Qwen3-8B) voted on both sets. On `val` its first choice was right on 75.9% of the questions, against 69.0% for the
  existing model; on `train120` it was right on 71.7%, against 77.5%. So on `train120` the system was **worse**.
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
- On `val` the same judge is now right on 82.8%, and a second one (Ministral 3 8B) on 83.9%.
- Repeating the notes for the existing model's one answer changed nothing overall (69.0% before and after), so the comparison
  with the existing model is not decided by that trick.

What was still missing: on 12 of the 24 `val` questions with two meanings, the answers did not hold both of them.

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
