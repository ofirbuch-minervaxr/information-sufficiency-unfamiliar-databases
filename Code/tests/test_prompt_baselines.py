"""The reply readers of the two B8 prompt baselines."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "utils"))
import prompt_baselines  # noqa: E402


def test_vanna_reply_with_a_query_is_answerable():
    for reply in ["SELECT name FROM clients;", "```sql\nselect count(*) from orders\n```",
                  "-- intermediate_sql\nSELECT DISTINCT city FROM clients;",
                  "WITH t AS (SELECT 1) SELECT * FROM t", "Here is the query:\nSELECT 1"]:
        assert prompt_baselines.vanna_label(reply) == "ANSWERABLE", reply


def test_vanna_explanation_is_not_answerable_even_when_it_uses_sql_words():
    for reply in ["I cannot generate this query with the tables shown; no column holds a risk profile.",
                  "It is not possible to select this. No table has it.",
                  "The context is insufficient to generate a SQL query."]:
        assert prompt_baselines.vanna_label(reply) == "NOT_PRESENT", reply


def test_practiq_category_numbers_map_to_our_labels():
    assert prompt_baselines.practiq_label("1") == "ANSWERABLE"
    assert prompt_baselines.practiq_label("5. vague filter") == "AMBIGUOUS"
    assert prompt_baselines.practiq_label("Category 7") == "NOT_PRESENT"
    assert prompt_baselines.practiq_label("9") == "ANSWERABLE"
    assert prompt_baselines.practiq_label("I am not sure.") == "INVALID"
    assert prompt_baselines.practiq_label("in 2026") == "INVALID"


def test_practiq_category_names_count_when_no_number_is_given():
    assert prompt_baselines.practiq_label("ambiguous select column") == "AMBIGUOUS"
    assert prompt_baselines.practiq_label("**Nonexistent where column**") == "NOT_PRESENT"
    assert prompt_baselines.practiq_label("answerable") == "ANSWERABLE"
    assert prompt_baselines.practiq_label("not answerable") == "INVALID"
    prompt = prompt_baselines.load_prompt("b8_practiq.md")
    for number, name in enumerate(prompt_baselines.PRACTIQ_NAMES, 1):
        assert f"\n{number}. {name}" in prompt


def test_licence_notice_is_not_sent_to_the_model():
    text = prompt_baselines.load_prompt("b8_vanna.txt")
    assert text.startswith("You are a SQLite expert.") and "Permission is hereby granted" not in text
    assert "{tables}" in text
