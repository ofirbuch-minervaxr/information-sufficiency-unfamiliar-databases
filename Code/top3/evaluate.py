"""Compare the existing model with the new system on the same questions. Reads stored files only, needs no graphics card.

Usage (from the repository root):
  python Code/top3/evaluate.py --set test
  python Code/top3/evaluate.py --together student_club,real_test      (two measured sets as one)
Writes Results/top3/<set>/metrics.json and per_question.jsonl (or real_questions.json), and prints the table.

When is a query right? It must return the same rows as the right query, on the real database and on larger reshuffled
copies of it (at least 8 of 10), so that a lucky hit does not count. A copy says nothing when the right query has a tie
there, or gives no rows, zero or NULL: another copy is taken. Extra columns are allowed, and a row that is listed twice is no
mistake. "Simple" numbers use the real database only. "Soft" numbers are strict, but when the right query has several
columns (the hotel and the room), an answer with only one of them counts too.
"""
import argparse
import itertools
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import common  # noqa: E402
import run  # noqa: E402

ENOUGH_COPIES = 0.8


class Checker:
    """Which of a question's right answers does a query give? Remembers what it has checked."""

    def __init__(self, dbs):
        self.dbs, self.copies, self.seen = dbs, core.Copies(), {}

    def hits(self, item, sql):
        """(indices of the meanings it answers under the strict rule, the same with the real database only)."""
        key = (item["id"], sql)
        if key not in self.seen:
            strict, simple = set(), set()
            rows = self.dbs.run(item, sql)[0] if sql else None
            if rows is not None:
                for k, g in enumerate(item["gold"]):
                    if core.is_right(rows, self.dbs.run(item, g["sql"])[0]):
                        simple.add(k)
                        if item.get("db_file") or self.copies.share(item, sql, g["sql"]) >= ENOUGH_COPIES:
                            strict.add(k)
            self.seen[key] = (strict, simple)
        return self.seen[key]

    def soft_hits(self, item, sql):
        """The strict rule, but one column of the right query is enough."""
        found, rows = set(self.hits(item, sql)[0]), self.dbs.run(item, sql)[0] if sql else None
        for k, g in enumerate(item["gold"]):
            gold = self.dbs.run(item, g["sql"])[0]
            if rows is not None and k not in found and len(gold[0]) > 1 and any(
                    core.is_right(rows, [(r[c],) for r in gold])
                    and (item.get("db_file") or self.copies.share(item, sql, g["sql"], c) >= ENOUGH_COPIES) for c in range(len(gold[0]))):
                found.add(k)
        return found


def score(items, shown, checker, rule="strict"):
    """Per question: was the first answer right, how much of what the user may have meant is among the answers."""
    out, right = {}, {"strict": lambda i, q: checker.hits(i, q)[0], "simple": lambda i, q: checker.hits(i, q)[1],
                      "soft": checker.soft_hits}[rule]
    for i in items:
        hits = [right(i, sql) for sql in shown[i["id"]]]
        found = set().union(*hits) if hits else set()
        out[i["id"]] = {"first": bool(hits and hits[0]), "found": len(found) / len(i["gold"]),
                        "all": len(found) == len(i["gold"]), "answers": len(hits)}
    return out


def mean(values):
    values = list(values)
    return 100 * sum(values) / len(values) if values else float("nan")


def summary(items, s):
    kinds = {k: [i["id"] for i in items if i["kind"] == k] for k in sorted({i["kind"] for i in items})}
    out = {"n": {k: len(v) for k, v in kinds.items()}, "answers_shown": round(mean(s[i["id"]]["answers"] for i in items) / 100, 2)}
    for k, ids in kinds.items():
        out[k] = {"first_right": mean(s[i]["first"] for i in ids), "found": mean(s[i]["found"] for i in ids),
                  "all_found": mean(s[i]["all"] for i in ids)}
    every = [i["id"] for i in items]
    out["overall"] = {"first_right": mean(s[i]["first"] for i in every), "found": mean(s[i]["found"] for i in every)}
    return out


def differences(items, old, new, three=None):
    """The new system against the existing model with one answer, and with up to three."""
    return {"first answer, new minus existing": {**changes(items, old, new), "interval_95": bootstrap(items, old, new, "first"),
                                                 **({"interval_95_whole_databases": bootstrap(items, old, new, "first", whole=1)}
                                                    if len({i["db_id"] for i in items}) >= 5 else {})},      # fewer say nothing about others
            "meaning shown, new minus existing one answer": bootstrap(items, old, new, "found"),
            **({"first answer, new minus first of several": bootstrap(items, three, new, "first"),
                "meaning shown, new minus existing several answers": bootstrap(items, three, new, "found")} if three else {}),
            "first answers right by database": by_database(items, old, new),
            **({"meaning shown by database": by_database(items, three, new, "found")} if three else {})}


def against_each(items, scores):
    new = scores["new system"]
    return {name: {"first answer": {**changes(items, s, new), "interval_95": bootstrap(items, s, new, "first")},
                   "meaning shown": bootstrap(items, s, new, "found")}
            for name, s in scores.items() if name not in ("new system", "existing: one answer")}


def together(names, root=core.RESULTS):
    """Several sets of real questions as one: every question counts once. From what is stored for each set, so nothing is measured
    again. A system counts when it answered the questions of every set."""
    stored = [(common.read_json(Path(root) / n / "metrics.json"), common.load_jsonl(Path(root) / n / "per_question.jsonl")) for n in names]
    rows = [r for _, found in stored for r in found]
    items = [{"id": r["id"], "kind": r["kind"], "db_id": r["id"].split(":")[0]} for r in rows]
    everywhere = [k for k, v in rows[0].items() if isinstance(v, dict) and all(k in r for r in rows)]
    scores, several = {name: {r["id"]: r[name] for r in rows} for name in everywhere}, stored[0][0]["several_answers"]
    if len(scores["new system"]) != len(rows):
        raise SystemExit("the same question is in two sets")
    numbers = {name: summary(items, s) for name, s in scores.items()}
    numbers["differences"] = {**differences(items, scores["existing: one answer"], scores["new system"], scores[several]),
                              "new minus each other system": against_each(items, scores)}
    runs = [m["first_query_does_not_run"] for m, _ in stored]
    return {"sets": {n: m["questions"] for n, (m, _) in zip(names, stored)}, "questions": len(items), "databases": len({i["db_id"] for i in items}),
            "right_means": "The same rows as the right query, on the real database (it has no reshuffled copies). Extra columns are allowed, and a "
                           "row that is listed twice is no mistake.", "several_answers": several, "strict": numbers,
            "first_query_does_not_run": {name: sum(r[name] for r in runs) for name in everywhere}}


def flag_scores(items, flags, against=("clear", "settled")):
    """How well a mark for two meanings finds the questions that have two."""
    yes = [i["id"] for i in items if i["kind"] == "two_meanings"]
    no = [i["id"] for i in items if i["kind"] in against]
    tp, fp = sum(flags[i] for i in yes), sum(flags[i] for i in no)
    p, r = tp / (tp + fp) if tp + fp else 0.0, tp / len(yes) if yes else float("nan")
    return {"marked_right": tp, "marked_wrong": fp, "of": len(yes), "clear_questions": len(no), "precision": 100 * p,
            "recall": 100 * r, "f1": 100 * (2 * p * r / (p + r) if p + r else 0.0)}


def bootstrap(items, a, b, field, rounds=2000, whole=2):
    """95% interval of the difference b - a in points, resampling questions. The two versions of one question (with and
    without the note that settles it) are drawn together, because they are not independent. whole=1: whole databases are drawn."""
    groups = {}
    for i in items:
        groups.setdefault(":".join(i["id"].split(":")[:whole]), []).append(float(b[i["id"]][field]) - float(a[i["id"]][field]))
    groups, rng, diffs = list(groups.values()), random.Random(11), []
    for _ in range(rounds):
        pick = [d for _ in groups for d in rng.choice(groups)]
        diffs.append(100 * sum(pick) / len(pick))
    diffs.sort()
    return [round(diffs[int(0.025 * rounds)], 1), round(diffs[int(0.975 * rounds)], 1)]


def by_database(items, a, b, field="first"):
    """First answers right in each database (or how much of what the user may have meant is shown), before and after."""
    out = {}
    for i in items:
        d = out.setdefault(i["db_id"], {"questions": 0, "existing": 0, "new": 0})
        d["questions"] += 1
        d["existing"] += a[i["id"]][field]
        d["new"] += b[i["id"]][field]
    return out


def changes(items, a, b):
    """First answers that became right, and right ones that were lost."""
    ids = [i["id"] for i in items]
    return {"fixed": sum(b[i]["first"] and not a[i]["first"] for i in ids),
            "broken": sum(a[i]["first"] and not b[i]["first"] for i in ids), "questions": len(ids)}


def still_missing(items, new, joined, written):
    """Where the mistakes that are left come from, from the scores of the new system, of all its answers after equal ones were
    joined, and of every query as it was written. A right query is lost in the joining when a wrong one that came before it gives
    the same rows on the small real database."""
    wrong = [i["id"] for i in items if not new[i["id"]]["first"]]
    halves = [i["id"] for i in items if i["kind"] == "two_meanings" and not new[i["id"]]["all"]]
    return {"first answer wrong": {"questions": len(wrong), "a right answer is shown lower": sum(new[q]["found"] > 0 for q in wrong),
                                   "a right answer was cut off after the third": sum(joined[q]["found"] > new[q]["found"] == 0 for q in wrong),
                                   "a right query was lost when equal answers were joined": sum(written[q]["found"] > joined[q]["found"] == 0 for q in wrong),
                                   "nobody wrote a right answer": sum(not written[q]["found"] for q in wrong)},
            "two meanings, not both shown": {"questions": len(halves), "both were written": sum(written[q]["all"] for q in halves),
                                             "nobody wrote both": sum(not written[q]["all"] for q in halves)}}


def shown_by_model(folder, model, prompt, limit=3):
    out = {}
    for r in common.load_jsonl(folder / f"drafts.{model}.{prompt}.jsonl"):
        out[r["id"]] = [d["sql"] for d in run.read_drafts(r["reply"], prompt, "")][:limit]
    return out


def shown_by_system(folder):
    """The answers of the new system, in its own order."""
    answers = {r["id"]: r["answers"] for r in common.load_jsonl(folder / "answers.jsonl")}
    return {r["id"]: [answers[r["id"]][k]["sql"] for k in r["shown"]]
            for r in common.load_jsonl(folder / "decisions.jsonl")}


def drafts_of(folder, items, writers):
    """Every query of these writers, before equal answers are joined."""
    out = {i["id"]: [] for i in items}
    for d in writers:
        replies = {r["id"]: r["reply"] for r in common.load_jsonl(folder / f"drafts.{d['model']}.{d['prompt']}.jsonl")}
        for i in out:
            out[i] += run.read_drafts(replies[i], d["prompt"], d["model"])
    return out


def shown_without_judges(folder, items, dbs, writers):
    """What the user would see with these writers and no judges: the answer that most drafts lead to comes first."""
    drafts, out = drafts_of(folder, items, writers), {}
    for i in items:
        found = core.merge(i, drafts[i["id"]], dbs)[0]
        out[i["id"]] = [a["sql"] for a in sorted(found, key=lambda a: -len(a["sources"]))][:3]
    return out


def shown_by(entry, folder, items, dbs):
    """What the user would see with one entry of "compare" in the config."""
    if entry.get("count_equal_answers"):
        return shown_without_judges(folder, items, dbs, [entry])
    return shown_by_model(folder, entry["model"], entry["prompt"], entry.get("limit", 3))


def fewer_judges(items, answers, votes, checker):
    """How often the first answer is right when the most votes win: each judge by itself, three of them (the average over
    every group of three), and all of them. One answer needs no vote."""
    def right(panel):
        shown = {}
        for i in items:
            found = answers[i["id"]]["answers"]
            ballots = [votes[j][i["id"]] if len(found) > 1 else {"best": 0, "also": []} for j in panel] if found else []
            shown[i["id"]] = [found[k]["sql"] for k in core.rank(core.tally(found, ballots))[:1]]
        return mean(s["first"] for s in score(items, shown, checker).values())
    threes = [right(p) for p in itertools.combinations(votes, 3)]
    return {"alone": {j: right([j]) for j in votes}, "three": sum(threes) / len(threes) if threes else None, "all": right(list(votes))}


def does_not_run(items, shown, dbs):
    """In how many questions there is no first query, or it fails on the real database (an unknown column, for example)."""
    first = {i["id"]: next(iter(shown[i["id"]]), None) for i in items}
    return sum(not first[i["id"]] or dbs.run(i, first[i["id"]])[0] is None for i in items)


def flags_of_interim(split, items):
    """What the interim judge (T1, seed 1) said about the same questions; read from its stored predictions."""
    path = common.ROOT / f"Results/predictions/t1-seed1.{split}.jsonl"
    stored = {r["id"]: r for r in common.load_jsonl(path)} if path.exists() else {}
    return {i["id"]: stored[i["id"]]["scored"] == "AMBIGUOUS" for i in items if i["id"] in stored}


def table(rows, n):
    head = (f"{'':74s}{'first answer right':>20s}{'  user meaning shown':>21s}{'both meanings':>15s}{'answers':>9s}\n"
            f"{'':74s}{'clear   settled   all':>22s}{'clear   two   all':>19s}{'two':>13s}{'shown':>11s}")
    lines = [f"questions: {n}", head]
    for name, s in rows.items():
        g = lambda kind, field: s.get(kind, {}).get(field, float("nan"))  # noqa: E731
        lines.append(f"{name:74s}{g('clear', 'first_right'):7.1f}{g('settled', 'first_right'):9.1f}"
                     f"{g('overall', 'first_right'):7.1f}{g('clear', 'found'):9.1f}{g('two_meanings', 'found'):7.1f}"
                     f"{g('overall', 'found'):7.1f}{g('two_meanings', 'all_found'):12.1f}{s['answers_shown']:11.2f}")
    return "\n".join(lines)


def judges_gain(m):
    """From a metrics.json: the same three writers without and with the five judges: first answers right, fixed, broken, and the interval."""
    bare = [name for name in m["strict"] if name.startswith("no judges")][-1]
    return {"before": m["strict"][bare]["overall"]["first_right"], "after": m["strict"]["new system"]["overall"]["first_right"],
            **m["strict"]["differences"]["new minus each other system"][bare]["first answer"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", default="test", help="val, train120, test, audit, student_club, val_second or test_second")
    ap.add_argument("--config", default=str(HERE / "config.json"))
    ap.add_argument("--out", default=str(core.RESULTS))
    ap.add_argument("--together", help="several measured sets as one, with commas; writes real_questions.json")
    args = ap.parse_args()
    if args.together:
        result = together(args.together.split(","), args.out)
        common.write_json(Path(args.out) / "real_questions.json", result)
        print(table({k: v for k, v in result["strict"].items() if k != "differences"}, result["questions"]))
        return print(core.dump(result["strict"]["differences"]), core.dump(result["first_query_does_not_run"]))
    cfg = common.read_json(args.config)
    folder = Path(args.out) / args.set
    items = core.load_items(args.set)
    checker = Checker(core.Databases())
    base = cfg["existing"]["model"]

    shown = {"existing: one answer": shown_by_model(folder, base, "one_answer", 1)}
    for c in cfg.get("compare", []):
        if (folder / f"drafts.{c['model']}.{c['prompt']}.jsonl").exists():
            shown[c["name"]] = shown_by(c, folder, items, checker.dbs)
    shown["new system"] = shown_by_system(folder)
    writers = run.for_set(cfg, args.set)["drafts"]
    for k in range(2, len(writers) + 1):      # what each part adds: one writer more at a time, before the judges
        name = "no judges, writers: " + " + ".join(f"{d['model']}/{d['prompt']}" for d in writers[:k])
        shown[name] = shown_without_judges(folder, items, checker.dbs, writers[:k])
    answers = {r["id"]: r for r in common.load_jsonl(folder / "answers.jsonl")}
    decisions = {r["id"]: r for r in common.load_jsonl(folder / "decisions.jsonl")}

    result = {"set": args.set, "questions": len(items), "right_means": __doc__.split("When is a query right? ")[1].strip()}
    result["several_answers"] = several = cfg.get("several_answers", "existing: three answers")
    for rule in ("strict", "simple", "soft"):
        scores = {name: score(items, s, checker, rule) for name, s in shown.items()}
        result[rule] = {name: summary(items, s) for name, s in scores.items()}
        pool = {i: [a["sql"] for a in answers[i]["answers"]] for i in answers}
        joined = score(items, pool, checker, rule)
        result[rule]["all candidates (upper limit)"] = summary(items, joined)
        old, new = scores["existing: one answer"], scores["new system"]
        three = scores.get(several)
        result[rule]["differences"] = differences(items, old, new, three)
        if rule == "strict":      # is it the training, the asking again, or the whole system? the new system against each other one
            result[rule]["differences"]["new minus each other system"] = against_each(items, scores)
            drafts = {i: [d["sql"] for d in found] for i, found in drafts_of(folder, items, writers).items()}
            result["still_missing"] = still_missing(items, new, joined, score(items, drafts, checker))
            common.write_jsonl(folder / "per_question.jsonl", [
                {"id": i["id"], "kind": i["kind"], "question": i["question"],
                 **{name: s[i["id"]] for name, s in scores.items()}} for i in items])
        print(f"\n{rule} rule\n" + table({k: v for k, v in result[rule].items() if k != "differences"}, len(items)))
        print(core.dump(result[rule]["differences"]))

    print("\nstill missing", core.dump(result["still_missing"]))
    result["first_query_does_not_run"] = {name: does_not_run(items, s, checker.dbs) for name, s in shown.items()}
    print("\nthe first query does not run", core.dump(result["first_query_does_not_run"]))
    flags = {"new system": {i: d["two_meanings"] for i, d in decisions.items()},
             "judges split 3-2 or wider": {i: core.split_vote(d["counts"]) for i, d in decisions.items()}}
    interim = flags_of_interim(args.set, items)
    if len(interim) == len(items):
        flags["interim judge (T1)"] = interim
    result["two_meanings_mark"] = {name: {"against clear questions": flag_scores(items, f, ("clear",)),
                                          "against clear and settled": flag_scores(items, f)} for name, f in flags.items()}
    print("\nmark for two meanings")
    for name, r in result["two_meanings_mark"].items():
        for against, s in r.items():
            print(f"  {name:26s} {against:27s} precision {s['precision']:5.1f}  recall {s['recall']:5.1f}  F1 {s['f1']:5.1f}"
                  f"   ({s['marked_right']} of {s['of']} found, {s['marked_wrong']} of {s['clear_questions']} marked wrongly)")

    votes = {j: {r["id"]: r for r in common.load_jsonl(folder / f"votes.{j}.jsonl")} for j in cfg["judges"]}
    voted = [i["id"] for i in items if len(answers[i["id"]]["answers"]) > 1]
    says = lambda v: "none is right" if core.says_none(v["reply"]) else v["best"]      # None: the vote cannot be read  # noqa: E731
    asked = [i for i in voted if all(says(votes[j][i]) is not None for j in votes)]
    best = [[says(votes[j][i]) for j in votes] for i in asked]
    more = [[bool(votes[j][i]["also"]) for j in votes] for i in asked]
    result["judges"] = {
        "names": cfg["judges"], "questions_with_one_answer": sum(len(r["answers"]) == 1 for r in answers.values()),
        "questions_voted_on": len(voted), "of_these_every_vote_is_readable": len(asked), "unreadable_votes": {j: sum(says(v) is None for v in votes[j].values()) for j in votes},
        "votes_that_no_answer_is_right": {j: sum(core.says_none(v["reply"]) for v in votes[j].values()) for j in votes},
        "best answer": {"pairs_that_agree": core.pairwise(best), "kappa": core.blind_choice_kappa(best, [len(answers[i]["answers"]) for i in asked]),
                        "fleiss_kappa": core.fleiss(best), "krippendorff_alpha": core.krippendorff([[says(votes[j][i]) for j in votes] for i in voted])},
        "a second answer also fits": {"pairs_that_agree": core.pairwise(more), "fleiss_kappa": core.fleiss(more)},
        "first answer right when only they vote": fewer_judges(items, answers, votes, checker)}
    print("\njudges", core.dump(result["judges"]))
    common.write_json(folder / "metrics.json", result)


if __name__ == "__main__":
    main()
