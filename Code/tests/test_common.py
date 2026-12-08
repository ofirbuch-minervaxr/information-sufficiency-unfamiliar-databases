import json
import re

import pytest

import common
import metrics


def test_parse_takes_the_last_object_with_a_label():
    reply = ('Format: {"label": "ANSWERABLE|AMBIGUOUS|NOT_ANSWERABLE"}\n'
             'Answer: {"label": "NOT_ANSWERABLE", "reason": "NOT_PRESENT", "missing": "nothing shows salaries"}')
    assert common.parse(reply)["label"] == "NOT_ANSWERABLE"


def test_parse_handles_nested_and_broken_text():
    assert common.parse("no json here") is None
    assert common.parse('{"label": "ANSWERABLE", "reason": null') is None
    assert common.parse('x {"a": {"label": "AMBIGUOUS"}} y')["label"] == "AMBIGUOUS"
    assert common.parse('```json\n{"label": "ANSWERABLE", "reason": null, "missing": ""}\n```')["label"] == "ANSWERABLE"


def test_every_training_target_starts_with_its_scored_continuation():
    rows = [("ANSWERABLE", None), ("AMBIGUOUS", None), ("NOT_ANSWERABLE", "UNDERSPECIFIED"),
            ("NOT_ANSWERABLE", "NOT_PRESENT")]
    for label, reason in rows:
        text = common.target({"label": label, "reason": reason, "missing_text": "m"})
        assert text.startswith(common.CONTINUATIONS[metrics.fine(label, reason)])
        assert json.loads(text)["label"] == label


class MergingTokenizer:
    """Like Qwen's, joins a closing quote and a comma into one token."""

    def __call__(self, text, add_special_tokens=False):
        return {"input_ids": re.findall(r'",|\w+|\s|.', text)}


def test_continuations_must_end_at_a_token_boundary(monkeypatch):
    assert set(common.continuation_ids(MergingTokenizer())) == set(metrics.FINE)
    cut = dict(common.CONTINUATIONS, NOT_PRESENT=common.CONTINUATIONS["NOT_PRESENT"].rstrip(","))
    monkeypatch.setattr(common, "CONTINUATIONS", cut)
    with pytest.raises(ValueError, match="NOT_PRESENT"):
        common.continuation_ids(MergingTokenizer())


def test_continuations_fit_the_base_models_tokenizer():
    try:
        tok = common.load_tokenizer("qwen15")
    except OSError:
        pytest.skip("the tokeniser of the base model is not on this computer")
    assert set(common.continuation_ids(tok)) == set(metrics.FINE)


def test_messages_have_an_explicit_system_prompt():
    row = {"context": "Table t", "question": "How many?", "label": "ANSWERABLE", "reason": None, "missing_text": ""}
    msgs = common.messages(row)
    assert msgs[0]["role"] == "system" and "## Output" in msgs[0]["content"]
    assert msgs[1]["content"].endswith("Question: How many?")
    shot = common.messages(row, shots=[row])
    assert [m["role"] for m in shot] == ["system", "user", "assistant", "user"]
    assert common.messages(row, input_mode="question_only")[1]["content"] == "Question: How many?"
    assert "Question:" not in common.messages(row, input_mode="context_only")[1]["content"]
