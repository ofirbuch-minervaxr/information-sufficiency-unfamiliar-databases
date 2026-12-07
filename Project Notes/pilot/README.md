# Database spec format (v1), and where the pilot went

The pilot (v0, 26 Nov 2026) lived in this folder. Its code is now in `Code/`, its specs in `Data/raw/specs/`, its data in `Data/archive/pilot_v0.jsonl`, its results in `PILOT_RESULTS.md` (history).

Pipeline (v1): database specs `Data/raw/specs/<db_id>.json` -> `Code/data/validate_spec.py` (runs every gold SQL) -> `Code/data/build_dataset.py` (controlled removal, label by construction) -> `Code/data/check_dataset.py` -> necessity check by a solver -> frozen splits.

```
python Code/data/validate_spec.py Data/raw/specs/<db_id>.json
```
`Code/utils/example_spec.json` is a complete small example (validate it with `--relaxed`). Copy its structure exactly.

## Spec format v1 (one JSON file per database; `db_id` = file name; no comments in the real file)
```
{ "db_id": "vet_clinic",
  "domain": "veterinary clinic chain",
  "meta": {"domain_group": "healthcare", "author_model": "sonnet", "spec_version": 1},
  "tables": [ {"name": "pets", "description": "One sentence.",
               "columns": [ {"name": "pet_id", "type": "INTEGER", "pk": true, "doc": "One sentence."},
                            {"name": "pet_name", "type": "TEXT", "label": true, "doc": "One sentence."} ],
               "rows": [ [1, "Milo"], ... ]} ],
  "foreign_keys": [ ["visits.pet_id", "pets.pet_id"] ],
  "glossary": [ {"term": "Wellness Plus pet", "definition": "A pet whose plan code is 2."} ],
  "questions": [ {"id": "q01", "text": "...", "sql": "SELECT ...",
                  "needs_columns": ["table.column"],
                  "concepts": {"table.column": "short phrase in the question's own words"},
                  "needs_docs": [ {"column": "table.column", "fact": "what the doc tells the reader"} ],
                  "needs_terms": ["Wellness Plus pet"]} ],
  "ambiguous": [ {"id": "a01", "text": "...",
                  "readings": [ {"gloss": "short phrase", "sql": "...", "columns": ["table.column"]},
                                {"gloss": "short phrase", "sql": "...", "columns": ["table.column"]} ],
                  "needs_columns": ["table.column"],
                  "concepts": {"table.column": "short phrase"},
                  "needs_docs": [],
                  "resolving_note": {"table": "pets", "text": "One sentence that makes reading 1 the default."}} ] }
```

## What a model sees
Table names and one-sentence descriptions, column names, types and docs, foreign keys, the **first 3 rows of each table**, the glossary lines, and one question. Nothing else.

## What the builder removes (why every field matters)
- A **needed column** is removed (values and doc): NOT_PRESENT. The `concepts` phrase for that column is what a good judge should say is missing, so write it in the question's own words (`"doctors.dept": "each doctor's specialty"`).
- The **doc of a column in `needs_docs`** is removed: UNDERSPECIFIED. So `needs_docs` must be complete: every column whose doc a reader really needs (code meanings, units, definitions, time basis).
- The doc of a needed column **not** in `needs_docs` is removed and the question must still be answerable: such a column must be obvious from its name and the first 3 rows.
- About 15% of other docs are blanked at random in every context.
- Ambiguous questions: shown plain (AMBIGUOUS), with their own note (ANSWERABLE), with another question's note (AMBIGUOUS), without a column only reading 2 uses (ANSWERABLE), without a column both readings need (NOT_PRESENT).
- A **display name** (`"label": true`) used only to list or group results is never removed: the id can stand in for it.

## Authoring rules (the validator checks what it can)
1. **Size.** 5 or 6 tables, 3 to 8 columns each, at most 30 columns in total, 10 to 12 rows per table that respect the foreign keys. The whole visible description must stay under 3,900 characters: docs under 15 words, short table descriptions, short text values, short glossary definitions.
2. Every column has a one-sentence `doc`. `"label": true` on the display-name column of an entity table (at most one per table).
3. At least **4 coded or unit-bearing columns** whose meaning cannot be guessed from the name or the first 3 rows (name them `status`, `type`, `kind`, `grade`, not `is_returned`; codes as small integers or short codes; amounts with a currency; durations with a unit). The first 3 rows must not reveal what a code means.
4. **10 to 13 `questions`**, worded the way a business user would ask, with different openings. No words like column, table, schema, database, record. The gold SQLite SQL returns a non-trivial result. No double quotes in SQL (text in single quotes), no `now` or other current-date functions, no ties for the first place in `ORDER BY ... LIMIT`.
5. `needs_columns` lists every column the SQL reads except pure join keys, and each has a `concepts` phrase. At least 7 questions have `needs_docs` (a column in `needs_docs` is also in `needs_columns`).
6. Every needed column is unique: no other column holds the same information (no twins such as `price` and `price_usd`) and it cannot be derived from other visible columns.
7. **Exactly 8 `ambiguous` questions**: ordinary vague wording ("busiest", "recent", "biggest") that **two readings, and only two,** support in this database. Before keeping a question, look at every table for a third thing a business user could mean (a count of members, a date, another amount or score): if there is one, change the question or the data design. Test: with the column that only reading 2 uses deleted, would everyone agree that reading 1 is now the only answer? If not, rewrite it. Wide-open words ("best", "strongest", "most valuable", "most important") rarely pass. **Both readings must be ones a business user could really mean**: if one is far-fetched ("the most recent opening" read as the opening with the latest application; "ended in a yes" read as a plain yes but not a strong yes), a good judge simply answers, so the item is wrong. The noun must not decide it either ("deliveries made" already means successful ones, so it cannot also mean every attempt). Shapes that do: how often against how much money; all of them against only those in one state; the requested amount against the agreed amount. Both readings run and give **different** results. `columns` lists what each reading's SQL reads (without join keys); `needs_columns` is their union. In **at least 5** of the 8, reading 2 uses a column that reading 1 does not (a display name does not count). Aim for most of them to share a non-key column between both readings. A coded column used by a reading goes in `needs_docs`. The `resolving_note` is specific to its own question, so it does not settle any other.
8. **Glossary:** 3 or 4 house terms or proper names with no everyday meaning ("Gold Circle member", "P1 ticket", "Tier-A supplier"), never ordinary vague words. Exactly 3 questions use one each (`needs_terms`, and the question text contains the term); no other question, ambiguous question or note may contain a term. Define each term with visible columns, and do not reveal in a definition a code that another question depends on.
9. Do not copy wording from other specs. English only. Valid JSON (no comments, no trailing commas).

## v0 format (pilot, for reference)
The v0 fields were the same without `meta`, `label`, `concepts`, `glossary`, `needs_terms`, per-reading `columns` and ambiguous `needs_docs`, with 5 ambiguous questions.
