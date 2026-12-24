"""Real questions written by people about a real database: BIRD dev, `student_club` (153 of its 158 questions, CC BY-SA 4.0).

Usage (from the repository root; the two downloads are described in Data/real/README.md):
  python -I -X utf8 Code/top3/real_questions.py --db <student_club folder> --questions <BIRD dev json>
Writes Data/real/student_club_questions.jsonl. Each question gets the description of the database and, as BIRD intends, its
own hint ("evidence") as a business term. The database file is not copied: its folder is read from the SUFF_REAL_DB
setting when the questions run. Five questions are left out, because more than one answer would be right (two events share the
highest attendance, and the stored query shows one of them) or because the stored answer is only NULL.
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
sys.path.insert(0, str(HERE.parent / "data"))
import common  # noqa: E402
import core  # noqa: E402
import real_db_to_spec  # noqa: E402
import spec_lib  # noqa: E402

OUT = common.ROOT / "Data" / "real" / "student_club_questions.jsonl"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", required=True)
    ap.add_argument("--questions", required=True)
    args = ap.parse_args()
    _, original = real_db_to_spec.read_database(args.db)
    description = next(r["context"] for r in common.load_jsonl(common.REAL) if r["variant"] == "full")
    description = description.split("\nBusiness terms:")[0].rstrip()
    out, left_out = [], []
    for q in common.read_json(args.questions):
        if q["db_id"] != "student_club":
            continue
        rows, error = spec_lib.run_select(original, q["SQL"])
        why = error or ("the answer is empty or only NULL" if all(v is None for row in rows for v in row) else
                        "a tie: more than one answer is right" if core.tie_at_the_limit(original, q["SQL"].strip().rstrip(";"), rows) else "")
        if why:
            left_out.append((q["question_id"], why))
            continue
        hint = " ".join(q["evidence"].split()).strip(" ;")
        out.append({"id": f"student_club:{q['question_id']}", "db_id": "student_club", "kind": "clear",
                    "question": q["question"], "context": description + (f"\nBusiness terms:\n  - {hint}" if hint else ""),
                    "gold": [{"meaning": "", "sql": q["SQL"]}], "drop_columns": [], "difficulty": q["difficulty"]})
    common.write_jsonl(OUT, out)
    print(f"{len(out)} questions -> {common.rel(OUT)}; left out: {left_out}")


if __name__ == "__main__":
    main()
