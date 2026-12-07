"""Judge and solver sub-agents (Claude Code Agent tool): batching items and reading what a sub-agent did.

A sub-agent gets its items from one file and may use no other tool. Its transcript is accepted only when every tool
call was a Read of that file; then the text it wrote afterwards is the reply. Transcripts stay outside the repository
(they hold session details); the item files, the replies and the result of this check are kept.
"""
import json
import os
import random
from pathlib import Path


def pack(items, size, seed=0, key=lambda r: r["db_id"]):
    """Batches of at most `size` items, never two with the same key (database) in one batch; order is shuffled."""
    rng = random.Random(seed)
    groups = {}
    for item in items:
        groups.setdefault(key(item), []).append(item)
    for group in groups.values():
        rng.shuffle(group)
    batches = []
    while any(groups.values()):
        # take one item from each of the fullest groups, so that no database is left over for many small batches
        order = sorted((k for k in groups if groups[k]), key=lambda k: (-len(groups[k]), rng.random()))
        batch = [groups[k].pop() for k in order[:size]]
        rng.shuffle(batch)
        batches.append(batch)
    return batches


def transcript_path(agent_id):
    found = sorted((Path.home() / ".claude" / "projects").rglob(f"agent-{agent_id}.jsonl"))
    if not found:
        raise FileNotFoundError(f"no transcript for sub-agent {agent_id}")
    return found[-1]


def read_transcript(path):
    """(tool calls as (name, input), reply text after the last tool call, model names used)."""
    calls, texts, models = [], [], set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            entry = json.loads(line)
            if entry.get("type") != "assistant":
                continue
            message = entry.get("message") or {}
            if message.get("model"):
                models.add(message["model"])
            for block in message.get("content") or []:
                if block.get("type") == "tool_use":
                    calls.append((block.get("name"), block.get("input") or {}))
                    texts = []
                elif block.get("type") == "text":
                    texts.append(block.get("text", ""))
    return calls, "\n".join(texts), sorted(models)


def _same_file(a, b):
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


def isolated(calls, item_file):
    """True when the sub-agent read its item file and did nothing else."""
    return bool(calls) and all(name == "Read" and _same_file(args.get("file_path", ""), item_file)
                               for name, args in calls)
