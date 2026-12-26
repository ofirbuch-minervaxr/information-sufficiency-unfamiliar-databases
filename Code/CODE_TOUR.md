# Code tour

Each script in five lines: what it does, why it exists, what goes in, what comes out, and a question the instructor may
ask about it. All commands run from the repository root.

Settings live in `Code/configs/`: `models.json` (model ids and revisions), `lora_qwen15.json` (training settings),
`splits.json` (which database is in which split) and `prompts/`. Tests: `python -m pytest -q Code/tests`.

The order of a full run: specs, build, checks, probes, preregistration, baselines, training, evaluation, report.

The first part below is the system of the final presentation. Everything after it belongs to the interim.

## The closest answer, and up to two more (`Code/top3/`)

Its own page, with all commands: [top3/README.md](top3/README.md).

### `run.py`
- **What:** the whole system on a set of questions: write queries, run them, merge equal results, let five judges vote, decide.
- **Why:** one command, and every step keeps its file, so a stopped run goes on where it was.
- **In:** `config.json` (who writes, who judges, the mark), `prompts/`, the questions and their databases.
- **Out:** `Results/top3/<set>/`: drafts, answers, votes, decisions, and `run_info.json` with date, commit, models and prompts.
- **Asked:** *Do the judges know which answer is the existing model's?* No. They see the answers in shuffled order, without a name.

### `core.py`
- **What:** all rules without a model: run a query, compare two results, count votes, set the mark, compute kappa, make the larger copies.
- **Why:** they are plain functions, so the tests can check them without a graphics card.
- **In:** queries, rows and votes.
- **Out:** answers, an order, a mark, numbers.
- **Asked:** *When is an answer right?* When it returns the rows of the right query, also on at least 8 of 10 larger copies of the
  database with other values.

### `train_writer.py`
- **What:** trains our two writers with LoRA, on questions from the 18 training databases.
- **Why:** the usual model writes one meaning; ours learned to write both when there are two, and to follow the notes.
- **In:** `train_qwen15.json` or `train_qwen25coder7.json`.
- **Out:** the trained parts in `runs/top3/` (not committed) and `Results/top3/writer_training.json`.
- **Asked:** *Could it have learned the test answers?* No. The test databases and their topics are not in the training questions.

### `choose.py`
- **What:** compares writers, judges, marks and prompts on the development questions, and applies the rules of choice.
- **Why:** the rules were written before the numbers, and the test questions were never used to choose.
- **In:** `Results/top3/val/` and `Results/top3/train120/`.
- **Out:** `Results/top3/development*.json`; the story is in `Results/top3/DEVELOPMENT.md`.
- **Asked:** *Why five judges and not one?* Five were decided before. On the development questions the best single judge was as good.

### `real_sets.py` and `round4.py`
- **What:** round 4, which failed. The same writer learned from 1,025 questions that people wrote, too. `real_sets.py` makes the question sets, `round4.py` applies the rule.
- **Why:** on real questions our trained writer alone was weaker than before the training.
- **In:** the public BIRD questions and databases; `config_round4.json`, `train_qwen25coder7_real.json`.
- **Out:** `Data/real/bird_questions.jsonl` and `Results/top3/rounds/4/`.
- **Asked:** *Why is the new writer not in the system?* The rule was written before the training (`Results/top3/PLAN.md`): more right first answers on 120 real
  questions. It got 87, the old one 90.

### `evaluate.py` and `failures.py`
- **What:** the comparison table from the stored files, and the reasons why the existing model fails.
- **Why:** every number on the slides comes from here and can be recalculated without a model.
- **In:** `Results/top3/<set>/`.
- **Out:** `metrics.json`, `per_question.jsonl`, `failures.jsonl`.
- **Asked:** *Is it fair to compare three answers with one?* No. So the existing model may also show up to three, with the prompt that
  suited it best.

### `recount.py`
- **What:** counts the main numbers a second time, and compares them with `metrics.json`.
- **Why:** a mistake in the counting would not show in the results. This program decides in another way which answers are right.
- **In:** `Results/top3/<set>/`.
- **Out:** a list with "same" or "DIFFERENT" beside every number.
- **Asked:** *How do you know the numbers are right?* Two programs, written separately, give the same ones.

### `demo.py`, `label_page.py`, `figures.py`, `build_slides.py`, `report.py`
- **What:** the demo page, the page on which people judge 50 questions, the charts, the slides, and the tables in the READMEs.
- **Why:** all of them read the stored results, so they cannot disagree with each other.
- **In:** `Results/top3/`.
- **Out:** `demo.html`, `Data/audit/top3_<name>.html`, `Visuals/`, `Slides/Final/`.
- **Asked:** *Is the demo staged?* No. It shows every test question with its stored answers, also the ones that went wrong.

## Data (`Code/data/`)

### `spec_briefs.py`
- **What:** writes one brief per database for the sub-agent that invents it, and records who wrote what.
- **Why:** synthetic data needs a trace of the exact prompt and model behind every database.
- **In:** `Data/raw/spec_plan.json`, `Data/raw/spec_brief.md`.
- **Out:** brief files; rows in `Data/raw/provenance.jsonl`.
- **Asked:** *Which model wrote which database?* The provenance file has one row per database with its brief.

### `validate_spec.py`
- **What:** checks one database description (tables, columns, notes, rows, questions with gold SQL).
- **Why:** a wrong spec would give wrong labels to every item built from it.
- **In:** `Data/raw/specs/<db>.json`.
- **Out:** errors and warnings; exit code 1 on an error.
- **Asked:** *Does a passing spec mean the database is realistic?* No. It means it is consistent. Realism is compared with
  a real database in the EDA.

### `build_dataset.py`
- **What:** makes the dataset by controlled removal: remove a column, a note, or one reading of a vague question.
- **Why:** the label then follows from what was removed, and every removal has a control item that stays answerable.
- **In:** the specs, `splits.json`, `Data/processed/necessity_drops.json`.
- **Out:** `Data/processed/suff_v1.jsonl` and `suff_v1_report.json`; the reduced databases in `Data/db/`.
- **Asked:** *Why paired controls?* A model that learns "a shorter description means no" fails the control of the pair.

### `materialize_db.py`
- **What:** writes the reduced SQLite database that each item refers to.
- **Why:** the checks and the panel baseline run SQL on exactly what the item shows.
- **In:** the dataset and the specs.
- **Out:** `Data/db/<db_id>/<variant>.sqlite` (not committed; rebuilt at any time).
- **Asked:** *Does the judge query these files?* No. The judge reads only the text description.

### `check_dataset.py`
- **What:** runs the gold SQL on every item's database and checks splits, pairs, duplicates and token length.
- **Why:** the labels are only as good as these guarantees.
- **In:** the dataset and the specs.
- **Out:** a pass or a list of failures (exit code 1).
- **Asked:** *Can a test database appear in training?* No. The script fails if a database or domain group is in two splits.

### `necessity_check.py`
- **What:** a solver sub-agent sees only the reduced description and tries to answer each "unanswerable" item.
- **Why:** a failing gold SQL does not prove that no other SQL works.
- **In:** the dataset; the solver replies.
- **Out:** the list of items to drop (`necessity_drops.json`) and the round files in `Results/experiment_logs/`.
- **Asked:** *Give an example it caught.* In the real database, a removed total could be computed from two other columns.

### `draw_subsets.py`
- **What:** draws fixed subsets: 150 test items for the Claude reference, 60 items for human labels.
- **Why:** fixed before any model ran, so nobody can pick convenient items later.
- **In:** the dataset and the real set.
- **Out:** `subset150.json`, `Data/audit/audit60.json`, `real60.json`.
- **Asked:** *How are the items chosen?* In proportion to the variants, taking databases in turn.

### `make_label_page.py`
- **What:** builds a self-contained HTML page and a CSV sheet for each human rater.
- **Why:** two people must label alone, without seeing the intended labels.
- **In:** the subsets.
- **Out:** `Data/audit/label_<rater>_<set>.html` and `sheet_<rater>_<set>.csv`.
- **Asked:** *Could a rater see the intended label?* No file given to a rater contains it.

### `real_db_to_spec.py`
- **What:** turns the BIRD `student_club` database and its human-written questions into our item format.
- **Why:** a test on data that none of our generator models wrote.
- **In:** the downloaded BIRD files and our annotations of the needed columns.
- **Out:** `Data/real/student_club.json` and `real_v1.jsonl`.
- **Asked:** *What is different from the synthetic test?* Real column descriptions, real rows and questions by other people.

### `make_fewshot.py`
- **What:** builds the four examples of the few-shot baseline.
- **Why:** one example per label, from a database that is in no split.
- **In:** `Code/utils/example_spec.json`.
- **Out:** `Code/configs/prompts/fewshot4.jsonl`.
- **Asked:** *Can the examples leak test content?* No: their database is not in train, validation or test.

### `make_judge_input.py`
- **What:** writes anonymous item batches for the Claude judges and collects their replies.
- **Why:** the large-model reference without an API, with no way to see labels.
- **In:** the 150-item subset.
- **Out:** batch files and replies in `Results/experiment_logs/<name>/`.
- **Asked:** *What stops the judge from using other files?* Its transcript is accepted only if it read its batch file only.

### `make_samples.py`
- **What:** writes 20 readable example items.
- **Why:** a reader can see the data without opening a large file.
- **In:** the test split.
- **Out:** `Data/samples/`.
- **Asked:** *How were they chosen?* Every variant in turn, a new database each time where possible; no hand-picking.

### `make_data_card.py`
- **What:** writes the data card: how the data was made, sizes, filters, licences, limits.
- **Why:** the course asks for it, and counts typed by hand go stale.
- **In:** the build report, the drop lists, provenance and the preregistration.
- **Out:** `Data/DATA_CARD.md`.
- **Asked:** *How many items did each check remove?* The card has the table, read from the files.

## Evaluation (`Code/evaluation/`)

### `eda.py`
- **What:** answers the eight questions of the course guide on synthetic data, with figures.
- **Why:** to find shortcuts and imbalance before training.
- **In:** the data and specs; later also model results and human labels.
- **Out:** `Results/eda.json`, `eda_notes.md`, `Visuals/result_figures/eda_*.png`.
- **Asked:** *What did the EDA change?* The notes file says, question by question, what we learned and what we did.

### `preregister.py`
- **What:** freezes the test split by its hash and writes the success criteria.
- **Why:** so criteria cannot be chosen after seeing results.
- **In:** the dataset.
- **Out:** `Results/PREREGISTRATION.md` and `preregistration.json`, committed before any model ran.
- **Asked:** *Did the test set change afterwards?* `report.py` compares the hash on every run.

### `probe_baselines.py`
- **What:** simple baselines: one fixed answer, and a linear model that sees only the question, only the description, or
  only the lengths.
- **Why:** if a probe does well, the label can be guessed from a shortcut.
- **In:** the dataset (fitted on train only).
- **Out:** metrics and predictions for B0 and B1; `Results/metrics/gate_g1.json`.
- **Asked:** *Can the task be solved without reading the database?* Partly, from the wording of vague questions; the
  gate failed on this and we report the probe as the floor to beat.

### `probe_chance.py`
- **What:** shuffles each probe's own answers many times and scores them.
- **Why:** macro-F1 rewards any answer in a rare class, so even a blind guesser beats the majority label.
- **In:** the probe predictions.
- **Out:** `Results/metrics/probe_chance.json`.
- **Asked:** *Is the probe's gain real or luck?* Compare it with its shuffles; only the question probe stays clearly above.

### `eval_model.py`
- **What:** runs a local model (plain, few-shot or with our adapter) on one split.
- **Why:** every local method is read the same way: label scoring first, generated text second.
- **In:** a split, a model, a prompt name, optionally an adapter.
- **Out:** `Results/predictions/<name>.<set>.jsonl` and `Results/metrics/<name>.<set>.json`.
- **Asked:** *Why score four fixed continuations?* No model loses points for bad formatting, and it gives probabilities.
  *Why does each end with a comma?* It must end where a token of a real answer ends, or the right label cannot win
  (`common.continuation_ids` checks this for every tokeniser).

### `score_predictions.py`
- **What:** scores that need no GPU: the tuned threshold (B2t), the Claude replies, subsets, the label review list.
- **Why:** to reuse stored predictions instead of running models again.
- **In:** predictions or judge replies.
- **Out:** metrics and predictions files; `Results/label_review.md`.
- **Asked:** *Did fine-tuning only make the model say "no" more often?* B2t shows what a better threshold alone gives, and
  pair accuracy cannot rise from saying "no" more often.

### `metrics.py`
- **What:** all metrics: false-sufficient, over-refusal, pair accuracy, macro-F1, confidence intervals.
- **Why:** one definition for every method.
- **In:** dataset rows and predictions.
- **Out:** a result dictionary (it writes no files itself).
- **Asked:** *Why bootstrap over base questions?* Variants of one question are not independent.

### `prompt_baselines.py`
- **What:** two borrowed prompts: a product's SQL prompt (Vanna) and a PRACTIQ-style category prompt.
- **Why:** to show what existing practice does with the same items.
- **In:** a split.
- **Out:** metrics and predictions for `b8-vanna` and `b8-practiq`.
- **Asked:** *Is the product prompt treated fairly?* It is used as written; it cannot say "ambiguous", so read it on
  false-sufficient and over-refusal.

### `panel_baseline.py`
- **What:** three sampled "engineers" write SQL or decline, and a rule turns their results into a verdict.
- **Why:** our own idea of agreement between several attempts, tested as a baseline.
- **In:** a split and the reduced databases.
- **Out:** metrics for the two voting rules and `Results/metrics/panel_<split>.json`.
- **Asked:** *Is it a fair comparison?* It sees every row, which the judge does not. We say so next to the numbers.

### `pressure_eval.py`
- **What:** a second user turn pushes back on a verdict that was right.
- **Why:** assistants often give in; we measure bad flips and good updates apart.
- **In:** first-turn predictions from `eval_model.py`.
- **Out:** `Results/metrics/pressure_<name>.json`.
- **Asked:** *Why only on right verdicts?* A change of a wrong verdict could be a correction.

### `error_analysis.py`
- **What:** counts where errors fall, samples errors to read, and builds the category table.
- **Why:** numbers say how often, not why.
- **In:** predictions and `Results/error_categories.json`.
- **Out:** `Results/error_analysis.md`, `Results/error_reading/`, sheets for human assignment.
- **Asked:** *Who decided the causes?* The agent proposed them; the sheets in `Data/audit/` let each of us assign causes
  to a sample without seeing the agent's.

### `agreement.py`
- **What:** agreement between the two raters and with the intended labels (Cohen's kappa).
- **Why:** the labels come from a rule, and people must agree that the rule is right.
- **In:** the rater CSV files.
- **Out:** `Results/metrics/agreement_<set>.json` and a list of disagreements to settle.
- **Asked:** *What if agreement is low?* The plan keeps the three-outcome numbers as headline and fixes the weakest rule.

### `report.py`
- **What:** builds every results table and figure and checks the preregistered criteria.
- **Why:** no number is typed by hand.
- **In:** `Results/metrics/`.
- **Out:** `summary.csv`, `summary.md`, `criteria.json`, `Visuals/result_figures/results_*.png`.
- **Asked:** *Which baseline do the criteria compare with?* The best of the three untrained ones on test macro-F1.

### `diagrams.py`
- **What:** draws the visual abstract and the pipeline figure.
- **Why:** required for the repository; readable without the code.
- **In:** the build report, the summary and one real item.
- **Out:** `Visuals/visual_abstract.png`, `Visuals/pipeline.png`.
- **Asked:** *Are the numbers in the drawing current?* They are read from the result files when it is drawn.

## Training (`Code/training/`)

### `train_lora.py`
- **What:** fine-tunes the small model with LoRA, with the loss on the answer tokens only.
- **Why:** the model should learn the verdict, not to repeat database descriptions.
- **In:** the train and validation splits, `lora_qwen15.json`, a seed.
- **Out:** `runs/<name>/` (adapters per epoch, `final`, `train_log.json`); weights are not committed.
- **Asked:** *Why the last epoch and not the best one?* It was fixed in advance, so validation is not used to pick it.

### `tests/gpu_smoke.py`
- **What:** loads the model, answers 8 items, then overfits 32 items with the real training code.
- **Why:** if the code cannot memorize 32 answers, a longer run would be wasted.
- **In:** any data file of the project (default: the pilot records) and the base model.
- **Out:** printed replies, the loss, and whether all 32 answers come back exactly. Needs a GPU, so it is not a unit test.
- **Asked:** *What does a pass prove?* Only that loading, loss, saving and parsing work, not that the model generalizes.

## Shared helpers (`Code/utils/`)

### `common.py`
- **What:** builds the prompt and the target answer, reads replies, loads models and files.
- **Why:** training and evaluation must use the same prompt.
- **In:** dataset rows and configs.
- **Out:** messages, token ids, parsed replies.
- **Asked:** *What does the model write?* One JSON object: label, reason, and the missing thing.

### `spec_lib.py`
- **What:** builds SQLite databases from specs, runs SQL, and renders what a model sees.
- **Why:** one renderer, so removals cannot leak through a second path.
- **In:** a spec and what to remove.
- **Out:** a database, query results, the text description.
- **Asked:** *What exactly does the model see?* Tables, columns, notes, foreign keys, three rows per table and business
  terms. Never the whole data.

### `respond.py`
- **What:** writes the user message and the next action from the verdict.
- **Why:** the code, not the model, words the answer, so the decision cannot drift and the length is bounded.
- **In:** a label and the missing thing.
- **Out:** a short message: answer, clarify, ask for documentation, or abstain.
- **Asked:** *What happens with an unreadable reply?* The user is asked to try again; the metrics count it as wrong.

### `subagent_io.py`
- **What:** splits items into batches for sub-agents and checks what each sub-agent did.
- **Why:** a judge or solver that used other tools could have seen the labels.
- **In:** items and sub-agent transcripts.
- **Out:** accepted replies; transcripts stay outside the repository.
- **Asked:** *What if a sub-agent used another tool?* Its reply is discarded and the batch is run again.

### `plot_style.py`
- **What:** one colour palette and style for all figures.
- **Why:** colour-blind safe, and the same thing keeps the same colour in every figure.
- **In:** nothing.
- **Out:** matplotlib settings; saves to `Visuals/result_figures/`.
- **Asked:** *Why is most of a bar chart grey?* Colour marks our model; the reference baseline is darker grey.

## Demo (`Code/app/`)

### `demo_app.py`
- **What:** a local web page: choose a database, ask a question, see the verdict, push back.
- **Why:** to show the whole system on one screen.
- **In:** the test databases and a trained adapter.
- **Out:** a page on `127.0.0.1:7860`.
- **Asked:** *Why not Gradio?* It cannot load on our computer (a blocked system module), so the page uses the standard
  library.

## Slides (`Code/slides/`)

### `build_deck.py`
- **What:** builds the interim deck as PowerPoint and PDF, on the proposal deck's design.
- **Why:** every number on a slide is read from a result file, so a rerun updates the deck.
- **In:** `Results/`, the data reports, the figures and `Slides/Interim/story.json` (the sentences that read the results).
- **Out:** `Slides/Interim/interim.pptx` and `interim.pdf`.
- **Asked:** *Why two writers?* The build computer has no PowerPoint, so the PDF is printed from HTML by a browser.

### `build_guide.py`
- **What:** writes the Hebrew presenter guide, one part per slide: what to say and likely questions.
- **Why:** the guide and the speaker notes come from one text, with numbers from the same result files as the slides.
- **In:** `Slides/Interim/story.json` and the slide titles.
- **Out:** `Slides/Interim/Presenter-Guide-HE.docx`.
- **Asked:** *What if a number is not measured yet?* The sentence shows "?" and the build lists the missing name.

### `deck_kit.py`
- **What:** a small slide description with a PowerPoint writer and an HTML writer.
- **Why:** one description keeps the two files the same.
- **In:** positions, sizes and text from `build_deck.py`; the proposal theme.
- **Out:** the `.pptx`, and an HTML page that reports any box whose text does not fit.
- **Asked:** *How do you know nothing is cut off?* The page measures every text box and the build prints the ones that overflow.
