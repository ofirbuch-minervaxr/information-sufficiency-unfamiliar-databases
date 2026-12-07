"""Write the reduced SQLite databases that dataset records see: Data/db/<db_id>/<db_variant>.sqlite

Usage:  python Code/data/materialize_db.py [--data Data/processed/suff_v1.jsonl] [--specs Data/raw/specs]
build_dataset.py calls this by itself. The files are rebuilt from the specs at any time and are not committed.
"""
import argparse
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import spec_lib  # noqa: E402


def record_drops(record):
    """(dropped columns, dropped tables) of the database a record sees."""
    removed = record.get("removed") or {}
    if removed.get("type") == "column":
        return frozenset({removed["target"]}), frozenset()
    if removed.get("type") == "table":
        return frozenset(), frozenset({removed["target"]})
    return frozenset(), frozenset()


def db_path(record, root=None):
    root = Path(root) if root else common.ROOT / "Data" / "db"
    return root / record["db_id"] / f"{record['db_variant']}.sqlite"


def materialize(spec_paths, rows, root=None):
    specs = {p.stem: p for p in map(Path, spec_paths)}
    done = set()
    for r in rows:
        key = (r["db_id"], r["db_variant"])
        if key in done:
            continue
        done.add(key)
        path = db_path(r, root)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.unlink(missing_ok=True)
        drop_columns, drop_tables = record_drops(r)
        spec_lib.connect(spec_lib.load_spec(specs[r["db_id"]]), drop_columns, drop_tables, path=str(path)).close()
    return len(done)


def open_readonly(path):
    con = sqlite3.connect(f"file:{Path(path).as_posix()}?mode=ro", uri=True, cached_statements=0)
    spec_lib.harden(con)
    return con


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=str(common.ROOT / "Data" / "processed" / "suff_v1.jsonl"))
    ap.add_argument("--specs", default=str(common.ROOT / "Data" / "raw" / "specs"))
    ap.add_argument("--out", default=str(common.ROOT / "Data" / "db"))
    args = ap.parse_args()
    n = materialize(sorted(Path(args.specs).glob("*.json")), common.load_jsonl(args.data), args.out)
    print(f"{n} databases written under {common.rel(args.out)}")


if __name__ == "__main__":
    main()
