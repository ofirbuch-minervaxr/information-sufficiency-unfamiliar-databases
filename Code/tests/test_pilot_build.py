"""The moved pilot builder still rebuilds the 288 pilot records from the new locations (build plan, Step 2)."""
import json
import random
from pathlib import Path

import build_dataset

ROOT = Path(__file__).resolve().parents[2]


def test_pilot_rebuild_matches_the_archive():
    rows = []
    for path in sorted((ROOT / "Data" / "raw" / "specs").glob("*.json")):
        spec = json.loads(path.read_text(encoding="utf-8"))
        rng = random.Random(f"7:{spec['db_id']}")
        split = "test" if spec["db_id"] in {"clinic", "restaurant_chain"} else "train"
        rows += build_dataset.build(spec, split, rng)
    archive = [json.loads(line) for line in (ROOT / "Data" / "archive" / "pilot_v0.jsonl").open(encoding="utf-8")]
    assert len(rows) == 288
    assert rows == archive
