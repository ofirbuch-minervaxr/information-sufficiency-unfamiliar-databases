"""The panel of three (B5): reading an engineer's reply and the two voting rules."""
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
for folder in ("evaluation", "data", "utils"):
    sys.path.insert(0, str(CODE / folder))
import panel_baseline as panel  # noqa: E402


def test_parse_reply_reads_sql_in_the_forms_models_use():
    assert panel.parse_reply("SQL: SELECT name FROM t;") == ("sql", "SELECT name FROM t")
    assert panel.parse_reply("```sql\nSELECT 1\n```") == ("sql", "SELECT 1")
    assert panel.parse_reply("SQL: SELECT a FROM b\n\nThis query lists a.") == ("sql", "SELECT a FROM b")
    assert panel.parse_reply("To do this with our data, SQL: SELECT a FROM b") == ("sql", "SELECT a FROM b")
    cte = "WITH x AS (SELECT 1 AS n) SELECT n FROM x"
    assert panel.parse_reply("SQL: " + cte) == ("sql", cte)
    assert panel.parse_reply("Here it is:\n" + cte) == ("sql", cte)


def test_parse_reply_reads_a_decline():
    assert panel.parse_reply("CANNOT: NOT_PRESENT - salaries") == ("cannot", "NOT_PRESENT", "salaries")
    assert panel.parse_reply("CANNOT: UNDERSPECIFIED - what 'active' means") == (
        "cannot", "UNDERSPECIFIED", "what 'active' means")
    assert panel.parse_reply("I do not know.")[0] == "bad"


def vote(*rows):
    return "result", list(rows)


NO = ("no", "NOT_PRESENT", "salaries")
UNSURE = ("no", "UNDERSPECIFIED", "what 'active' means")


def test_rules_differ_only_where_one_engineer_declines():
    same, other = vote((1,)), vote((2,))
    assert panel.decide([same, same, same], "a")[0] == panel.decide([same, same, same], "b")[0] == "ANSWERABLE"
    assert panel.decide([same, same, NO], "a")[0] == "AMBIGUOUS"
    assert panel.decide([same, same, NO], "b")[0] == "ANSWERABLE"
    assert panel.decide([same, other, same], "a")[0] == panel.decide([same, other, same], "b")[0] == "AMBIGUOUS"
    assert panel.decide([same, NO, NO], "a")[0] == "AMBIGUOUS"
    assert panel.decide([same, NO, NO], "b") == ("NOT_PRESENT", "salaries")
    assert panel.decide([UNSURE, UNSURE, NO], "a") == ("UNDERSPECIFIED", "what 'active' means")


def test_a_missing_column_votes_not_present():
    spec = {"tables": [{"name": "t", "columns": [{"name": "a", "type": "INTEGER"}, {"name": "b", "type": "TEXT"}],
                        "rows": [[1, "x"]]}]}
    con = panel.spec_lib.connect(spec, drop_columns={"t.b"})
    assert panel.vote_of(con, "SQL: SELECT a FROM t") == ("result", [(1,)])
    kind, reason, what = panel.vote_of(con, "SQL: SELECT b FROM t")
    assert (kind, reason) == ("no", "NOT_PRESENT") and "b" in what
    assert panel.vote_of(con, "SQL: DELETE FROM t")[0] == "no"
    assert panel.vote_of(con, "SQL: SELECT a FROM t") == ("result", [(1,)])
