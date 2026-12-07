# RE-2: what a working product does when the database cannot answer

- **Sources:** `github.com/vanna-ai/vanna`, tag `v0.7.9`, commit `4da8dea` (2025-04-09), MIT licence. Public Snowflake documentation: [Cortex Analyst REST API](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-analyst/rest-api) and [Verified Query Repository](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-analyst/verified-query-repository), read 2026-12-07.
- **How it was read:** Vanna was cloned to `D:\re\vanna`, **read, not run**. Paths are relative to its `src/vanna/`. The Cortex pages were summarised by a sub-agent; we use ideas only.

## 1. Vanna: how one question becomes SQL

`generate_sql` (`base/base.py:93-165`) collects similar question-SQL pairs, table definitions and documentation, builds one prompt, calls the language model and pulls the SQL out of the reply.

The prompt (`get_sql_prompt`, `base/base.py:569-639`) is: "You are a *dialect* expert...", then `===Tables`, then `===Additional Context`, then six numbered rules. Three of them are about sufficiency:

1. Context sufficient: write the SQL, no explanation.
2. Almost sufficient, but a value in a column is needed: write an "intermediate SQL" that lists the distinct values, marked with a comment.
3. Insufficient: explain why the query cannot be generated.

An intermediate query runs only when `allow_llm_to_see_data=True`. Its result is added to the documentation and the model is asked once more (`base/base.py:139-163`).

## 2. What we found

| Finding | Where |
|---|---|
| There is **no outcome for an ambiguous question**: nothing asks the user which reading they mean, and one reading is chosen silently | `base/base.py:617-625` |
| The "not enough" case has **no structured form**: the reply is free text. The caller has to guess whether it got SQL or an explanation | `base/base.py:165`, `flask/__init__.py:340-355` |
| The web app shows a reply as text when it does not parse as a SELECT. The library call `ask()` has no such check: it passes the explanation to the database and reports that the SQL could not run | `base/base.py:1719-1789` |
| `extract_sql` searches case-insensitively for `WITH ... ;` and `SELECT ... ;`, so an ordinary English sentence can be taken as SQL. Our check of the same pattern on "I cannot generate this query with the tables shown; ..." returns `with the tables shown;` | `base/base.py:199-212` |
| With `auto_train` (on by default in `ask()`), every query that returned rows is stored as an example, right or wrong, and rule 5 tells the model to repeat a stored answer exactly | `base/base.py:623, 1754-1755` |

## 3. Snowflake Cortex Analyst (documentation only)

- A reply holds text, SQL, or **suggestions**. Suggestions (questions it can answer) are returned when the question was ambiguous and no SQL could be generated.
- A SQL reply can carry `confidence.verified_query_used`: which human-verified query it relied on, with who verified it and when.
- No field states what information is missing. A "question category" field exists, but its values are not listed on the page.

## 4. What changes in our project

1. **A baseline row (B8, Step 16):** their prompt, with our database description in the `===Tables` slot. A reply with a SELECT (or an intermediate query) counts as ANSWERABLE; anything else as NOT_ANSWERABLE. It cannot say AMBIGUOUS, and it gives no reason, so we compare it on three outcomes only.
2. **A guard against a false "no data" (later):** before telling a user that a value is missing, look it up, as their intermediate query does.
3. **Two demo ideas:** offer a question that can be answered; mark an answer that rests on written documentation.

## 5. For the "reused / adapted / new" slide

- **Reused:** their prompt, as a baseline (MIT, with attribution).
- **Adapted:** the look-up-before-refusing idea; suggestion of an answerable question (Cortex).
- **New here:** a separate verdict step before any SQL, with four labelled outcomes and the missing item named; measured on paired items.
