# Data card: when can a database answer a question? (suff_v1)

Written by `Code/data/make_data_card.py` from the files it names.

## One item

- **Input:** what is known about a database (tables, columns, one-line column notes, foreign keys, the first 3 rows of each table, business terms) and one business question.
- **Label:** ANSWERABLE, AMBIGUOUS, or NOT_ANSWERABLE with a reason (UNDERSPECIFIED: a needed meaning is not documented; NOT_PRESENT: the data is not there), plus a short text naming what is missing.

## How it was generated

1. **30 database specs** written by Claude Code sub-agents (4 by Claude Haiku, 9 by Claude Opus, 17 by Claude Sonnet): tables with rows and column notes, business terms, questions with gold SQL, and ambiguous questions with two readings. No API was used, so a rewrite would not give the same specs; the specs, the briefs (`Data/raw/provenance.jsonl`, with this computer's folder paths written as repository paths) and a deterministic builder are kept instead.
2. **Validator** (`Code/data/validate_spec.py`): every SQL runs, the two readings give different results, needed notes and phrases are listed. Validator runs per spec: 10 spec(s) needed 1, 12 spec(s) needed 2, 7 spec(s) needed 3, 1 spec(s) needed 5. The main agent also repaired weak ambiguous questions in 14 spec(s): bakery_wholesale, brokerage, credit_union, freight_forwarder, fulfilment_warehouse, leave_payroll, motor_insurance, newspaper_publisher, parcel_courier, recruiting, sports_shop, staff_training, streaming_service, taxi_fleet.
3. **Builder** (`Code/data/build_dataset.py`, seed 7) turns each question into variants:

| Variant | What changes | Label |
|---|---|---|
| amb_drop_both | a column both readings need is removed | NOT_PRESENT |
| amb_drop_r2 | the column only the second reading needs is removed | ANSWERABLE |
| ambiguous | a question with two supported readings | AMBIGUOUS |
| blank_plain_doc | a note that the question does not need is removed | ANSWERABLE |
| drop_col | a column the SQL needs is removed | NOT_PRESENT |
| drop_doc | the column note that explains a code or unit the question needs is removed | UNDERSPECIFIED |
| full | the complete description | ANSWERABLE |
| pair_drop_col | the same reduced database, another question that does not need the column | ANSWERABLE |
| pair_drop_doc | the same description, another question that does not need the note | ANSWERABLE |
| resolved | the same, with a note that says which reading is meant | ANSWERABLE |
| resolved_other | the same, with a note about a different question | AMBIGUOUS |

Notes blanked at random (never a note that an attached question needs): 15%. Contexts of ordinary questions that also carry the note of an unrelated ambiguous question, so that a note alone says nothing about the label: 40%.

### The brief the spec writers got

```
Write one database spec as JSON: `Data/raw/specs/{db_id}.json`.
Domain group: {group}. Business: {business}. `meta` must be {{"domain_group": "{group}", "author_model": "{model}", "spec_version": 1}}.

Read first, from the repository root: `Project Notes/pilot/README.md` (format and authoring rules; follow all of them), `Code/utils/example_spec.json`, and section 6.1 of `Project Notes/11_Build_Plan_EN.md`. Do not open other files in `Data/raw/specs/`, so that your wording and design are your own.

Requirements: 5 to 6 tables, 3 to 8 columns each (at most 30 columns in all), 10 to 12 rows per table that respect the foreign keys; every column has a one-sentence doc; at least 4 coded or unit-bearing columns whose meaning cannot be guessed from the name or the first 3 rows; `label: true` on each display-name column; 3 or 4 glossary terms that are house jargon or proper names, each used by exactly one question; 10 to 13 questions in natural business wording with gold SQLite SQL (no double-quoted identifiers), each with `needs_columns`, a `concepts` phrase for every needed column, a complete `needs_docs` (at least 7 questions have one) and `needs_terms` on 3 questions; exactly 8 ambiguous questions, each with two readings whose SQL returns different results, the `columns` of each reading, and a resolving note; at least 5 of them have a column only reading 2 uses. In each ambiguous question only those two readings may be reasonable in your database: check every table for a third possible meaning, and make sure that with reading 2's column deleted, reading 1 is clearly the only answer (see rule 7 of the README). No two columns may hold the same information, and no needed column may be derivable from other columns.

Validate with (Bash, from the repository root):
PYTHONUTF8=1 python Code/data/validate_spec.py Data/raw/specs/{db_id}.json
Repair until it reports 0 errors; then read each warning and fix the real ones. Edit no other file. Reply with only: the file path, the number of validator runs you needed, and the validator's last output.
```

## Filters and what each removed

The builder skips a variant when it cannot be made honestly:

| Builder rule | Variants not made |
|---|---|
| amb_drop_both: no removable column shared by both readings | 53 |
| amb_drop_r2: no column that only reading 2 needs | 37 |
| blank_plain_doc: every needed column needs its doc or is a key | 93 |

**Necessity check** (splits test and val): a solver sub-agent saw only the reduced description and tried to answer each negative item. Items it answered correctly were removed with their paired controls.

| Variant | Checked | Removed |
|---|---|---|
| amb_drop_both | 73 | 1 |
| drop_col | 148 | 1 |
| drop_doc | 106 | 8 |

Items removed in all, controls included: 19. The training split was checked later by a smaller solver (claude-haiku-5-5): 1 of 494 negative items was answered anyway (0.2%). The plan retrains only above 5%, so training kept every item.

## Size and labels

3018 items from 30 databases.

| Split | ANSWERABLE | AMBIGUOUS | UNDERSPECIFIED | NOT_PRESENT | All |
|---|---|---|---|---|---|
| train | 1057 | 288 | 152 | 342 | 1839 |
| val | 183 | 48 | 26 | 58 | 315 |
| test | 487 | 144 | 72 | 161 | 864 |

| Variant | train | val | test |
|---|---|---|---|
| amb_drop_both | 114 | 19 | 53 |
| amb_drop_r2 | 128 | 24 | 51 |
| ambiguous | 144 | 24 | 72 |
| blank_plain_doc | 177 | 31 | 75 |
| drop_col | 228 | 39 | 108 |
| drop_doc | 152 | 26 | 72 |
| full | 228 | 39 | 109 |
| pair_drop_col | 228 | 39 | 108 |
| pair_drop_doc | 152 | 26 | 72 |
| resolved | 144 | 24 | 72 |
| resolved_other | 144 | 24 | 72 |

## Splits

By domain group, so validation and test use domains and databases never seen in training.

| Split | Domain groups | Databases |
|---|---|---|
| train | healthcare, food_service, transport, education, media_library, retail | bakery_wholesale, bike_share, catering_company, clinic, electronics_store, flights, furniture_retailer, language_school, library_loans, newspaper_publisher, online_courses, pharmacy, restaurant_chain, sports_shop, streaming_service, taxi_fleet, university, veterinary_hospital |
| val | hospitality_property | city_hotels, event_venues, property_management |
| test | finance, logistics, human_resources | brokerage, credit_union, freight_forwarder, fulfilment_warehouse, leave_payroll, motor_insurance, parcel_courier, recruiting, staff_training |

The test split was frozen before any model run (SHA-256 `34057c9d86172e01b50ff46e3ec5524343d38e9a0f64a4cc90d31ad0b1c4a88b`).

## Real database

90 items on the BIRD `student_club` database with human-written questions: 69 ANSWERABLE, 21 NOT_PRESENT. See `Data/real/README.md`.

## Licences

- Synthetic data (`Data/raw`, `Data/processed`, `Data/samples`): CC BY 4.0.
- Real set (`Data/real`): CC BY-SA 4.0, from BIRD.
- Code: MIT. See `LICENSE`.

## Limits

- Invented, small databases (a few tables, about ten rows each) in English, written by large language models. Test domains are new, but the writing style is the same as in training.
- Labels follow from how each item was built. The training split was checked by a smaller solver than validation and test, so it may hold some wrong labels.
- Which readings of a question are reasonable is a judgement. The two team members have yet to label a sample independently (`Data/audit/`).
- The judge sees a description and 3 rows per table, not the data. It cannot know that a column is empty or wrong.
- The wording of a question says something about its label: ambiguous questions are vaguer than the others, and a probe that reads only the question beats chance (`Results/metrics/gate_g1.json` and `probe_chance.json`).
- In some reduced descriptions a business term still describes the removed information in plain words. The paired control has the same description.
