"""B8, two prompt baselines (build plan Step 16): a working product's prompt and a PRACTIQ-style prompt.

Usage (from the repository root):
  python Code/evaluation/prompt_baselines.py --name b8-vanna --split val      (then test, then real)
  python Code/evaluation/prompt_baselines.py --name b8-practiq --split val

b8-vanna    Vanna's own prompt with our database description in its "===Tables" slot (Code/configs/prompts/b8_vanna.txt,
            MIT licence, see the notice there). A reply with a SELECT, or with an intermediate query, counts as
            ANSWERABLE; anything else as NOT_ANSWERABLE. The product states no reason and cannot say AMBIGUOUS, so only
            the three outcomes mean something for it; the reason is recorded as NOT_PRESENT.
b8-practiq  Our own wording around PRACTIQ's eight categories plus "answerable" (RE-1): the four ambiguous ones map to
            AMBIGUOUS, the missing columns and the missing join to NOT_PRESENT, the missing value to ANSWERABLE (our
            rule E1: a missing record is still an answer).
"""
import argparse
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import eval_model  # noqa: E402
import score_predictions  # noqa: E402

PROMPTS = common.CONFIGS / "prompts"
PRACTIQ_LABEL = {1: "ANSWERABLE", 2: "AMBIGUOUS", 3: "AMBIGUOUS", 4: "AMBIGUOUS", 5: "AMBIGUOUS",
                 6: "NOT_PRESENT", 7: "NOT_PRESENT", 8: "NOT_PRESENT", 9: "ANSWERABLE"}
# the names as b8_practiq.md numbers them, 1 to 9
PRACTIQ_NAMES = ["answerable", "ambiguous select column", "ambiguous where column", "ambiguous value", "vague filter",
                 "nonexistent select column", "nonexistent where column", "unsupported join", "nonexistent value"]
FENCE = re.compile(r"```\w*[ \t]*\n?(.*?)```", re.S)
SQL_COMMENT = re.compile(r"--[^\n]*|/\*.*?\*/", re.S)
# outside a code block: an upper-case SELECT or common table expression opening a line, or "select ... from" in any case
BARE_UPPER = re.compile(r"^\s*(?:SELECT\b|WITH\s+(?:RECURSIVE\s+)?\w+\s*(?:\([^)]*\)\s*)?AS\s*\()", re.M)
BARE_ANY = re.compile(r"^\s*select\b[^.?!]*?\bfrom\s+\w", re.M | re.I)


def load_prompt(name):
    """The text of a prompt file without its HTML comment (the licence notice is not sent to the model)."""
    return re.sub(r"<!--.*?-->", "", (PROMPTS / name).read_text(encoding="utf-8"), flags=re.S).strip()


def writes_sql(reply):
    """True when the reply is a query (or an intermediate one) rather than an explanation."""
    if "intermediate_sql" in reply:
        return True
    for block in FENCE.findall(reply):
        if re.match(r"\s*(?:select|with)\b", SQL_COMMENT.sub("", block), re.I):
            return True
    text = SQL_COMMENT.sub("", reply)
    return bool(BARE_UPPER.search(text) or BARE_ANY.search(text))


def vanna_label(reply):
    return "ANSWERABLE" if writes_sql(reply) else "NOT_PRESENT"


def practiq_label(reply):
    """The category number the reply gives; without one, the category's name when the reply opens with it (the model
    sometimes writes the name instead of the number)."""
    found = re.search(r"(?<!\d)[1-9](?!\d)", reply)
    if found:
        return PRACTIQ_LABEL[int(found.group())]
    words = " ".join(reply.lower().split()).lstrip("\"'*`#- ")
    named = [number for number, name in enumerate(PRACTIQ_NAMES, 1) if words.startswith(name)]
    return PRACTIQ_LABEL[named[0]] if named else "INVALID"


def vanna_messages(row, template):
    return [{"role": "system", "content": template.replace("{tables}", row["context"])},
            {"role": "user", "content": row["question"]}]


BASELINES = {
    "b8-vanna": {"prompt": "b8_vanna.txt", "messages": vanna_messages, "label": vanna_label, "max_new": 220},
    "b8-practiq": {"prompt": "b8_practiq.md", "messages": lambda row, system: common.messages(row, system=system),
                   "label": practiq_label, "max_new": 12},
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", required=True, choices=sorted(BASELINES))
    ap.add_argument("--split", default="val", choices=["val", "test", "real"])
    ap.add_argument("--model", default="qwen15")
    ap.add_argument("--batch-size", type=int, default=6)
    args = ap.parse_args()

    import torch

    spec = BASELINES[args.name]
    rows, source = common.load_set(args.split)
    tok = common.load_tokenizer(args.model)
    model = common.load_model(args.model)
    system = load_prompt(spec["prompt"])
    prompts = [common.prompt_ids(tok, spec["messages"](r, system)) for r in rows]
    torch.cuda.reset_peak_memory_stats()
    start = time.time()
    replies = eval_model.generate(model, tok, prompts, args.batch_size, spec["max_new"])
    preds = [{"id": r["id"], "generated": spec["label"](reply), "reply": reply} for r, reply in zip(rows, replies)]
    path = score_predictions.predictions_path(args.name, source)
    common.write_jsonl(path, preds)
    model_id, revision = common.model_ref(args.model)
    score_predictions.save(args.name, args.split, rows, preds, "generated", {
        "model": model_id, "revision": revision, "prompt": spec["prompt"], "max_new_tokens": spec["max_new"],
        "longest_prompt_tokens": max(map(len, prompts)), "seconds": round(time.time() - start, 1),
        "peak_vram_gb": round(torch.cuda.max_memory_allocated() / 1e9, 2), "predictions": common.rel(path)})


if __name__ == "__main__":
    main()
