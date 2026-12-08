"""The v1 builder and checks on the example spec: variants, labels, twins, determinism (build plan, Step 4)."""
import copy
from pathlib import Path

import pytest

import build_dataset
import check_dataset
import common
import spec_lib
import validate_spec

EXAMPLE = Path(__file__).resolve().parents[1] / "utils" / "example_spec.json"


def build(variants=build_dataset.V10, seed=7):
    spec = spec_lib.load_spec(EXAMPLE)
    return spec, build_dataset.DatabaseBuilder(spec, "train", variants, seed).build()


def failures(spec, rows):
    checker = check_dataset.Checker({spec["db_id"]: spec})
    checker.check(rows)
    return checker.failures


def test_the_example_spec_is_valid():
    errors, _ = validate_spec.validate(spec_lib.load_spec(EXAMPLE), "example_spec", relaxed=True)
    assert errors == []


def test_every_variant_is_built_and_passes_the_checks():
    spec, rows = build(build_dataset.V11)
    assert {r["variant"] for r in rows} == set(build_dataset.V11)
    assert failures(spec, rows) == []


def test_the_checks_catch_a_wrong_label_and_a_missing_twin():
    spec, rows = build()
    broken = copy.deepcopy(rows)
    item = next(r for r in broken if r["variant"] == "drop_doc")
    item["label"], item["reason"] = "ANSWERABLE", None
    assert any(item["id"] in f for f in failures(spec, broken))
    twinless = [r for r in rows if r["variant"] != "pair_drop_col"]
    assert any("ANSWERABLE twin" in f for f in failures(spec, twinless))


def test_the_build_is_deterministic():
    assert build()[1] == build()[1]


def test_a_necessity_drop_takes_its_paired_control_with_it():
    _, rows = build()
    negative = next(r for r in rows if r["variant"] == "drop_col")
    left = build_dataset.apply_drops(rows, [negative["id"]])
    assert len(left) == len(rows) - 2
    assert not [r for r in left if r["pair_id"] == negative["pair_id"]]


def test_a_check_of_another_build_is_refused():
    _, rows = build()
    negatives = [r for r in rows if r["variant"] in common.NEGATIVE_VARIANTS]
    drops = {"splits": "train", "checked": {r["id"]: common.item_hash(r) for r in negatives}, "drop_ids": []}
    assert build_dataset.drop_unnecessary(rows, drops) == rows
    changed = copy.deepcopy(rows)
    next(r for r in changed if r["variant"] == "drop_col")["context"] += "\nNote: something new."
    with pytest.raises(SystemExit):
        build_dataset.drop_unnecessary(changed, drops)


def test_a_note_on_an_ordinary_context_is_about_other_columns():
    spec = spec_lib.load_spec(EXAMPLE)
    keys = spec_lib.key_columns(spec)
    questions = {q["id"]: q for q in spec["questions"]}
    noted = 0
    for seed in range(5):
        for r in build_dataset.DatabaseBuilder(spec, "train", build_dataset.V10, seed).build():
            question = questions.get(r["base_id"].split(":", 1)[1])
            for a in spec["ambiguous"]:
                if question and a["resolving_note"]["text"] in r["context"]:
                    noted += 1
                    assert not (set(a["needs_columns"]) - keys) & set(question["needs_columns"])
    assert noted


def test_targets_name_what_is_missing():
    _, rows = build()
    by_variant = {r["variant"]: r for r in rows}
    assert by_variant["drop_col"]["missing_text"].startswith("nothing shows ")
    assert by_variant["drop_doc"]["missing_text"].startswith("meaning of ")
    assert " | " in by_variant["ambiguous"]["missing_text"]
    assert by_variant["full"]["missing_text"] == ""
    assert by_variant["drop_col"]["removed"]["role"] in ("SELECT", "WHERE")
