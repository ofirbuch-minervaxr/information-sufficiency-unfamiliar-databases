# The closest answer, and up to two more

A user asks a question about a database. A usual Text-to-SQL model gives one answer and never says that the question could
mean something else. This system shows the closest answer, up to two more that are probably close, and a mark when the
question can mean more than one thing.

| Step | What happens | File |
|---|---|---|
| 1. write | the existing model writes one query; the same model after our training is asked twice, and the second time it has to give two meanings | `run.py` |
| 2. run | every query runs on the database; the ones that fail are thrown out | `core.py` |
| 3. merge | queries that return the same rows become one answer, described in one plain sentence; a few more words tell the user how the answers differ (the judges do not see those) | `core.py`, `run.py` |
| 4. vote | five judges, each a model of another maker, pick the best answer, alone, in shuffled order, not knowing who wrote it | `run.py` |
| 5. decide | most votes first, up to two more after it; the mark follows the rule in `config.json` | `core.py` |

## Run it

```bash
python Code/top3/demo.py page                    # the demo with the stored answers: open Results/top3/demo.html
python Code/top3/run.py --set test               # the whole system on the 253 test questions (one 16 GB graphics card)
python Code/top3/evaluate.py --set test          # the comparison table, from the stored files, no graphics card
python Code/top3/recount.py --set test           # the main numbers once more, with a separately written count
```

A new question, live (loads the models one after the other; three trials took two, three and a half, and five minutes):

```bash
python Code/top3/demo.py ask parcel_courier "How many stops did Rina Levi complete?"
python Code/top3/demo.py serve                   # the same in a browser, on this computer only
```

Everything a model wrote is stored in `Results/top3/<set>/`, so the numbers can be recalculated without running a model.
`run.py` skips steps whose file is already there, and stops when the prompts, the models or the settings have changed since that
file was made; delete a file to run its step again. The trained models are not in the
repository (`runs/`); the two commands under "Training" make them again.

## Results

<!-- BEGIN closest -->
A real test question (`motor_insurance:a05:ambiguous`): **“Which agent brings in the most business?”**

| Existing model | New system |
|---|---|
| **Hila Dor, 15800.0** The name of the agent with the highest total annual premium from all policies they sold. | ⚠ This question can mean more than one thing.<br>1. **Hila Dor** The name of the agent with the highest total annual premium.<br>2. **Sivan Bar** The name of the agent who has sold the most policies. |

| 253 test questions on 9 databases that we never trained on | Existing model, one answer | Existing model, up to three answers | New system |
|---|---|---|---|
| The first answer is right | 74.3% | 76.3% | 88.5% |
| What the user meant is among the answers | 64.4% | 71.5% | 85.0% |
| Both meanings are shown (72 questions with two) | 0.0% | 25.0% | 43.1% |
| Marked “this can mean more than one thing” | never | never | 44 of 72, and 4 of the other 181 by mistake |

- First answers against the existing model: 44 fixed, 8 broken (95% interval of the difference +8.0 to +20.7 points; +6.7 to +22.4 when whole databases are drawn instead of questions). More right answers in 7 of 9 databases, as many in 1.
- Up to three answers against up to three: the difference in “what the user meant is among the answers” is +9.2 to +18.3 points (95% interval). The new system is ahead in 9 of 9 databases.
- The existing model is Qwen2.5-Coder-7B with a usual prompt. The interim had no model that answers the user, so it is a stand-in. For up to three answers it is asked for up to three different meanings, with the notes of the database beside the question: of all the ways that we tried, this one did best on our development questions.
- An answer is right when it returns the same rows as the right query, on the database and on at least 8 of 10 larger copies of it.
- Where the gain comes from: the same existing model after our training, alone, is right first in 86.2% and shows what the user meant in 74.9%. The whole system: 88.5% (10 fixed, 4 broken, -0.4 to +5.4 points) and 85.0% (+7.3 to +13.3 points).
- What still goes wrong: 29 first answers. In 15 of them no model wrote the right query, in 8 a right answer is shown second or third, and in 6 a right query was written but lost when equal answers were joined: a wrong one that came before it gave the same rows on the small real database. In 41 questions with two meanings the user does not see both; in 41 of these no model wrote the second one.
- Reading or habit? In our data the note that settles a question points to the first of its two meanings. With a note for the other meaning (72 questions) the first answer is right in 36.1% (usual note: 62.5%) with the existing model and in 72.2% (usual note: 86.1%) with the new system.
- On 349 questions that people wrote about 5 real databases (BIRD) the first answer is right in 50.4% with the existing model and 53.9% with the new system (22 fixed, 10 broken, 95% interval of the difference +0.3 to +6.6 points; +1.8 to +6.2 when whole databases are drawn). The right answer is among the answers shown in 50.4% with one answer, 54.2% with up to three, and 57.6% with the new system (new minus one answer: +4.0 to +10.3 points; new minus up to three: -0.6 to +7.2).
- Each set by itself, existing model to new system: `student_club` (153 questions) 74.5% to 75.8% first right, 77.1% (up to three) to 81.0% shown; `real_test` (196 questions) 31.6% to 36.7% first right, 36.2% (up to three) to 39.3% shown.
- On these questions the model that we trained is weaker than before the training when it works alone: 47.3%. It learned only from questions and small databases that we made.
- We tried to repair that, and it failed: the same model was trained once more, with 1,025 more questions that people wrote about 43 other databases. On 120 real questions the whole system was then right on 87, before on 90. By the rule that was written before, the new model was left out.
- What the five judges add to the first answer: on our test questions 87.4% to 88.5% (6 fixed, 3 broken, 95% interval -1.2 to +3.6 points); on the questions that people wrote 51.9% to 53.9% (13 fixed, 6 broken, 95% interval -0.3 to +4.3 points); with a note for the other meaning 56.9% to 72.2% (13 fixed, 2 broken, 95% interval +5.6 to +26.4 points).
- The mark against one person, on 39 older questions: the same decision on 67%, kappa 0.03 (95% interval -0.25 to +0.36). That is too few questions to say how well they agree.
- Two people have not judged the questions yet, so there is no kappa between people for this system.
<!-- END closest -->

The full table, with every part measured alone: `python Code/top3/evaluate.py --set test`.

## Training

```bash
python Code/top3/train_writer.py --config Code/top3/train_qwen15.json --out runs/top3/w15-seed1 --seed 1
python Code/top3/train_writer.py --config Code/top3/train_qwen25coder7.json --out runs/top3/w7-seed1 --seed 1
```

Both learn from the 18 training databases only. A model that was trained on a question never answers it in a measurement.

## The other files

| File | What it does |
|---|---|
| `config.json` | which model writes, which five judge, whose answer comes first, when a question is marked |
| `prompts/` | the exact prompts |
| `failures.py` | why the existing model fails, by type |
| `choose.py` | the choices made on the development questions; `Results/top3/DEVELOPMENT.md` tells the story |
| `figures.py`, `build_slides.py`, `report.py` | the charts, the slides and the tables in the READMEs, from the stored results |
| `label_page.py` | the page on which two people judge 50 questions, and how far they agree (kappa) |
| `longer_replies.py` | did our limit on the length of a reply hurt the existing model? (no: `Results/top3/real_test/longer_replies.json`) |
| `audit_kappa.py` | kappa between the system and a person's earlier labels |
| `real_questions.py` | 153 real questions of BIRD `student_club` |
| `real_sets.py` | more questions that people wrote (BIRD): 1,025 for the training of round 4, 120 to choose with, 196 for a test on four more real databases |
| `round4.py`, `config_round4.json`, `train_qwen25coder7_real.json` | round 4: our writer trained on real questions too. By the rule that was written before (`Results/top3/PLAN.md`) it was left out |
| `Data/top3/second_meaning_notes.json` | notes for the control set `test_second`: the note points to the other meaning, so habit does not help |

Models and exact versions: `Code/configs/models.json`. Tests: `python -m pytest Code/tests/test_top3.py`.
