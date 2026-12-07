"""Necessity check by a solver (build plan section 6.3, check 2).

"The gold SQL fails" does not prove that a question cannot be answered another way. So a solver sub-agent sees only the
reduced description and the question of every negative item, and writes SQL or CANNOT. If its SQL gives the gold result
on the item's database, the removal did not matter and the item (with its paired control) is dropped. For a removed doc
or term one lucky guess is possible, so two separate solvers must both succeed.

Usage (from the repository root; <work> is a folder outside the repository):
  python Code/data/necessity_check.py prepare --round 1 --splits test,val --work <work>
  (one Sonnet sub-agent per <work>/round1/batch_NN.txt; it may only read that file; ids go to a JSON file
   {"batch_01": "<agent id>", ...})
  python Code/data/necessity_check.py score --round 1 --work <work> --agents <work>/agents1.json
  python Code/data/necessity_check.py prepare --round 2 --work <work>        removed docs and terms solved in round 1
  python Code/data/necessity_check.py score --round 2 --work <work> --agents <work>/agents2.json
  python Code/data/necessity_check.py finish
Round files go to Results/experiment_logs/<name>/; finish writes the --out file. For the real set:
  ... --name necessity_real --splits real --data Data/real/real_v1.jsonl --specs Data/real --out Data/real/necessity_drops.json
Run it on a build made without --drops. The --out file keeps a hash of what each solver was shown; the builder refuses
to drop anything if a negative item has changed since. Running it again checks only the new or changed items (give
another --name, so that the earlier round files stay) and adds them to the same --out file.
"""
import argparse
import collections
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import materialize_db  # noqa: E402
import spec_lib  # noqa: E402
import subagent_io  # noqa: E402

NEGATIVE = common.NEGATIVE_VARIANTS
TWO_SOLVERS = ("drop_doc", "drop_term")  # the database is unchanged, so one right guess proves little
HEADER = """You are the solver. Each item below is a database description and a question.
For each item reply with exactly one line:
<jid> SQL: <one SQLite SELECT>      if the question can be answered from what is shown without guessing any code, unit
                                    or term
<jid> CANNOT: <what is missing>     otherwise
Reply with these lines only, one per item, in order.
"""
LINE = re.compile(r"^[\s>*`-]*(n\d{4})\b[\s*`:.)-]*(SQL|CANNOT)\b[\s*`:-]*", re.M)


def negatives(rows, splits):
    return [r for r in rows if r["split"] in splits and r["variant"] in NEGATIVE]


def unchecked(items, out):
    """The items an earlier run of the check has not seen in their present form."""
    done = common.read_json(out).get("checked", {}) if Path(out).exists() else {}
    return [r for r in items if done.get(r["id"]) != common.item_hash(r)]


def batch_text(batch):
    """batch: list of (jid, record)."""
    parts = [HEADER]
    for jid, r in batch:
        parts.append(f"=== ITEM {jid} ===\n{r['context']}\nQuestion: {r['question']}\n")
    return "\n".join(parts)


def parse_reply(text):
    """jid -> ("SQL", query) or ("CANNOT", reason)."""
    marks = list(LINE.finditer(text))
    out = {}
    for i, m in enumerate(marks):
        body = text[m.end():marks[i + 1].start() if i + 1 < len(marks) else len(text)]
        body = body.split("```")[0].strip()
        if m.group(2) == "SQL":
            body = body.split(";")[0].strip().strip("`").strip()
        else:
            body = body.split("\n")[0].strip()
        out[m.group(1)] = (m.group(2), body)
    return out


def gold_results(record, spec):
    """The results that count as answering the question, computed on the full database."""
    item_id = record["base_id"].split(":", 1)[1]
    item = next(x for x in spec["questions"] + spec.get("ambiguous", []) if x["id"] == item_id)
    queries = [r["sql"] for r in item["readings"]] if "readings" in item else [item["sql"]]
    con = spec_lib.connect(spec)
    return [spec_lib.run_sql(con, q)[0] for q in queries]


def solves(record, spec, sql):
    """(did the query give a gold result on the database this item sees, how)."""
    drop_columns, drop_tables = materialize_db.record_drops(record)
    con = spec_lib.connect(spec, drop_columns, drop_tables)
    rows, error = spec_lib.run_select(con, sql)
    if error:
        return False, f"error: {error}"
    for gold in gold_results(record, spec):
        if spec_lib.same_result(rows, gold):
            return True, "same result"
        # extra columns are fine; a lone number could match by chance, so it must be equal on its own
        if (len(gold) >= 2 or any(isinstance(v, str) for v in gold[0])) and spec_lib.contains_result(rows, gold):
            return True, "gold result plus extra columns"
    return False, "different result"


def load_specs(folder):
    return {p.stem: spec_lib.load_spec(p) for p in Path(folder).glob("*.json")}


def logs(args):
    return common.ROOT / "Results" / "experiment_logs" / args.name


def prepare(args):
    round_dir = logs(args) / f"round{args.round}"
    work = Path(args.work).resolve() / f"round{args.round}"
    if common.ROOT.resolve() in work.parents:
        raise SystemExit("--work must be outside the repository, so that a solver sees nothing but its items")
    rows = common.load_jsonl(args.data)
    if args.round == 1:
        items = unchecked(negatives(rows, set(args.splits.split(","))), args.out)
        first_jid = 1
    else:
        first = common.read_json(logs(args) / "round1" / "results.json")
        wanted = {x["id"] for x in first["items"] if x["solved"] and x["variant"] in TWO_SOLVERS}
        items = [r for r in rows if r["id"] in wanted]
        first_jid = 5001
    batches = subagent_io.pack(items, args.size, seed=args.round)
    jid_map, batch_map, n = {}, {}, first_jid
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    for b, batch in enumerate(batches, start=1):
        name = f"batch_{b:02d}"
        pairs = []
        for r in batch:
            jid = f"n{n:04d}"
            n += 1
            jid_map[jid] = r["id"]
            pairs.append((jid, r))
        batch_map[name] = [j for j, _ in pairs]
        (work / f"{name}.txt").write_text(batch_text(pairs), encoding="utf-8", newline="\n")
    common.write_json(round_dir / "map.json", jid_map)
    common.write_json(round_dir / "batches.json", batch_map)
    splits = args.splits if args.round == 1 else common.read_json(logs(args) / "round1" / "meta.json")["splits"]
    common.write_json(round_dir / "meta.json", {"data": common.rel(args.data), "splits": splits, "items": len(items),
                                                "item_sha": {r["id"]: common.item_hash(r) for r in items}})
    print(f"round {args.round}: {len(items)} items in {len(batches)} batches -> {work}")


def score(args):
    round_dir = logs(args) / f"round{args.round}"
    meta = common.read_json(round_dir / "meta.json")
    jid_map = common.read_json(round_dir / "map.json")
    batch_map = common.read_json(round_dir / "batches.json")
    rows = common.load_jsonl(args.data)
    records = {r["id"]: r for r in rows}
    if any(i not in records or common.item_hash(records[i]) != h for i, h in meta["item_sha"].items()):
        raise SystemExit("the checked items changed since prepare")
    specs = load_specs(args.specs)
    agents = common.read_json(args.agents)
    work = Path(args.work).resolve() / f"round{args.round}"  # not stored: no machine paths in the repository
    items, checks, rerun = [], {}, []
    for name, jids in batch_map.items():
        item_file = work / f"{name}.txt"
        if name not in agents:
            rerun.append(name)
            continue
        calls, reply, models = subagent_io.read_transcript(subagent_io.transcript_path(agents[name]))
        verdicts = parse_reply(reply)
        ok = subagent_io.isolated(calls, str(item_file)) and all(j in verdicts for j in jids)
        checks[name] = {"tool_calls": [c[0] for c in calls], "isolated": subagent_io.isolated(calls, str(item_file)),
                        "answered": sum(j in verdicts for j in jids), "items": len(jids), "models": models}
        if not ok:
            rerun.append(name)
            continue
        (round_dir / f"{name}.txt").write_bytes(item_file.read_bytes())
        (round_dir / f"{name}.reply.txt").write_text(reply + "\n", encoding="utf-8", newline="\n")
        for jid in jids:
            record = records[jid_map[jid]]
            kind, body = verdicts[jid]
            solved, how = solves(record, specs[record["db_id"]], body) if kind == "SQL" else (False, "CANNOT")
            items.append({"jid": jid, "id": record["id"], "variant": record["variant"], "verdict": kind, "reply": body,
                          "solved": solved, "how": how})
    common.write_json(round_dir / "results.json", {"items": items, "batches": checks, "rerun": rerun})
    solved = collections.Counter(x["variant"] for x in items if x["solved"])
    print(f"round {args.round}: {len(items)} items scored, solved anyway: {dict(solved)}")
    if rerun:
        print(f"RERUN these batches (missing, used another tool, or incomplete): {', '.join(rerun)}")
        sys.exit(1)


def finish(args):
    first = common.read_json(logs(args) / "round1" / "results.json")
    meta = common.read_json(logs(args) / "round1" / "meta.json")
    if first["rerun"]:
        raise SystemExit(f"round 1 is incomplete: {first['rerun']}")
    second_ids = set()
    needs_second = {x["id"] for x in first["items"] if x["solved"] and x["variant"] in TWO_SOLVERS}
    if needs_second:
        second = common.read_json(logs(args) / "round2" / "results.json")
        if second["rerun"] or needs_second - {x["id"] for x in second["items"]}:
            raise SystemExit("round 2 is incomplete")
        second_ids = {x["id"] for x in second["items"] if x["solved"]}
    drops = [x for x in first["items"] if x["solved"] and (x["variant"] not in TWO_SOLVERS or x["id"] in second_ids)]
    out = Path(args.out)
    previous = common.read_json(out) if out.exists() else {}
    records = {r["id"]: r for r in common.load_jsonl(args.data)}
    new = meta["item_sha"]
    kept = {i: h for i, h in previous.get("checked", {}).items()  # earlier checks of items that are still the same
            if i not in new and i in records and common.item_hash(records[i]) == h}
    checked = {**kept, **new}
    ids = sorted({x["id"] for x in drops} | (set(previous.get("drop_ids", [])) & set(kept)))
    once = sorted((needs_second - second_ids) | (set(previous.get("solved_once_only", [])) & set(kept)))
    summary = {"splits": meta["splits"],
               "checked_by_variant": dict(sorted(collections.Counter(records[i]["variant"] for i in checked).items())),
               "dropped_by_variant": dict(sorted(collections.Counter(records[i]["variant"] for i in ids).items())),
               "solved_once_only": once, "drop_ids": ids, "checked": dict(sorted(checked.items()))}
    common.write_json(out, summary)
    print(f"{len(new)} items checked now, {len(kept)} carried over; {len(ids)} to drop "
          f"({summary['dropped_by_variant']}); written to {common.rel(out)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["prepare", "score", "finish"])
    ap.add_argument("--round", type=int, default=1, choices=[1, 2])
    ap.add_argument("--splits", default="test,val")
    ap.add_argument("--work", help="folder outside the repository for the item files")
    ap.add_argument("--agents", help="JSON: batch name -> sub-agent id")
    ap.add_argument("--size", type=int, default=12)
    ap.add_argument("--data", default=str(common.DATA))
    ap.add_argument("--specs", default=str(common.ROOT / "Data" / "raw" / "specs"))
    ap.add_argument("--name", default="necessity", help="folder for the round files under Results/experiment_logs")
    ap.add_argument("--out", default=str(common.ROOT / "Data" / "processed" / "necessity_drops.json"))
    args = ap.parse_args()
    {"prepare": prepare, "score": score, "finish": finish}[args.command](args)


if __name__ == "__main__":
    main()
