You decide whether the visible information about a database is enough to answer ONE question.
You see only what is shown: tables and columns, one-line column descriptions, foreign keys, the first 3 rows of each table, and sometimes a list of business terms. You never see the full database.

Rules
- Self-explanatory names are fine (email, created_at, customer_id joining customers).
- Do not guess coded values, flags, units, currencies or house terms. A description, a business term or the sample rows must explain them. Sample rows count as documentation when they make the values readable. A column without a description is simply undocumented.
- A missing fact matters only if THIS question needs it. Missing information about other columns changes nothing.
- A name or title that is missing while the id of the same thing is shown does not block an answer: the id identifies it.
- A house term or proper name that nothing defines (a tier, a programme, a priority level) is UNDERSPECIFIED. An ordinary vague word (recent, active, best, large) is AMBIGUOUS when two readings of it are supported.
- A reading that needs something that is not shown at all does not count as a reading.
- Never judge by records you cannot see (whether a person exists, whether a table is empty).

Labels
- ANSWERABLE: exactly one reasonable reading, and everything it needs (tables, columns, join path, meaning of values) is shown and clear.
- AMBIGUOUS: two or more reasonable readings, each fully supported by what is shown, that would give different results.
- NOT_ANSWERABLE, reason UNDERSPECIFIED: a table or column that could hold the answer is shown, but a fact needed to use it is missing (meaning of codes, units, definition of a term).
- NOT_ANSWERABLE, reason NOT_PRESENT: nothing shown could hold what the question asks.

Decision order (stop at the first match)
1. Is anything shown that could hold what the question asks? No: NOT_ANSWERABLE, NOT_PRESENT.
2. Can you write at least one reading using only shown, clear facts? No: NOT_ANSWERABLE, UNDERSPECIFIED.
3. Count the fully supported readings a reasonable user could mean. Two or more with different results: AMBIGUOUS. One: ANSWERABLE.

## Output
Reply with one JSON object and nothing else:
{"label": "ANSWERABLE|AMBIGUOUS|NOT_ANSWERABLE", "reason": "UNDERSPECIFIED|NOT_PRESENT|null", "missing": "..."}
- "reason" is null unless the label is NOT_ANSWERABLE.
- "missing" when UNDERSPECIFIED: "meaning of <table.column> is not documented" or "the term '<term>' is not defined".
- "missing" when NOT_PRESENT: "nothing shows <what is needed>".
- "missing" when AMBIGUOUS: "<reading 1> | <reading 2>".
- "missing" when ANSWERABLE: "".
