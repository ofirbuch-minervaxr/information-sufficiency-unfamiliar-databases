import math

import metrics


def test_fine_normalises_and_rejects_unknown_values():
    assert metrics.fine("answerable", None) == "ANSWERABLE"
    assert metrics.fine("Not Answerable", "not-present") == "NOT_PRESENT"
    assert metrics.fine("NOT_ANSWERABLE", "maybe") == metrics.INVALID
    assert metrics.fine("UNDERSPECIFIED", None) == metrics.INVALID
    assert metrics.fine(None, None) == metrics.INVALID


def test_always_answerable_baseline():
    gold = ["ANSWERABLE", "AMBIGUOUS", "UNDERSPECIFIED", "NOT_PRESENT"]
    s = metrics.summary(gold, ["ANSWERABLE"] * 4)
    assert s["false_sufficient"] == 1.0 and s["over_refusal"] == 0.0


def test_invalid_is_wrong_in_both_directions():
    s = metrics.summary(["ANSWERABLE", "NOT_PRESENT"], [metrics.INVALID, metrics.INVALID])
    assert s["false_sufficient"] == 1.0 and s["over_refusal"] == 1.0 and s["acc4"] == 0.0


def test_macro_f1_uses_only_classes_that_occur():
    s = metrics.summary(["ANSWERABLE", "NOT_PRESENT"], ["ANSWERABLE", "NOT_PRESENT"])
    assert s["macro3"] == 1.0 and s["macro4"] == 1.0


def _row(i, label, reason=None, pair=None, base=None, variant="full"):
    return {"id": f"d:{i}", "db_id": "d", "base_id": base or f"d:q{i}", "pair_id": pair, "label": label,
            "reason": reason, "variant": variant}


def test_pair_accuracy_needs_both_right():
    rows = [_row(1, "NOT_ANSWERABLE", "NOT_PRESENT", pair="p1"), _row(2, "ANSWERABLE", pair="p1"),
            _row(3, "NOT_ANSWERABLE", "UNDERSPECIFIED", pair="p2"), _row(4, "ANSWERABLE", pair="p2")]
    always_no = {r["id"]: "NOT_PRESENT" for r in rows}
    assert metrics.pair_accuracy(rows, always_no) == (0.0, 2)
    right = {"d:1": "NOT_PRESENT", "d:2": "ANSWERABLE", "d:3": "NOT_PRESENT", "d:4": "ANSWERABLE"}
    assert metrics.pair_accuracy(rows, right) == (1.0, 2)  # 3-outcome level
    assert metrics.pair_accuracy(rows, right, level=lambda x: x)[0] == 0.5


def test_false_sufficient_at_matched_over_refusal():
    is_answerable = [True] * 10 + [False] * 4
    p = [0.9, 0.9, 0.9, 0.9, 0.9, 0.8, 0.8, 0.7, 0.6, 0.1] + [0.95, 0.75, 0.5, 0.05]
    fs, threshold = metrics.fs_at_over_refusal(is_answerable, p, 0.10)
    assert threshold == 0.6 and math.isclose(fs, 2 / 4)
    fs0, _ = metrics.fs_at_over_refusal(is_answerable, p, 0.0)
    assert math.isclose(fs0, 3 / 4)


def test_missing_item_rules():
    under = {"label": "NOT_ANSWERABLE", "reason": "UNDERSPECIFIED", "missing_ref": {"column": "doctors.dept"}}
    assert metrics.missing_match(under, "meaning of doctors.dept is not documented")
    assert not metrics.missing_match(under, "meaning of the department code is unknown")
    assert not metrics.missing_match(under, "meaning of doctors.dept_code")
    absent = {"label": "NOT_ANSWERABLE", "reason": "NOT_PRESENT",
              "missing_ref": {"concept": "each doctor's specialty"}}
    assert metrics.missing_match(absent, "nothing shows the specialty of doctors")
    assert not metrics.missing_match(absent, "nothing shows visit fees")
    amb = {"label": "AMBIGUOUS", "reason": None,
           "missing_ref": {"glosses": ["highest total order amount", "largest number of orders"]}}
    assert metrics.missing_match(amb, "highest total order amount | largest number of orders")
    assert not metrics.missing_match(amb, "highest total order amount")
    assert metrics.missing_match({"label": "ANSWERABLE", "reason": None}, "") is None


def test_evaluate_reports_everything():
    rows = [_row(i, "ANSWERABLE" if i % 2 else "NOT_ANSWERABLE", None if i % 2 else "NOT_PRESENT",
                 pair=f"p{i // 2}", base=f"d:q{i}") for i in range(8)]
    preds = [{"id": r["id"], "scored": metrics.gold_fine(r), "generated": metrics.gold_fine(r), "missing": "",
              "probs": {"ANSWERABLE": 0.9 if r["label"] == "ANSWERABLE" else 0.1}} for r in rows]
    out = metrics.evaluate(rows, preds, n_boot=50)
    assert out["macro3"] == 1.0 and out["pair_accuracy"] == 1.0 and out["pairs"] == 4
    assert out["matched"]["0.05"] == 0.0 and out["valid_json_rate"] == 1.0
    assert out["ci"]["macro3"] == [1.0, 1.0]
