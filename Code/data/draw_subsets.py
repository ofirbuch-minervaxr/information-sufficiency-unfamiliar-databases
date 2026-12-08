"""Fixed item subsets: the 150-item test subset (Step 6) and the 60 items humans label (Steps 7 and 8).

Usage (from the repository root):
  python Code/data/draw_subsets.py subset150       Data/processed/subset150.json, proportional by variant
  python Code/data/draw_subsets.py audit60         Data/audit/audit60.json, from the test split
  python Code/data/draw_subsets.py real60          Data/audit/real60.json, from the real set
Within a variant the items are taken from the databases in turn. The human sets give drop_doc and amb_drop_r2 twice
the weight of other variants (the two hardest rulings).
"""
import argparse
import collections
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402

AUDIT = common.ROOT / "Data" / "audit"
BOOSTED = {"drop_doc", "amb_drop_r2"}


def allocate(available, n, weights):
    """How many to take from each stratum: proportional to the weights (Sainte-Lague), at least one each."""
    take = {k: min(1, available[k]) for k in sorted(available)}
    while sum(take.values()) < min(n, sum(available.values())):
        k = max((k for k in take if take[k] < available[k]), key=lambda k: (weights[k] / (take[k] + 0.5), k))
        take[k] += 1
    return take


def sample(rows, n, weights=None, seed=11):
    """Ids of a stratified sample: strata are variants, and databases take turns inside a stratum."""
    rng = random.Random(seed)
    strata = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        strata[r["variant"]][r["db_id"]].append(r["id"])
    available = {v: sum(map(len, dbs.values())) for v, dbs in strata.items()}
    take = allocate(available, n, weights or available)
    used = collections.Counter()
    chosen = []
    for variant in sorted(strata):
        pools = {db: rng.sample(ids, len(ids)) for db, ids in sorted(strata[variant].items())}
        for _ in range(take[variant]):
            db = min((d for d in pools if pools[d]), key=lambda d: (used[d], rng.random()))
            used[db] += 1
            chosen.append(pools[db].pop())
    return sorted(chosen)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["subset150", "audit60", "real60"])
    args = ap.parse_args()
    if args.what == "subset150":
        rows, n, out, weights = common.load_jsonl(common.DATA, "test"), 150, common.SUBSET, None
        source = common.DATA
    else:
        source = common.REAL if args.what == "real60" else common.DATA
        rows = common.load_jsonl(source) if args.what == "real60" else common.load_jsonl(source, "test")
        n, out = 60, AUDIT / f"{args.what}.json"
        weights = {r["variant"]: 2 if r["variant"] in BOOSTED else 1 for r in rows}
    ids = sample(rows, n, weights)
    by_id = {r["id"]: r for r in rows}
    summary = collections.Counter(by_id[i]["variant"] for i in ids)
    common.write_json(out, {"source": common.rel(source), "source_sha256": common.sha256_file(source), "n": len(ids),
                            "by_variant": dict(sorted(summary.items())),
                            "by_database": dict(sorted(collections.Counter(by_id[i]["db_id"] for i in ids).items())),
                            "ids": ids})
    print(f"{len(ids)} items -> {common.rel(out)}: {dict(sorted(summary.items()))}")


if __name__ == "__main__":
    main()
