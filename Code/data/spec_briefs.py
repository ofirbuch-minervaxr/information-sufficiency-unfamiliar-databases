"""Briefs for the spec-writing sub-agents, and their provenance (build plan Step 5, Appendix A).

Usage (from the repository root):
  python Code/data/spec_briefs.py render --out <folder>          one brief file per database in Data/raw/spec_plan.json
  python Code/data/spec_briefs.py record <db_id> --brief <file> --runs N [--author haiku]
      adds one row to Data/raw/provenance.jsonl: author model, date, the exact brief, validator runs, final output
"""
import argparse
import contextlib
import io
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import spec_lib  # noqa: E402
import validate_spec  # noqa: E402

RAW = common.ROOT / "Data" / "raw"
PROVENANCE = RAW / "provenance.jsonl"


def plan():
    return {s["db_id"]: s for s in common.read_json(RAW / "spec_plan.json")["specs"]}


def brief(entry, model=None):
    name = "spec_brief_upgrade.md" if entry.get("upgrade") else "spec_brief.md"
    template = (RAW / name).read_text(encoding="utf-8")
    return template.format(db_id=entry["db_id"], group=entry["group"], business=entry["business"],
                           model=model or entry["model"])


def render(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for db_id, entry in plan().items():
        (out / f"{db_id}.md").write_text(brief(entry, args.author), encoding="utf-8", newline="\n")
    print(f"{len(plan())} briefs -> {out}")


def record(args):
    entry = plan()[args.db_id]
    path = RAW / "specs" / f"{args.db_id}.json"
    spec = spec_lib.load_spec(path)
    errors, warnings = validate_spec.validate(spec, args.db_id)
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        print(f"{common.rel(path)}: {len(errors)} errors, {len(warnings)} warnings")
        for line in errors:
            print("  ERROR  ", line)
        for line in warnings:
            print("  warning", line)
    rows = [r for r in (common.load_jsonl(PROVENANCE) if PROVENANCE.exists() else []) if r["db_id"] != args.db_id]
    rows.append({"db_id": args.db_id, "author_model": spec["meta"]["author_model"], "date": date.today().isoformat(),
                 "upgrade_of_pilot_spec": bool(entry.get("upgrade")),
                 "brief": Path(args.brief).read_text(encoding="utf-8") if args.brief else brief(entry),
                 "validator_runs": args.runs, "repairs_by_main_agent": args.note or "",
                 "sha256": common.sha256_file(path), "validator_output": text.getvalue().strip()})
    common.write_jsonl(PROVENANCE, sorted(rows, key=lambda r: r["db_id"]))
    print(text.getvalue().strip())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["render", "record"])
    ap.add_argument("db_id", nargs="?")
    ap.add_argument("--out", help="folder for the rendered briefs")
    ap.add_argument("--brief", help="the brief file the sub-agent was given")
    ap.add_argument("--runs", type=int, help="validator runs the sub-agent reported")
    ap.add_argument("--author", help="use another author model than the plan's")
    ap.add_argument("--note", help="what the main agent changed after the sub-agent")
    args = ap.parse_args()
    {"render": render, "record": record}[args.command](args)


if __name__ == "__main__":
    main()
