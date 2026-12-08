# RE-1: how PRACTIQ builds its data, and what we take from it

- **Source:** `github.com/amazon-science/conversational-ambiguous-unanswerable-text2sql` (paper: PRACTIQ, NAACL 2025), commit `03d8ff1` (2026-01-22).
- **Licence:** CC BY-NC 4.0, code only, no data. We copy none of its files or prompts. We re-implement ideas and cite them.
- **How it was read:** cloned to `D:\re\practiq`, **read, not run**. A sub-agent read the generator scripts; the build agent then checked the statements below against the code. Paths are relative to their `src/`.

## 1. The method in short

Take Spider questions with their gold SQL. Edit the database so that a question becomes ambiguous or unanswerable. An LLM writes the assistant's reply and a follow-up with new SQL. The "answerable" examples are the untouched questions on the untouched databases.

## 2. The eight recipes

| Their category | What the script does (folder) | What we do with it |
|---|---|---|
| Ambiguous SELECT column | Removes the asked column and its look-alikes, adds two synonym columns (`ambiguous/ambiguous_SELECT_column/`) | **Later** (v1.1 "twin column" operator). In v1 the spec writes two readings, and their results must differ |
| Ambiguous WHERE column | Splits a filter column into two aliases (`ambiguous/ambiguous_VALUES_across_columns/`); we saw no check that the two results differ | **Later**, same operator, with that check |
| Ambiguous values within a column | Replaces a value with two near values; an LLM critic reviews them (`ambiguous/ambiguous_VALUES_within_column/`) | **Skip:** our judge sees only 3 rows per table, so such values are mostly invisible |
| Vague filter term | An LLM rewrites the question to be vague; no SQL is run (`ambiguous/vague_filter_term/`) | **Adapt:** vague wording is written into the spec with two executable readings |
| Nonexistent SELECT column | Removes a SELECT column and similar ones (`unanswerable/nonexistent_select_column/`) | **Reuse the idea:** `drop_col`, role SELECT |
| Nonexistent WHERE column | Removes a filter column (`unanswerable/nonexistent_where_column/`) | **Reuse the idea:** `drop_col`, role WHERE |
| Unsupported join | Removes both join columns (`unanswerable/unsupported_joins/`); we saw no check for another join path | **Skip:** we never remove keys |
| Nonexistent filter value | Asks for a value that is not in the data (`unanswerable/nonexistent_value/`) | **Skip:** by our rule E1 a missing record is still ANSWERABLE |

Nothing in it matches our UNDERSPECIFIED: the "description" shown for a column is only example values (`utils.py:476-487`).

## 3. How they check items

1. **SQL runs.** The new follow-up SQL is run on the edited database. Passing means "no exception" (`custom_sql_engine.py:579-589`). We found no place where the original gold SQL is run there to show that it now fails.
2. **LLM critic.** Only in the values-within-column recipe.
3. **LLM classifier filter** (`experiment/amb_unans_classification.py`, applied in `contextualize_and_explain_execution_results.py`). Optional in their `README.md`. Its binary prompt offers only the item's true category or "answerable" (lines 137-156), which is easier than a blind choice.

## 4. Weak points we saw

- `combine_all_data_together.py:97` compares a category string with a pair of strings, so that rename never happens.
- The classifier filter looks results up by (database, first question) (`contextualize_and_explain_execution_results.py:285-296`), so an edited item and its answerable original can share one entry.
- `unanswerable/nonexistent_where_column/nonexistent_where_column_main.py:167-181` appends the same record once per WHERE condition, so all copies remove the last column.
- The answerable examples are not twins of the edited ones (`combine_all_data_together.py:237-246`), so a model may learn "this schema looks edited".

## 5. What changes in our generator

1. **Role tag.** Every removed column carries `removed.role` = SELECT or WHERE (their two "nonexistent column" categories), used in the error analysis (`build_dataset.py`).
2. **Check the failure, not only the success.** After a removal the gold SQL must fail, with SQLite's quoted-string fallback switched off; each paired control must return the same rows as on the full database (`check_dataset.py`).
3. **A blind solver instead of a hinted classifier.** It sees only the reduced description and the question. If its SQL gives the gold result, the item and its pair are dropped (`necessity_check.py`, Step 6).
4. **Look-alike columns.** Their similar-name sweep becomes a validator warning for near-identical column names, next to the same-values warning (`validate_spec.py`).
5. **Stable ids** (`database:question:variant`) join items, predictions and checks, so twins cannot overwrite each other.
6. **One more baseline (B8, Step 16):** a zero-shot prompt in our own words around their eight categories, mapped to our labels: ambiguous categories to AMBIGUOUS; nonexistent column and unsupported join to NOT_PRESENT; nonexistent value and answerable to ANSWERABLE.

## 6. For the "reused / adapted / new" slide

- **Reused:** removing a needed column to make an unanswerable item (also in Know What I Don't Know, ACL Findings 2023); filtering items with a model that tries them again.
- **Adapted:** SELECT / WHERE roles; execution checks; the look-alike sweep; two-reading ambiguity; their suggested follow-up question that avoids the removed column becomes our paired control, a labelled item checked by execution.
- **New here:** UNDERSPECIFIED from removed documentation; paired controls as test items; naming the missing item; training and testing on different domains.
