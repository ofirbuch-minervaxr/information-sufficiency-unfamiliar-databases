"""B5, the panel of three (build plan section 8.4): three sampled engineers write SQL or decline, then vote.

Unlike the judge, this system runs SQL on the item's reduced database, so it sees every row.

Usage (from the repository root):
  python Code/evaluation/panel_baseline.py --split val              (tune temperature and count on validation only)
  python Code/evaluation/panel_baseline.py --split test
  python Code/evaluation/panel_baseline.py --split real
Writes predictions and metrics for b5-panel-a (agreement as in the team's sketch) and b5-panel-b (majority of declines),
and Results/metrics/panel_<split>.json (how often one engineer's SQL is right, agreement on wrong items, cost).

Rule A: three equal results = ANSWERABLE; no valid result = NOT_ANSWERABLE; anything between = AMBIGUOUS.
Rule B: two or more declines or failures = NOT_ANSWERABLE; otherwise all results equal = ANSWERABLE, else AMBIGUOUS.
The reason of NOT_ANSWERABLE is the majority among declines and failures ("no such column or table" votes NOT_PRESENT).
"""
import argparse
import collections
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "data"))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import eval_model  # noqa: E402
import materialize_db  # noqa: E402
import score_predictions  # noqa: E402
import spec_lib  # noqa: E402

SYSTEM = (common.CONFIGS / "prompts" / "panel_engineer.md")
RULES = ("a", "b")


CANNOT = re.compile(r"CANNOT\s*:?\s*(UNDERSPECIFIED|NOT_PRESENT|NOT PRESENT)?\s*[-:]?\s*(.*)", re.I | re.S)
MARKED_SQL = re.compile(r"SQL\s*:\s*(?:```\w*\s*)?((?:SELECT|WITH)\b.*)", re.I | re.S)
# without the "SQL:" marker, "with" counts only when it opens a common table expression
BARE_SQL = re.compile(r"\b((?:SELECT\b|WITH\s+(?:RECURSIVE\s+)?\w+\s*(?:\([^)]*\)\s*)?AS\s*\().*)", re.I | re.S)
AFTER_SQL = re.compile(r";|```|\n\s*\n|\n(?=(?:Explanation|Note|This)\b)")


def parse_reply(reply):
    """('sql', query) | ('cannot', reason, what) | ('bad', text)."""
    text = reply.strip()
    no = CANNOT.search(text)
    sql = MARKED_SQL.search(text) or BARE_SQL.search(text)
    if no and (not sql or no.start() < sql.start()):
        reason = (no.group(1) or "NOT_PRESENT").upper().replace(" ", "_")
        return "cannot", reason, no.group(2).strip().split("\n")[0][:200]
    if sql:
        return "sql", AFTER_SQL.split(sql.group(1))[0].strip()
    return "bad", text[:200]


def vote_of(con, reply):
    """What one engineer's reply counts as: ('result', rows) or ('no', reason, what)."""
    parsed = parse_reply(reply)
    if parsed[0] == "cannot":
        return "no", parsed[1], parsed[2]
    if parsed[0] == "bad":
        return "no", None, "no SQL in the reply"
    rows, error = spec_lib.run_select(con, parsed[1])
    if error:
        missing = re.search(r"no such (column|table): (\S+)", error)
        return "no", "NOT_PRESENT" if missing else None, f"nothing shows {missing.group(2)}" if missing else error[:200]
    return "result", rows


def distinct_results(votes):
    groups = []
    for v in votes:
        if v[0] == "result" and not any(spec_lib.same_result(v[1], g) for g in groups):
            groups.append(v[1])
    return len(groups)


def reason_of(declines):
    """The majority reason; ties and unknown reasons fall to NOT_PRESENT."""
    counted = collections.Counter(v[1] for v in declines if v[1])
    if counted and counted["UNDERSPECIFIED"] > counted["NOT_PRESENT"]:
        return "UNDERSPECIFIED"
    return "NOT_PRESENT"


def decide(votes, rule):
    """(fine label, missing text) from the three votes."""
    results = [v for v in votes if v[0] == "result"]
    declines = [v for v in votes if v[0] == "no"]
    if (rule == "a" and not results) or (rule == "b" and len(declines) >= max(2, len(votes) - 1)):
        reason = reason_of(declines)
        what = next((v[2] for v in declines if v[1] == reason), declines[0][2] if declines else "")
        return reason, what
    same = distinct_results(votes) == 1
    if (rule == "a" and same and len(results) == len(votes)) or (rule == "b" and same):
        return "ANSWERABLE", ""
    return "AMBIGUOUS", ""


def sample_replies(model, tok, rows, n, temperature, max_new, batch_size, seed):
    import torch
    from transformers import set_seed
    set_seed(seed)
    system = SYSTEM.read_text(encoding="utf-8").strip()
    prompts = [common.prompt_ids(tok, common.messages(r, system=system)) for r in rows]
    out = [None] * len(rows)
    for group in eval_model._by_length(prompts, batch_size, per_item=n):
        ids, mask = eval_model.pad_left([prompts[i] for i in group], tok.pad_token_id)
        with torch.no_grad():
            # repetition_penalty: the model's own default (1.1) would punish SQL for repeating a column name
            gen = model.generate(input_ids=ids, attention_mask=mask, do_sample=True, temperature=temperature,
                                 top_p=0.95, top_k=None, repetition_penalty=1.0, num_return_sequences=n,
                                 max_new_tokens=max_new, pad_token_id=tok.pad_token_id)
        texts = tok.batch_decode(gen[:, ids.shape[1]:], skip_special_tokens=True)
        for k, i in enumerate(group):
            out[i] = texts[k * n:(k + 1) * n]
        del gen
        torch.cuda.empty_cache()
    return out


def gold_results(rows):
    """id -> result of the gold SQL, for full items of answerable questions."""
    out, cache = {}, {}
    for r in rows:
        if r["variant"] != "full":
            continue
        spec = cache.setdefault(r["db_id"], spec_lib.load_spec(common.spec_path(r["db_id"])))
        q = next(q for q in spec["questions"] if q["id"] == r["base_id"].split(":", 1)[1])
        out[r["id"]] = spec_lib.run_sql(spec_lib.connect(spec), q["sql"])[0]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", default="val", choices=["val", "test", "real"])
    ap.add_argument("--model", default="qwen15")
    ap.add_argument("--engineers", type=int, default=3)
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--max-new", type=int, default=200)
    ap.add_argument("--batch-size", type=int, default=4)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--name", default="b5-panel", help="method name before -a and -b")
    args = ap.parse_args()

    import torch

    rows, source = common.load_set(args.split)
    tok = common.load_tokenizer(args.model)
    model = common.load_model(args.model)
    torch.cuda.reset_peak_memory_stats()
    start = time.time()
    replies = sample_replies(model, tok, rows, args.engineers, args.temperature, args.max_new, args.batch_size,
                             args.seed)
    seconds = round(time.time() - start, 1)

    databases, specs, votes = {}, {}, []
    for r, texts in zip(rows, replies):
        drops = materialize_db.record_drops(r)
        key = (r["db_id"], drops)
        if key not in databases:
            spec = specs.setdefault(r["db_id"], spec_lib.load_spec(common.spec_path(r["db_id"])))
            databases[key] = spec_lib.connect(spec, *drops)
        votes.append([vote_of(databases[key], t) for t in texts])

    gold = gold_results(rows)
    full = [(r, v) for r, v in zip(rows, votes) if r["id"] in gold]
    single = sum(v[0] == "result" and spec_lib.same_result(v[1], gold[r["id"]]) for r, vs in full for v in vs)
    agree = [r for r, vs in zip(rows, votes)
             if all(v[0] == "result" for v in vs) and distinct_results(vs) == 1]
    stats = {"split": args.split, "model": args.model, "engineers": args.engineers, "temperature": args.temperature,
             "one_engineer_right_on_full_items": single / max(1, args.engineers * len(full)), "full_items": len(full),
             "all_agree": len(agree),
             "all_agree_but_not_answerable": sum(r["label"] != "ANSWERABLE" for r in agree) / max(1, len(agree)),
             "generations_per_item": args.engineers, "seconds": seconds,
             "peak_vram_gb": round(torch.cuda.max_memory_allocated() / 1e9, 2)}
    model_id, revision = common.model_ref(args.model)
    for rule in RULES:
        name = f"{args.name}-{rule}"
        preds = []
        for r, vs, texts in zip(rows, votes, replies):
            label, what = decide(vs, rule)
            preds.append({"id": r["id"], "scored": label, "missing": what, "replies": texts,
                          "votes": [v[0] if v[0] == "result" else f"no:{v[1]}" for v in vs]})
        path = score_predictions.predictions_path(name, source)
        common.write_jsonl(path, preds)
        score_predictions.save(name, args.split, rows, preds, "scored", {
            "model": model_id, "revision": revision, "rule": rule, "engineers": args.engineers,
            "temperature": args.temperature, "seed": args.seed, "seconds": seconds,
            "predictions": common.rel(path)})
    common.write_json(score_predictions.RESULTS / "metrics" / f"panel_{args.split}.json", stats)
    print(f"one engineer is right on {stats['one_engineer_right_on_full_items']:.0%} of {len(full)} full items; "
          f"all {args.engineers} agree on {len(agree)} items, of which "
          f"{stats['all_agree_but_not_answerable']:.0%} are not answerable")


if __name__ == "__main__":
    main()
