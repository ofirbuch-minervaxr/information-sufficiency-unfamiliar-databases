"""Anonymous judge prompts for a Claude sub-agent (build plan Step 12 and Appendix B).

Usage (from the repository root; <work> is a folder outside the repository):
  python Code/data/make_judge_input.py prepare --name b4-claude-sonnet --work <work>
  (one sub-agent per <work>/<name>/batch_NN.txt; it may only read that file; ids go to {"batch_01": "<agent id>", ...})
  python Code/data/make_judge_input.py collect --name b4-claude-sonnet --work <work> --agents <work>/agents.json
  python Code/evaluation/score_predictions.py replies --name b4-claude-sonnet \
      --map Results/experiment_logs/b4-claude-sonnet/map.json --replies "Results/experiment_logs/b4-claude-sonnet/*.reply.txt"

Each batch holds at most 9 items, never two from one database, in shuffled order with anonymous ids (an item id names
its variant, and so its label). The judge gets the same rules and output format as the local models.
"""
import argparse
import random
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import subagent_io  # noqa: E402

LOGS = common.ROOT / "Results" / "experiment_logs"
FORMAT = """Below are several items, each from a different database. Judge each item on its own.
For each item reply with exactly one line of JSON that also carries the item's jid:
{"jid": "...", "label": "...", "reason": "..." or null, "missing": "..."}
Reply with these lines only, one per item.
"""


def batch_text(batch):
    """batch: list of (jid, record)."""
    parts = [common.system_prompt(), "", FORMAT]
    for jid, r in batch:
        parts.append(f"=== ITEM {jid} ===\n{common.user_message(r)}\n")
    return "\n".join(parts)


def work_dir(args):
    work = Path(args.work).resolve() / args.name
    if common.ROOT.resolve() in work.parents:
        raise SystemExit("--work must be outside the repository, so that a judge sees nothing but its items")
    return work


def prepare(args):
    rows, _ = common.load_set(args.set)
    random.Random(3).shuffle(rows)
    batches = subagent_io.pack(rows, args.size, seed=3)
    work = work_dir(args)
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    jid_map, batch_map, n = {}, {}, 1
    for b, batch in enumerate(batches, start=1):
        name = f"batch_{b:02d}"
        pairs = []
        for r in batch:
            jid = f"j{n:03d}"
            n += 1
            jid_map[jid] = r["id"]
            pairs.append((jid, r))
        batch_map[name] = [j for j, _ in pairs]
        (work / f"{name}.txt").write_text(batch_text(pairs), encoding="utf-8", newline="\n")
    log = LOGS / args.name
    common.write_json(log / "map.json", jid_map)
    common.write_json(log / "batches.json", batch_map)
    print(f"{len(rows)} items in {len(batches)} batches -> {work}")


def collect(args):
    log, work = LOGS / args.name, work_dir(args)
    batch_map = common.read_json(log / "batches.json")
    agents = common.read_json(args.agents)
    checks, rerun = {}, []
    for name, jids in batch_map.items():
        if name not in agents:
            rerun.append(name)
            continue
        item_file = work / f"{name}.txt"
        calls, reply, models = subagent_io.read_transcript(subagent_io.transcript_path(agents[name]))
        answered = {str(o["jid"]) for o in common.json_objects(reply, "jid") if "label" in o}
        isolated = subagent_io.isolated(calls, str(item_file))
        checks[name] = {"tool_calls": [c[0] for c in calls], "isolated": isolated,
                        "answered": len(answered & set(jids)), "items": len(jids), "models": models}
        if not isolated or set(jids) - answered:
            rerun.append(name)
            continue
        (log / f"{name}.txt").write_bytes(item_file.read_bytes())
        (log / f"{name}.reply.txt").write_text(reply + "\n", encoding="utf-8", newline="\n")
    common.write_json(log / "checks.json", {"batches": checks, "rerun": rerun})
    print(f"{len(checks) - len([r for r in rerun if r in checks])} of {len(batch_map)} batches accepted")
    if rerun:
        print(f"RERUN these batches (missing, used another tool, or incomplete): {', '.join(rerun)}")
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["prepare", "collect"])
    ap.add_argument("--name", required=True, help="method name, e.g. b4-claude-sonnet")
    ap.add_argument("--work", required=True, help="folder outside the repository for the item files")
    ap.add_argument("--agents", help="JSON: batch name -> sub-agent id")
    ap.add_argument("--set", default="subset150")
    ap.add_argument("--size", type=int, default=9)
    args = ap.parse_args()
    {"prepare": prepare, "collect": collect}[args.command](args)


if __name__ == "__main__":
    main()
