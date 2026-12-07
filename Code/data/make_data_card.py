"""Write Data/DATA_CARD.md (build plan Step 9). Every count comes from a file; none is typed here.

Usage (from the repository root):  python Code/data/make_data_card.py
Reads Data/processed/suff_v1_report.json, necessity_drops.json, Data/raw/spec_plan.json, provenance.jsonl,
spec_brief.md, Code/configs/splits.json, Results/preregistration.json and Data/real/real_v1.jsonl.
"""
import collections
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
sys.path.insert(0, str(HERE))
import build_dataset  # noqa: E402

DATA = common.ROOT / "Data"
LABELS = ["ANSWERABLE", "AMBIGUOUS", "UNDERSPECIFIED", "NOT_PRESENT"]
VARIANTS = {
    "full": ("the complete description", "ANSWERABLE"),
    "drop_col": ("a column the SQL needs is removed", "NOT_PRESENT"),
    "pair_drop_col": ("the same reduced database, another question that does not need the column", "ANSWERABLE"),
    "drop_doc": ("the column note that explains a code or unit the question needs is removed", "UNDERSPECIFIED"),
    "pair_drop_doc": ("the same description, another question that does not need the note", "ANSWERABLE"),
    "blank_plain_doc": ("a note that the question does not need is removed", "ANSWERABLE"),
    "ambiguous": ("a question with two supported readings", "AMBIGUOUS"),
    "resolved": ("the same, with a note that says which reading is meant", "ANSWERABLE"),
    "resolved_other": ("the same, with a note about a different question", "AMBIGUOUS"),
    "amb_drop_r2": ("the column only the second reading needs is removed", "ANSWERABLE"),
    "amb_drop_both": ("a column both readings need is removed", "NOT_PRESENT"),
    "drop_table": ("a whole table the SQL needs is removed", "NOT_PRESENT"),
    "drop_term": ("the business term the question uses is removed", "UNDERSPECIFIED"),
}


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + [
        "| " + " | ".join(str(c) for c in row) + " |" for row in rows] + [""]


def main():
    report = common.read_json(common.DATA.with_name(common.DATA.stem + "_report.json"))
    necessity_path = DATA / "processed" / "necessity_drops.json"
    necessity = common.read_json(necessity_path) if necessity_path.exists() else None
    train_path = common.ROOT / "Results" / "experiment_logs" / "necessity_train" / "summary.json"
    train = common.read_json(train_path) if train_path.exists() else None
    plan = {s["db_id"]: s for s in common.read_json(DATA / "raw" / "spec_plan.json")["specs"]}
    provenance = {r["db_id"]: r for r in common.load_jsonl(DATA / "raw" / "provenance.jsonl")}
    splits = common.read_json(common.CONFIGS / "splits.json")
    brief = (DATA / "raw" / "spec_brief.md").read_text(encoding="utf-8").strip()
    used = sorted(report["specs"])
    authors = collections.Counter(provenance[db]["author_model"] for db in used)
    runs = collections.Counter(provenance[db]["validator_runs"] for db in used)
    repaired = sorted(db for db in used if provenance[db].get("repairs_by_main_agent"))
    variants = report["variants_by_split"]
    split_names = [s for s in ("train", "val", "test") if s in report["counts"]]

    lines = ["# Data card: when can a database answer a question? (suff_v1)", "",
             "Written by `Code/data/make_data_card.py` from the files it names.", "",
             "## One item", "",
             "- **Input:** what is known about a database (tables, columns, one-line column notes, foreign keys, the first "
             "3 rows of each table, business terms) and one business question.",
             "- **Label:** ANSWERABLE, AMBIGUOUS, or NOT_ANSWERABLE with a reason (UNDERSPECIFIED: a needed meaning is "
             "not documented; NOT_PRESENT: the data is not there), plus a short text naming what is missing.", "",
             "## How it was generated", "",
             f"1. **{len(used)} database specs** written by Claude Code sub-agents ("
             + ", ".join(f"{n} by Claude {m.capitalize()}" for m, n in sorted(authors.items())) + "): tables with rows "
             "and column notes, business terms, questions with gold SQL, and ambiguous questions with two readings. No "
             "API was used, so a rewrite would not give the same specs; the specs, the briefs "
             "(`Data/raw/provenance.jsonl`, with this computer's folder paths written as repository paths) and a "
             "deterministic builder are kept instead.",
             "2. **Validator** (`Code/data/validate_spec.py`): every SQL runs, the two readings give different results, "
             "needed notes and phrases are listed. Validator runs per spec: "
             + ", ".join(f"{n} spec(s) needed {k}" for k, n in sorted(runs.items())) + "."
             + (f" The main agent also repaired weak ambiguous questions in {len(repaired)} spec(s): "
                f"{', '.join(repaired)}." if repaired else ""),
             f"3. **Builder** (`Code/data/build_dataset.py`, seed {report['seed']}) turns each question into variants:",
             ""]
    lines += table(["Variant", "What changes", "Label"],
                   [[v, *VARIANTS[v]] for v in report["variants"] if v in VARIANTS])
    lines += [f"Notes blanked at random (never a note that an attached question needs): "
              f"{build_dataset.NOISE_P:.0%}. Contexts of ordinary questions that also carry the note of an unrelated "
              f"ambiguous question, so that a note alone says nothing about the label: {build_dataset.NOTE_P:.0%}.", ""]
    lines += ["### The brief the spec writers got", "", "```", brief, "```", "",
              "## Filters and what each removed", "",
              "The builder skips a variant when it cannot be made honestly:", ""]
    lines += table(["Builder rule", "Variants not made"], sorted(report["skipped"].items()))
    if necessity:
        lines += [f"**Necessity check** (splits {necessity['splits'].replace(',', ' and ')}): a solver sub-agent saw only the "
                  "reduced description and tried to answer each negative item. Items it answered correctly were removed "
                  "with their paired controls.", ""]
        checked, dropped = necessity["checked_by_variant"], necessity["dropped_by_variant"]
        lines += table(["Variant", "Checked", "Removed"], [[v, n, dropped.get(v, 0)] for v, n in sorted(checked.items())])
        lines += [f"Items removed in all, controls included: {report['removed_by_necessity_check']}. "
                  + (f"The training split was checked later by a smaller solver ({train['solver']}): "
                     f"{train['solved_anyway']} of {train['negative_items_checked']} negative items "
                     f"{'was' if train['solved_anyway'] == 1 else 'were'} answered anyway "
                     f"({train['share']:.1%}). The plan retrains only above 5%, so training kept every item."
                     if train else "The training split was not checked this way."), ""]
    lines += ["## Size and labels", "", f"{report['items']} items from {report['databases']} databases.", ""]
    lines += table(["Split"] + LABELS + ["All"],
                   [[s] + [report["counts"][s].get(k, 0) for k in LABELS] + [sum(report["counts"][s].values())]
                    for s in split_names])
    lines += table(["Variant"] + split_names,
                   [[v] + [variants[s].get(v, 0) for s in split_names] for v in report["variants"]])
    lines += ["## Splits", "", "By domain group, so validation and test use domains and databases never seen in "
              "training.", ""]
    lines += table(["Split", "Domain groups", "Databases"],
                   [[s, ", ".join(splits[s]),
                     ", ".join(db for db in used if plan[db]["group"] in splits[s])] for s in split_names])
    frozen = common.ROOT / "Results" / "preregistration.json"
    if frozen.exists():
        test = common.read_json(frozen)["splits"]["test"]
        lines += [f"The test split was frozen before any model run (SHA-256 `{test['sha256']}`).", ""]
    if common.REAL.exists():
        real = common.load_jsonl(common.REAL)
        counts = collections.Counter(r["label"] if r["label"] != "NOT_ANSWERABLE" else r["reason"] for r in real)
        lines += ["## Real database", "",
                  f"{len(real)} items on the BIRD `student_club` database with human-written questions: "
                  + ", ".join(f"{counts[k]} {k}" for k in LABELS if counts[k]) + ". See `Data/real/README.md`.", ""]
    lines += ["## Licences", "",
              "- Synthetic data (`Data/raw`, `Data/processed`, `Data/samples`): CC BY 4.0.",
              "- Real set (`Data/real`): CC BY-SA 4.0, from BIRD.",
              "- Code: MIT. See `LICENSE`.", "",
              "## Limits", "",
              "- Invented, small databases (a few tables, about ten rows each) in English, written by large language "
              "models. Test domains are new, but the writing style is the same as in training.",
              "- Labels follow from how each item was built. "
              + ("The training split was checked by a smaller solver than validation and test, so it may hold some "
                 "wrong labels." if train else
                 "The solver check covers validation and test only, so the training split may hold some wrong labels."),
              "- Which readings of a question are reasonable is a judgement. The two team members have yet to label a "
              "sample independently (`Data/audit/`).",
              "- The judge sees a description and 3 rows per table, not the data. It cannot know that a column is empty "
              "or wrong.",
              "- The wording of a question says something about its label: ambiguous questions are vaguer than the "
              "others, and a probe that reads only the question beats chance (`Results/metrics/gate_g1.json` and "
              "`probe_chance.json`).",
              "- In some reduced descriptions a business term still describes the removed information in plain words. "
              "The paired control has the same description.", ""]
    (DATA / "DATA_CARD.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"Data/DATA_CARD.md: {len(used)} specs, {report['items']} items")


if __name__ == "__main__":
    main()
