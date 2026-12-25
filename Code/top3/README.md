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

A new question, live (loads the models one after the other, a few minutes):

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
| `audit_kappa.py` | kappa between the system and a person's earlier labels |
| `real_questions.py` | 153 real questions of BIRD `student_club` |
| `Data/top3/second_meaning_notes.json` | notes for the control set `test_second`: the note points to the other meaning, so habit does not help |

Models and exact versions: `Code/configs/models.json`. Tests: `python -m pytest Code/tests/test_top3.py`.
