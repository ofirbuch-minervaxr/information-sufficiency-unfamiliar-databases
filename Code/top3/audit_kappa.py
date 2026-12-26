"""Does the system's mark agree with a person? Uses the 60 questions that a member of the team labelled for the interim.

Usage (from the repository root), after `run.py --set test` and `run.py --set audit`:
  python Code/top3/audit_kappa.py --rater gilad
The person decided alone, before this system existed, whether each question can be answered, has more than one meaning, or
cannot be answered. Here only the 42 questions whose answer is in the database count (14 of them are test questions, so their
marks come from the test run), and of those only the ones that the person also found answerable. Writes Results/top3/audit/agreement.json: totals only, so that the other members of the
team can still label the same questions without knowing the answers.
"""
import argparse
import csv
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import common  # noqa: E402

AUDIT = common.ROOT / "Data" / "audit"


def interval(a, b, rounds=4000):
    """95% interval of the kappa, resampling questions. A few dozen questions give a wide one."""
    rng, found = random.Random(11), []
    for _ in range(rounds):
        pick = [rng.randrange(len(a)) for _ in a]
        found.append(core.cohen([a[k] for k in pick], [b[k] for k in pick]))
    found = sorted(k for k in found if k == k)      # not a number: everybody said the same about everything
    return [round(found[int(0.025 * len(found))], 2), round(found[int(0.975 * len(found))], 2)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rater", default="gilad")
    args = ap.parse_args()
    names = common.read_json(AUDIT / "audit60_map.json")
    with open(AUDIT / f"answers_{args.rater}_audit60.csv", newline="", encoding="utf-8-sig") as f:
        person = {names[r["jid"]]: r["label"] for r in csv.DictReader(f)}
    marks = {r["id"]: r["two_meanings"] for name in ("test", "audit") for r in common.load_jsonl(core.RESULTS / name / "decisions.jsonl")
             if r["id"] in names.values()}
    assert len(marks) == 42, "the test set and the audit set have to run first"
    asked = [q for q in marks if person.get(q) in ("ANSWERABLE", "AMBIGUOUS")]
    a, b = [marks[q] for q in asked], [person[q] == "AMBIGUOUS" for q in asked]
    out = {"decision": "does the question have more than one meaning", "rater": args.rater, "questions": len(asked),
           "left_out_because_the_person_found_them_not_answerable": len(marks) - len(asked),
           "agree": sum(x == y for x, y in zip(a, b)) / len(asked), "kappa": core.cohen(a, b), "interval_95": interval(a, b)}
    common.write_json(core.RESULTS / "audit" / "agreement.json", out)
    print(core.dump(out))


if __name__ == "__main__":
    main()
