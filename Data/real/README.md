# Real-database test set: BIRD `student_club`

**Licence of this folder: CC BY-SA 4.0** (because it is built from BIRD data and questions).

## Source
- BIRD-SQL benchmark: Li et al., *Can LLM Already Serve as a Database Interface? A BIg Bench for Large-Scale Database Grounded Text-to-SQLs*, NeurIPS 2023 (Datasets and Benchmarks).
- Database and column descriptions: Hugging Face `target-benchmark/bird-corpus-validation`, folder `validation_database/student_club` (revision `5ec3b6bb52`).
- Human-written questions, SQL and "evidence" sentences: `birdsql/bird_sql_dev_20251106` (revision `3c11fb193e`, CC BY-SA 4.0).

## What we changed
- 25 of the 158 `student_club` questions, chosen at random (fixed seed) from those whose gold SQL runs and returns the same result on our copy (`bird_selection.json`).
- `zip_code` is cut to its first 3 rows and the codes that members use.
- Column docs are the two description fields of the BIRD CSV files, joined (broken bullet characters replaced).
- All evidence sentences are shown to every question as "Business terms", without duplicates. In a context where a
  column is removed, the sentences that name that column are left out too (they quote column names, so they would give
  the removal away). One column description (`member.last_name`) still mentions `first_name`.
- Our builder made the variants (`full`, `drop_col` with its paired control, `blank_plain_doc`), as for the synthetic data.
- `bird_annotations.json`: our phrase for each needed column.
- A solver check dropped the removals that did not matter, each with its paired control (`necessity_drops.json`,
  `Results/experiment_logs/necessity_real/`): `budget.amount` is `spent + remaining`, and an email address can stand in
  for a last name. The set has 90 items.

## `student_club_questions.jsonl` (December 2026)
153 of the 158 `student_club` questions, for the three-answer system (`Code/top3/`), written by `Code/top3/real_questions.py`. Each
question gets the full description of the database, and only its own BIRD hint as a business term. Nothing is removed from the description. Five questions are left out: in four (1318, 1365,
1388, 1389) two or more rows share the first place and the stored query shows one of them, and one (1391) has an empty value as its answer.

## `bird_questions.jsonl` and `bird_descriptions.json` (25 December 2026, for round 4)
1,341 more questions that people wrote, from BIRD, chosen by `Code/top3/real_sets.py` with a fixed seed. No set shares a database with another one.

| Set | Questions | Databases | Used to |
|---|---|---|---|
| `bird_train` | 1,025 | 43 of the 69 BIRD training databases | train our writer |
| `real_val` | 120 | superhero, toxicology, debit_card_specializing (BIRD dev) | choose |
| `real_test` | 196 | california_schools, financial, formula_1, thrombosis_prediction (BIRD dev) | test once |

- Sources, all CC BY-SA 4.0 or as published there without a sign-in: questions `birdsql/bird23-train-filtered` (revision `4068469807`) and `birdsql/bird_sql_dev_20251106`;
  training databases `https://bird-bench.oss-cn-beijing.aliyuncs.com/train.zip` (8.9 GB; only databases up to 150 MB are used); dev databases Hugging Face `target-benchmark/bird-corpus-validation`.
- A question is taken when its stored query runs quickly and has one clear answer: not empty, zero or NULL, no tie at a `LIMIT`, at most 60 rows. For training, the description of the database has at most 3,000 tokens.
- The databases themselves are not in this repository.
- In the sample rows, the first part of every e-mail address and the last digits of every telephone number are replaced (`name@...`, `555-0100`), before any model saw them.

## Limits (state these on the slide)
- A model may have seen BIRD in pre-training.
- The columns explain themselves, so no BIRD question needs a column doc: **there are no UNDERSPECIFIED items.**
- AMBIGUOUS items come only from the team's own questions (template: `our_questions_TEMPLATE.md`).
- Descriptions are about 3,500 tokens, longer than anything in training (up to 2,048).
- Labels are the construction labels until both team members have labelled the 60-item sample.

## Rebuild
Download the two sources above, then:
```
python -I -X utf8 Code/data/real_db_to_spec.py build --db <downloaded student_club folder>
```

## Adding the team's own questions
1. From the filled templates, write `human_questions.json` here: `{"questions": [...], "ambiguous": [...]}`, each entry
   in the format of a synthetic spec (`Code/data/specs/`): `id`, `text`, `sql` or `readings`, `needs_columns`,
   `concepts`, `needs_docs`, and for an ambiguous one a `resolving_note`. Each author checks the SQL of their questions.
2. Build with `--drops ""`. Adding ambiguous questions puts unrelated notes on other contexts, so some existing items
   change, and the builder refuses to apply old drops to changed items.
3. Run the solver check again on the new and changed negatives (the head of `Code/data/necessity_check.py`, with another
   `--name`), build again with the default drops, rerun the evaluations on the real set, and write the new version in
   the build log.
