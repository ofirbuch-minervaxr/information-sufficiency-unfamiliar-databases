"""Round 4: the same system with a writer that also learned from questions that people wrote. PLAN.md fixed its rules before it ran.

Usage (from the repository root), in this order:
  python Code/top3/round4.py reuse val,real_val     # copies what does not depend on the new writer, so that it is not run twice
  python Code/top3/run.py --set val,real_val --config Code/top3/config_round4.json --out Results/top3/rounds/4
  python Code/top3/choose.py --sets val --config Code/top3/config_round4.json --root Results/top3/rounds/4
  python Code/top3/round4.py limit                  # the limit of the mark that choose.py found goes into config_round4.json; then run.py again
  python Code/top3/round4.py rule                   # is the new writer taken? Writes Results/top3/rounds/4/decision.json
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import common  # noqa: E402

FOLDER, CONFIG = core.RESULTS / "rounds" / "4", HERE / "config_round4.json"
SAME = ("drafts.qwen25coder7.one_answer.jsonl", "drafts.qwen25coder7.meanings.jsonl", "drafts.w7.trained_writer_notes.jsonl", "doubts.interim.jsonl")


def reuse(name, source=core.RESULTS, target=FOLDER):
    """The replies of the other models are the same in both systems. Their fingerprints come along, so run.py checks them."""
    old, new = Path(source) / name, Path(target) / name
    new.mkdir(parents=True, exist_ok=True)
    record = new / "made_from.json"
    known, made = common.read_json(old / "made_from.json"), common.read_json(record) if record.exists() else {}
    for f in SAME:
        if (old / f).exists() and f in known and not (new / f).exists():
            shutil.copyfile(old / f, new / f)
            made[f] = known[f]
    common.write_json(record, made)
    return sorted(made)


def take_it(old, new, at_most=2):
    """The rule. `old` and `new`: for each set, how many first answers of the whole system are right."""
    return new["real_val"] > old["real_val"] and new["val"] >= old["val"] - at_most


def first_right(folder):
    m = common.read_json(folder / "metrics.json")
    return round(m["strict"]["new system"]["overall"]["first_right"] * m["questions"] / 100), m["questions"]


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "reuse":
        for name in sys.argv[2].split(","):
            print(name, reuse(name))
    elif what == "limit":
        found = common.read_json(FOLDER / "development.json")["val"]["chosen_mark"]
        common.write_json(CONFIG, {**common.read_json(CONFIG), "mark": found["rule"]})
        print("the mark:", found["name"])
    elif what == "rule":
        old, new = ({s: first_right(root / s) for s in ("val", "real_val")} for root in (core.RESULTS, FOLDER))
        taken = take_it(*({s: right for s, (right, _) in x.items()} for x in (old, new)))
        common.write_json(FOLDER / "decision.json", {"rule": "taken when real_val gets better and val loses at most 2 questions (PLAN.md, round 4)", "taken": taken,
            "first answers right": {s: {"before": old[s][0], "with the new writer": new[s][0], "questions": new[s][1]} for s in old}})
        print((FOLDER / "decision.json").read_text(encoding="utf-8"))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
