import score_predictions


def row(i, label, reason=None):
    return {"id": i, "label": label, "reason": reason}


def pred(i, answerable, other):
    """Probabilities with p(ANSWERABLE) given and `other` the most likely of the rest."""
    rest = 1 - answerable
    probs = {"ANSWERABLE": answerable, "AMBIGUOUS": rest * 0.1, "UNDERSPECIFIED": rest * 0.1, "NOT_PRESENT": rest * 0.1}
    probs[other] = rest * 0.8
    return {"id": i, "probs": probs}


def test_the_threshold_is_tuned_for_macro_f1():
    rows = [row("a", "ANSWERABLE"), row("b", "ANSWERABLE"), row("c", "AMBIGUOUS"),
            row("d", "NOT_ANSWERABLE", "NOT_PRESENT")]
    preds = [pred("a", 0.9, "AMBIGUOUS"), pred("b", 0.8, "AMBIGUOUS"), pred("c", 0.7, "AMBIGUOUS"),
             pred("d", 0.6, "NOT_PRESENT")]
    threshold, score = score_predictions.tune_threshold(rows, preds)
    assert 0.7 < threshold <= 0.8 and score == 1.0
    assert score_predictions.decide(preds[2]["probs"], threshold) == "AMBIGUOUS"


def test_judge_replies_are_mapped_back_and_a_missing_reply_is_invalid():
    jid_map = {"j1": "db:q1:full", "j2": "db:q2:full"}
    text = 'Here:\n```\n{"jid": "j1", "label": "answerable", "reason": null, "missing": ""}\n```\n'
    preds, found = score_predictions.read_replies([text], jid_map)
    assert found == 1
    assert [(p["id"], p["generated"]) for p in preds] == [("db:q1:full", "ANSWERABLE"), ("db:q2:full", "INVALID")]
