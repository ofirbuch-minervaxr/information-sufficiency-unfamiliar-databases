"""Choices made on the development questions only: the prompt of the existing model, our writers, the judges, and the mark.

Usage (from the repository root):
  python Code/top3/choose.py --existing                # the best prompt for the existing model, when it may show three answers
  python Code/top3/choose.py --writers                 # which writers: every set of them, before any judge votes
  python Code/top3/choose.py --sets val                # every judge, every panel and every rule for the mark
  python Code/top3/choose.py --sets val,train120 --root Results/top3/rounds/1 --judges qwen3_8     # an earlier round
Reads stored files only. Writes development_existing.json, development_writers.json and development.json. The rules of choice were
written down before the last round was measured: Results/top3/DEVELOPMENT.md.
"""
import argparse
import itertools
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import common  # noqa: E402
import evaluate  # noqa: E402

VOTE_RULES = {"judges split 3-2 or wider": {"judges_who_chose_another": 2}, "any judge disagrees": {"judges_who_chose_another": 1},
              **{f"{k} of 5 judges accept a second answer": {"judges_who_accept_a_second_answer": k} for k in (1, 2, 3, 4)}}
MODEL_RULES = {f"{words} at least {t}": {key: t} for key, words in (
    ("interim_judge_at_least", "interim judge"), ("trained_writer_at_least", "trained writer"),
    ("average_of_both_at_least", "average of both")) for t in (0.3, 0.4, 0.5, 0.6)}
RULES = {**VOTE_RULES, **MODEL_RULES,
         **{f"{a}, or {b}": {**x, **y} for a, x in MODEL_RULES.items() for b, y in VOTE_RULES.items()}}

def existing(root, cfg, split="val"):
    """Fair play: of all ways to ask the existing model for several answers, the main comparison uses the one that shows the
    user's meaning most often on the development questions (on a tie, the one with more right first answers)."""
    items, dbs = core.load_items(split), core.Databases()
    checker, rows = evaluate.Checker(dbs), {}
    for c in cfg["compare"]:
        if c["model"] == cfg["existing"]["model"]:
            shown = evaluate.shown_by(c, core.RESULTS / split, items, dbs)
            s = evaluate.summary(items, evaluate.score(items, shown, checker))
            rows[c["name"]] = {**brief(s), "both_meanings": s["two_meanings"]["all_found"], "answers_shown": s["answers_shown"]}
    several = [c["name"] for c in cfg["compare"] if c["name"] in rows and c.get("limit") != 1]
    best = max(several, key=lambda name: (rows[name]["meaning_shown"], rows[name]["first_right"]))
    for name, r in rows.items():
        print(f"{'->' if name == best else '  '} {name:55s} first {r['first_right']:5.1f}   meaning shown {r['meaning_shown']:5.1f}   "
              f"both {r['both_meanings']:5.1f}   answers {r['answers_shown']:.2f}")
    common.write_json(Path(root) / "development_existing.json", {"set": split, "questions": len(items), "chosen": best, "all": rows})


ALWAYS = ("qwen25coder7", "one_answer")
OPTIONAL = [("qwen25coder7", "meanings"), ("w15", "trained_writer"), ("w7", "trained_writer_notes"),
            ("w7", "trained_writer_notes_two")]


def writers(root, split="val"):
    """The set of writers that shows the user's meaning most often among the first three answers; within 2 points of the
    best one, the set that gives fewer answers."""
    items, dbs = core.load_items(split), core.Databases()
    checker, rows = evaluate.Checker(dbs), []
    for size in range(len(OPTIONAL) + 1):
        for extra in itertools.combinations(OPTIONAL, size):
            use = [{"model": m, "prompt": p} for m, p in (ALWAYS, *extra)]
            shown = evaluate.shown_without_judges(core.RESULTS / split, items, dbs, use)
            s = evaluate.summary(items, evaluate.score(items, shown, checker))
            rows.append({"writers": [f"{d['model']}/{d['prompt']}" for d in use], **brief(s),
                         "both_meanings": s["two_meanings"]["all_found"], "answers_shown": s["answers_shown"]})
    best = max(r["meaning_shown"] for r in rows)
    winner = min((r for r in rows if r["meaning_shown"] > best - 2), key=lambda r: (r["answers_shown"], -r["meaning_shown"]))
    for r in sorted(rows, key=lambda r: -r["meaning_shown"]):
        print(f"{'->' if r is winner else '  '} meaning shown {r['meaning_shown']:5.1f}   both {r['both_meanings']:5.1f}   "
              f"first {r['first_right']:5.1f}   answers {r['answers_shown']:.2f}   {' + '.join(r['writers'])}")
    common.write_json(Path(root) / "development_writers.json", {"set": split, "questions": len(items), "chosen": winner, "all": rows})


def load(split, judges, root=core.RESULTS):
    folder = Path(root) / split
    answers = {r["id"]: r["answers"] for r in common.load_jsonl(folder / "answers.jsonl")}
    votes = {j: {r["id"]: r for r in common.load_jsonl(folder / f"votes.{j}.jsonl")} for j in judges}
    return core.load_items(split), answers, votes


def doubts_of(split, root=core.RESULTS):
    """What our two trained models say; they learned from the databases of train120, so there they have no say.
    The files are the same in every round but the fourth, which has another writer and so its own files."""
    out, own = {}, sorted((Path(root) / split).glob("doubts.*.jsonl"))
    for path in own or sorted((core.RESULTS / split).glob("doubts.*.jsonl")) if split != "train120" else ():
        who = "interim" if path.name == "doubts.interim.jsonl" else "writer"
        for r in common.load_jsonl(path):
            out.setdefault(r["id"], {})[who] = r["doubt"]
    return out


def counts_of(items, answers, votes, panel):
    """Votes per answer for one panel; a question with one answer is a clear vote for it."""
    out = {}
    for i in items:
        found = answers[i["id"]]
        ballots = [votes[j][i["id"]] if len(found) > 1 else {"best": 0, "also": []} for j in panel] if found else []
        out[i["id"]] = core.tally(found, ballots)
    return out


def brief(s):
    return {"first_right": s["overall"]["first_right"], "meaning_shown": s["overall"]["found"],
            **{f"first_right_{k}": s[k]["first_right"] for k in ("clear", "settled", "two_meanings")}}


FIRST = {"draft": "w7.trained_writer_notes:1", "unless_votes": 4}      # rule 8 of DEVELOPMENT.md
FIRST_NAME = "five judges, but the trained model's answer first unless 4 of 5 agree on another"


def measure(items, answers, votes, panel, checker, first=None):
    counts = counts_of(items, answers, votes, panel)
    shown = {i["id"]: [answers[i["id"]][k]["sql"] for k in core.rank(counts[i["id"]], core.who_stays(answers[i["id"]], first))[:3]]
             for i in items}
    return brief(evaluate.summary(items, evaluate.score(items, shown, checker)))


def best_mark(marks):
    """The rule with the highest F1. Two signs together are taken only when they are more than 5 points better than one;
    on a tie the limit nearest to one half wins."""
    def best(names):
        return max(names, key=lambda n: (marks[n]["f1"], -sum(abs(t - 0.5) for t in RULES[n].values() if t < 1)), default=None)
    one, two = best([n for n in marks if len(RULES[n]) == 1]), best([n for n in marks if len(RULES[n]) == 2])
    return two if two and marks[two]["f1"] > marks[one]["f1"] + 5 else one


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sets", default="val")
    ap.add_argument("--existing", action="store_true", help="compare the prompts of the existing model")
    ap.add_argument("--writers", action="store_true", help="compare the sets of writers instead of judges and rules")
    ap.add_argument("--config", default=str(HERE / "config.json"))
    ap.add_argument("--root", default=str(core.RESULTS), help="the folder that holds the sets")
    ap.add_argument("--judges", help="all judges that have voted (default: those of the config)")
    args = ap.parse_args()
    if args.existing:
        return existing(args.root, common.read_json(args.config))
    if args.writers:
        return writers(args.root)
    judges = args.judges.split(",") if args.judges else common.read_json(args.config)["judges"]
    checker, result = evaluate.Checker(core.Databases()), {}
    for split in args.sets.split(","):
        items, answers, votes = load(split, judges, args.root)
        doubts, five = doubts_of(split, args.root), judges[:5]
        print(f"\n== {split}, {len(items)} questions\n{'':62s}first right: clear settled two   all   meaning shown")
        first = {i["id"]: [a["sql"] for a in answers[i["id"]][:3]] for i in items}
        before = evaluate.shown_by_model(core.RESULTS / split, "qwen25coder7", "one_answer", 1)
        rows = {name: brief(evaluate.summary(items, evaluate.score(items, shown, checker))) for name, shown in (
            ("existing model, one answer", before), ("no judges: the answer that most drafts lead to", first))}
        for size in (1, 3, 5):
            for p in itertools.combinations(judges, size):
                rows["+".join(p)] = measure(items, answers, votes, p, checker)
        if len(five) == 5 and any(core.who_stays(a, FIRST) is not None for a in answers.values()):
            alone = {i["id"]: [a["sql"] for a in answers[i["id"]] if FIRST["draft"] in a["sources"]] for i in items}
            rows["the trained model alone, one answer"] = brief(evaluate.summary(items, evaluate.score(items, alone, checker)))
            rows[FIRST_NAME] = measure(items, answers, votes, five, checker, FIRST)
        for name, m in rows.items():
            print(f"{name:82s}{m['first_right_clear']:6.1f}{m['first_right_settled']:7.1f}{m['first_right_two_meanings']:7.1f}"
                  f"{m['first_right']:7.1f}{m['meaning_shown']:12.1f}")
        counts, marks = counts_of(items, answers, votes, five), {}
        known = {who for d in doubts.values() for who in d}
        needs = {"interim_judge_at_least": {"interim"}, "trained_writer_at_least": {"writer"},
                 "average_of_both_at_least": {"interim", "writer"}}
        for name, rule in RULES.items() if len(five) == 5 else ():
            if all(needs.get(sign, set()) <= known for sign in rule):
                flags = {q: core.marked(c, rule, len(five), doubts.get(q)) for q, c in counts.items()}
                marks[name] = evaluate.flag_scores(items, flags)
        chosen = best_mark(marks) if marks else None
        for name, f in marks.items():
            print(f"{'->' if name == chosen else '  '} {name:78s} precision {f['precision']:5.1f}  recall {f['recall']:5.1f}"
                  f"  F1 {f['f1']:5.1f}   ({f['marked_right']} right, {f['marked_wrong']} wrong)")
        result[split] = {"questions": len(items), "judges_and_panels": rows, "marks": marks,
                         "chosen_mark": {"name": chosen, "rule": RULES[chosen]} if chosen else None}
    common.write_json(Path(args.root) / "development.json", result)


if __name__ == "__main__":
    main()
