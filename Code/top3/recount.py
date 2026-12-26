"""A second count of the main numbers, written separately from evaluate.py.

Usage (from the repository root, no graphics card):
  python Code/top3/recount.py --set test
  python Code/top3/recount.py --set real_val --out Results/top3/rounds/4 --config Code/top3/config_round4.json      (round 4)
It runs the stored queries again, decides in its own way which of them are right, counts, and puts every number beside the one
in metrics.json. Its own way: every column of the right query must be found among the columns of the answer, with the same rows
(evaluate.py compares row by row). Shared with evaluate.py: loading the questions, running a query, and the reshuffled copies.
Ends with an error when a number differs, and lists the questions where the two ways do not agree.
"""
import argparse
import re
import sys
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import common  # noqa: E402


def cell(v, digits):
    if isinstance(v, (int, float)):
        return Decimal(str(v)).quantize(Decimal(1).scaleb(-digits), ROUND_HALF_UP)
    return v.strip() if isinstance(v, str) else v


def table(rows, digits):
    return [tuple(cell(v, digits) for v in row) for row in rows]


def columns_found(answer, right):
    """Is there a column of `answer` for every column of `right`, so that the rows are the same?"""
    if len(answer) != len(right):
        return False
    if not right:
        return True
    have, target = [Counter(c) for c in zip(*answer)], Counter(right)
    fits = [[k for k, c in enumerate(have) if c == Counter(want)] for want in zip(*right)]

    def pick(chosen):
        if len(chosen) == len(fits):
            return Counter(tuple(row[k] for k in chosen) for row in answer) == target
        return any(pick(chosen + [k]) for k in fits[len(chosen)] if k not in chosen)
    return pick([])


def is_right(answer, right):
    if answer is None or right is None:
        return False
    one_decimal = [table(rows, 1) == table(rows, 2) for rows in (answer, right)]
    for digits in (2, 1) if one_decimal[0] != one_decimal[1] else (2,):      # 8.3 is right for 8.33
        a, b = table(answer, digits), table(right, digits)
        if columns_found(a, b) or columns_found(list(dict.fromkeys(a)), list(dict.fromkeys(b))):      # a repeated row is no mistake
            return True
    return False


def meanings_given(item, sql, dbs, copies):
    """The numbers of the meanings that this query answers: right on the database, and on 8 of 10 reshuffled copies."""
    rows, found = dbs.run(item, sql)[0] if sql else None, set()
    for k, gold in enumerate(item["gold"]):
        if is_right(rows, dbs.run(item, gold["sql"])[0]):
            same = [is_right(core.spec_lib.run_select(con, sql)[0], right) for con, right in copies.usable(item, gold["sql"])] if not item.get("db_file") else []
            if not same or 10 * sum(same) >= 8 * len(same):
                found.add(k)
    return found


def queries(reply, limit):
    return [block.split(";")[0].strip() for block in re.findall(r"```(?:sql|sqlite)?\s*\n(.*?)```", reply, re.S | re.I)][:limit]


def count(split, folder, cfg):
    items, dbs, copies = core.load_items(split), core.Databases(), core.Copies()
    read = lambda name: {r["id"]: r for r in common.load_jsonl(folder / name)}  # noqa: E731
    answers, decisions = read("answers.jsonl"), read("decisions.jsonl")
    more = next(c for c in cfg["compare"] if c["name"] == cfg["several_answers"])
    one, several = (read(f"drafts.{more['model']}.{prompt}.jsonl") for prompt in ("one_answer", more["prompt"]))
    shown = {"existing: one answer": {i: queries(r["reply"], 1) for i, r in one.items()},
             cfg["several_answers"]: {i: queries(r["reply"], 3) for i, r in several.items()},
             "new system": {i: [answers[i]["answers"][k]["sql"] for k in d["shown"]] for i, d in decisions.items()}}
    numbers, first = {}, {}
    for name, queries_of in shown.items():
        hits = {i["id"]: [meanings_given(i, q, dbs, copies) for q in queries_of[i["id"]]] for i in items}
        first[name] = {i: bool(h and h[0]) for i, h in hits.items()}
        share = [len(set().union(*hits[i["id"]])) / len(i["gold"]) for i in items]
        two = [s == 1 for s, i in zip(share, items) if i["kind"] == "two_meanings"]
        numbers[name, "first answer right"] = 100 * sum(first[name].values()) / len(items)
        numbers[name, "meaning shown"] = 100 * sum(share) / len(items)
        if two:
            numbers[name, "both meanings shown"] = 100 * sum(two) / len(two)
        numbers[name, "answers"] = sum(map(len, hits.values())) / len(items)
    old, new = first["existing: one answer"], first["new system"]
    numbers["new system", "fixed"] = sum(new[i] and not old[i] for i in new)
    numbers["new system", "broken"] = sum(old[i] and not new[i] for i in new)
    written = [read(f"drafts.{d['model']}.{d['prompt']}.jsonl") for d in cfg["drafts"] if split not in d.get("trained_on", [])]
    numbers["new system", "nobody wrote it"] = sum(
        not new[i["id"]] and not any(meanings_given(i, q, dbs, copies) for w in written for q in queries(w[i["id"]]["reply"], 3)) for i in items)
    for i in items:
        kind = "two meanings found" if i["kind"] == "two_meanings" else "marked by mistake"
        numbers["mark", kind] = numbers.get(("mark", kind), 0) + bool(decisions[i["id"]]["two_meanings"])
    votes = [read(f"votes.{j}.jsonl") for j in cfg["judges"]]
    agree, chance = [], []
    for i, r in answers.items():
        chosen = ["none" if v[i]["none_is_right"] else v[i]["best"] for v in votes] if len(r["answers"]) > 1 else [None]
        if None not in chosen:
            n = len(chosen)
            agree.append(sum(c * (c - 1) for c in Counter(chosen).values()) / (n * (n - 1)))
            chance.append(1 / len(r["answers"]))
    p, e = sum(agree) / len(agree), sum(chance) / len(chance)
    numbers["judges", "pairs that agree"], numbers["judges", "kappa"] = 100 * p, (p - e) / (1 - e)
    return numbers, first


def stored(m, numbers):
    """The same numbers from metrics.json."""
    place = {"first answer right": ("overall", "first_right"), "meaning shown": ("overall", "found"), "both meanings shown": ("two_meanings", "all_found")}
    changes, mark = m["strict"]["differences"]["first answer, new minus existing"], m["two_meanings_mark"]["new system"]["against clear and settled"]
    known = {("new system", "fixed"): changes["fixed"], ("new system", "broken"): changes["broken"], ("mark", "two meanings found"): mark["marked_right"],
             ("new system", "nobody wrote it"): m["still_missing"]["first answer wrong"]["nobody wrote a right answer"],
             ("mark", "marked by mistake"): mark["marked_wrong"], ("judges", "pairs that agree"): 100 * m["judges"]["best answer"]["pairs_that_agree"],
             ("judges", "kappa"): m["judges"]["best answer"]["kappa"]}
    for name, what in numbers:
        if what in place:
            known[name, what] = m["strict"][name][place[what][0]][place[what][1]]
        elif what == "answers":
            known[name, what] = m["strict"][name]["answers_shown"]
    return known


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", default="test")
    ap.add_argument("--out", default=str(core.RESULTS))
    ap.add_argument("--config", default=str(HERE / "config.json"))
    args = ap.parse_args()
    folder, cfg = Path(args.out) / args.set, common.read_json(args.config)
    numbers, first = count(args.set, folder, cfg)
    known, wrong = stored(common.read_json(folder / "metrics.json"), numbers), 0
    for key, value in numbers.items():
        same = abs(value - known[key]) < 0.006
        wrong += not same
        print(f"{key[0]:32s} {key[1]:22s} {value:8.2f} {known[key]:8.2f}  {'same' if same else 'DIFFERENT'}")
    for r in common.load_jsonl(folder / "per_question.jsonl"):
        for name in first:
            if first[name][r["id"]] != r[name]["first"]:
                print("not the same decision:", name, r["id"])
    print(f"{len(numbers) - wrong} of {len(numbers)} numbers are the same as in metrics.json")
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
