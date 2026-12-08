"""Batching, the sub-agent transcript check and the solver scoring of the necessity check."""
import json
from pathlib import Path

import build_dataset
import necessity_check
import spec_lib
import subagent_io

EXAMPLE = Path(__file__).resolve().parents[1] / "utils" / "example_spec.json"


def test_batches_never_hold_two_items_of_one_database():
    items = [{"db_id": f"db{d}", "n": i} for d in range(5) for i in range(7)]
    batches = subagent_io.pack(items, 3, seed=1)
    assert all(len(b) <= 3 and len({x["db_id"] for x in b}) == len(b) for b in batches)
    assert sorted((x["db_id"], x["n"]) for b in batches for x in b) == sorted((x["db_id"], x["n"]) for x in items)
    assert len(batches) == 12  # 35 items, 3 per batch


def test_only_a_read_of_the_item_file_is_accepted(tmp_path):
    item = tmp_path / "batch_01.txt"
    read = ("Read", {"file_path": str(item)})
    assert subagent_io.isolated([read], str(item))
    assert not subagent_io.isolated([], str(item))
    assert not subagent_io.isolated([read, ("Grep", {})], str(item))
    assert not subagent_io.isolated([("Read", {"file_path": str(tmp_path / "other.txt")})], str(item))
    lines = [
        {"type": "assistant", "message": {"model": "m", "content": [{"type": "text", "text": "reading"}]}},
        {"type": "assistant", "message": {"model": "m", "content": [{"type": "tool_use", "name": "Read",
                                                                     "input": {"file_path": str(item)}}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result"}]}},
        {"type": "assistant", "message": {"model": "m", "content": [{"type": "text", "text": "n0001 CANNOT: x"}]}},
    ]
    log = tmp_path / "agent.jsonl"
    log.write_text("\n".join(json.dumps(x) for x in lines), encoding="utf-8")
    calls, reply, models = subagent_io.read_transcript(log)
    assert [c[0] for c in calls] == ["Read"] and reply == "n0001 CANNOT: x" and models == ["m"]


def test_solver_replies_are_parsed():
    reply = "n0001 SQL: SELECT a\nFROM t;\n`n0002` CANNOT: no price column\n**n0003** SQL: SELECT 1\n```"
    out = necessity_check.parse_reply(reply)
    assert out["n0001"] == ("SQL", "SELECT a\nFROM t")
    assert out["n0002"] == ("CANNOT", "no price column")
    assert out["n0003"] == ("SQL", "SELECT 1")


def test_a_query_that_reaches_the_gold_result_counts_as_solving():
    spec = spec_lib.load_spec(EXAMPLE)
    rows = build_dataset.DatabaseBuilder(spec, "train").build()
    questions = {q["id"]: q for q in spec["questions"]}
    full = next(r for r in rows if r["variant"] == "full")
    assert necessity_check.solves(full, spec, questions[full["base_id"].split(":")[1]]["sql"])[0]
    removed = next(r for r in rows if r["variant"] == "drop_col")
    solved, how = necessity_check.solves(removed, spec, questions[removed["base_id"].split(":")[1]]["sql"])
    assert not solved and how.startswith("error")
    for harmful in ("DROP TABLE customers", "ATTACH DATABASE 'x.db' AS x", "PRAGMA table_info(customers)"):
        assert necessity_check.solves(full, spec, harmful)[1].startswith("error")
