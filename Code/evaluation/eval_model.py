"""Run a local model on one split and score it (build plan, sections 8.1 and 8.3).

Every item is read in two ways:
  scored     the log-likelihood of the four fixed label continuations; the highest wins (the main number)
  generated  greedy generation of the full JSON (the 'missing' text and the valid-JSON rate)

Usage (from the repository root):
  python Code/evaluation/eval_model.py --name b2-zero-qwen15 --split val --prompt b2_strict
  python Code/evaluation/eval_model.py --name b3-fewshot-qwen15 --split test --prompt b2_strict --shots fewshot4
  python Code/evaluation/eval_model.py --name t1-seed1 --split test --adapter runs/t1-seed1/final
Writes Results/predictions/<name>.<set>.jsonl and Results/metrics/<name>.<set>.json
"""
import argparse
import math
import sys
import time
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import metrics  # noqa: E402

# Tokens in one forward pass. On Windows an overfull 16 GB card does not fail, it spills into system memory and
# crawls; the allocator also piles up blocks across batches of different lengths, so its cache is emptied after each.
TOKEN_BUDGET = 45_000


def system_for(name):
    """'judge' is the shared system prompt; any other name is Code/configs/prompts/<name>.md."""
    if name == "judge":
        return common.system_prompt()
    return (common.CONFIGS / "prompts" / f"{name}.md").read_text(encoding="utf-8").strip()


def load_shots(name):
    return common.load_jsonl(common.CONFIGS / "prompts" / f"{name}.jsonl") if name else []


def pad_left(seqs, pad_id):
    import torch
    width = max(map(len, seqs))
    ids = torch.tensor([[pad_id] * (width - len(s)) + s for s in seqs]).cuda()
    mask = torch.tensor([[0] * (width - len(s)) + [1] * len(s) for s in seqs]).cuda()
    return ids, mask


def _by_length(prompts, batch_size, per_item=1, budget=TOKEN_BUDGET):
    """Indices of similar length together, fewer to a batch when the prompts are long."""
    groups, group = [], []
    for i in sorted(range(len(prompts)), key=lambda i: len(prompts[i])):  # ascending: the newest is the longest
        if group and (len(group) == batch_size or (len(group) + 1) * per_item * len(prompts[i]) > budget):
            groups.append(group)
            group = []
        group.append(i)
    return groups + [group] if group else groups


def score_labels(model, tok, prompts, batch_size=6):
    """For each prompt, the probability of each fine label from the four fixed continuations."""
    import torch
    cont = common.continuation_ids(tok)
    pad = tok.pad_token_id
    out = [None] * len(prompts)
    for group in _by_length(prompts, batch_size, per_item=len(metrics.FINE)):
        seqs = [prompts[i] + cont[k] for i in group for k in metrics.FINE]
        lengths = [len(cont[k]) for _ in group for k in metrics.FINE]
        keep = max(lengths) + 1
        ids, mask = pad_left(seqs, pad)
        positions = (mask.cumsum(-1) - 1).clamp(min=0)
        with torch.no_grad():
            logits = model(input_ids=ids, attention_mask=mask, position_ids=positions, logits_to_keep=keep,
                           use_cache=False).logits
        logp = torch.log_softmax(logits[:, :-1].float(), dim=-1)
        picked = logp.gather(-1, ids[:, -(keep - 1):].unsqueeze(-1)).squeeze(-1)
        for j, i in enumerate(group):
            totals = [picked[j * 4 + c, -lengths[j * 4 + c]:].sum().item() for c in range(4)]
            top = max(totals)
            weights = [math.exp(t - top) for t in totals]
            out[i] = {k: w / sum(weights) for k, w in zip(metrics.FINE, weights)}
        del logits, logp, picked
        torch.cuda.empty_cache()
    return out


def generate(model, tok, prompts, batch_size=8, max_new=160):
    import torch
    out = [None] * len(prompts)
    for group in _by_length(prompts, batch_size):
        ids, mask = pad_left([prompts[i] for i in group], tok.pad_token_id)
        with torch.no_grad():
            gen = model.generate(input_ids=ids, attention_mask=mask, max_new_tokens=max_new, do_sample=False,
                                 repetition_penalty=1.0, temperature=None, top_p=None, top_k=None,
                                 pad_token_id=tok.pad_token_id, use_cache=True)
        for i, text in zip(group, tok.batch_decode(gen[:, ids.shape[1]:], skip_special_tokens=True)):
            out[i] = text
        del gen
        torch.cuda.empty_cache()
    return out


def read_reply(reply):
    """Fields of one generated reply."""
    d = common.parse(reply or "")
    if d is None:
        return {"generated": metrics.INVALID, "label": None, "reason": None, "missing": ""}
    return {"generated": metrics.fine(d.get("label"), d.get("reason")), "label": d.get("label"),
            "reason": d.get("reason"), "missing": str(d.get("missing") or "")}


def predict(model, tok, rows, system=None, shots=(), input_mode="full", modes=("score", "generate"),
            batch_size=6, max_new=160):
    prompts = [common.prompt_ids(tok, common.messages(r, system=system, shots=shots, input_mode=input_mode))
               for r in rows]
    preds = [{"id": r["id"]} for r in rows]
    if "score" in modes:
        for p, probs in zip(preds, score_labels(model, tok, prompts, batch_size)):
            p["scored"] = max(probs, key=probs.get)
            p["probs"] = {k: round(v, 6) for k, v in probs.items()}
    if "generate" in modes:
        for p, reply in zip(preds, generate(model, tok, prompts, batch_size + 2, max_new)):
            p.update(read_reply(reply))
            p["reply"] = reply
    return preds, max(map(len, prompts))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", required=True, help="method name, used in file names and tables")
    ap.add_argument("--data", default=str(common.ROOT / "Data" / "processed" / "suff_v1.jsonl"))
    ap.add_argument("--split", default="val", help="split in the data file: val, test, real")
    ap.add_argument("--model", default="qwen15")
    ap.add_argument("--adapter")
    ap.add_argument("--prompt", default="judge")
    ap.add_argument("--shots", help="name of a file in Code/configs/prompts with few-shot examples")
    ap.add_argument("--input-mode", default="full", choices=["full", "question_only", "context_only"])
    ap.add_argument("--modes", default="score,generate")
    ap.add_argument("--batch-size", type=int, default=6)
    ap.add_argument("--max-new", type=int, default=160)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--out-dir", default=str(common.ROOT / "Results"))
    args = ap.parse_args()

    import torch

    rows = common.load_jsonl(args.data, args.split)
    if args.limit:
        rows = rows[:args.limit]
    assert rows, f"no items in split {args.split} of {args.data}"
    modes = tuple(args.modes.split(","))
    tok = common.load_tokenizer(args.model)
    model = common.load_model(args.model, adapter=args.adapter)
    torch.cuda.reset_peak_memory_stats()
    start = time.time()
    preds, longest = predict(model, tok, rows, system_for(args.prompt), load_shots(args.shots), args.input_mode, modes,
                             args.batch_size, args.max_new)
    seconds = round(time.time() - start, 1)

    out_dir = Path(args.out_dir)
    pred_path = out_dir / "predictions" / f"{args.name}.{args.split}.jsonl"
    common.write_jsonl(pred_path, preds)
    label_key = "scored" if "score" in modes else "generated"
    result = metrics.evaluate(rows, preds, label_key=label_key)
    if "generate" in modes and "score" in modes:
        gold = [metrics.gold_fine(r) for r in rows]
        gen = {p["id"]: p["generated"] for p in preds}
        result["generated_summary"] = metrics.summary(gold, [gen[r["id"]] for r in rows])
        result["scored_generated_agreement"] = sum(p["scored"] == p["generated"] for p in preds) / len(preds)
    model_id, revision = common.model_ref(args.model)
    result["run"] = {
        "name": args.name, "set": args.split, "data": common.rel(args.data),
        "data_sha256": common.sha256_file(args.data), "model": model_id, "revision": revision,
        "adapter": common.rel(args.adapter) if args.adapter else None, "prompt": args.prompt, "shots": args.shots,
        "input_mode": args.input_mode, "modes": list(modes), "longest_prompt_tokens": longest, "seconds": seconds,
        "peak_vram_gb": round(torch.cuda.max_memory_allocated() / 1e9, 2), "commit": common.git_commit(),
        "date": date.today().isoformat(), "predictions": common.rel(pred_path),
    }
    common.write_json(out_dir / "metrics" / f"{args.name}.{args.split}.json", result)
    print(metrics.line(f"{args.name} [{args.split}]", result))
    if "scored_generated_agreement" in result:  # a low share means the two readings disagree: look before trusting them
        print(f"  scored and written labels agree on {result['scored_generated_agreement']:.0%} of items; "
              f"written replies: macroF1(3)={result['generated_summary']['macro3']:.3f}")


if __name__ == "__main__":
    main()
