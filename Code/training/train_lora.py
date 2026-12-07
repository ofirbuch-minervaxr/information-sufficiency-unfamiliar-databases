"""LoRA fine-tuning of a small instruction model on the train split (plain PyTorch loop).

Usage (from the repository root):
  python Code/training/train_lora.py --data Data/processed/suff_v1.jsonl --out runs/t1-seed1 --seed 1

The loss is taken on the answer tokens only. Settings come from Code/configs/lora_qwen15.json.
An adapter is saved after every epoch (runs/<name>/epoch<k>) and the reported one is the last epoch.
Ablations: --input-mode question_only|context_only, --exclude-variants pair_drop_col,pair_drop_doc
"""
import argparse
import math
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "utils"))
import common  # noqa: E402


def encode(tok, row, max_len, input_mode="full", system=None):
    """(prompt ids, answer ids). Fails loudly instead of cutting the prompt."""
    prompt = common.prompt_ids(tok, common.messages(row, system=system, input_mode=input_mode))
    answer = tok(common.target(row) + common.end_of_turn(tok), add_special_tokens=False)["input_ids"]
    if len(prompt) + len(answer) > max_len:
        raise ValueError(f"{row.get('id')}: {len(prompt) + len(answer)} tokens is over the limit of {max_len}")
    return prompt, answer


def batches(examples, size):
    """Examples of similar length together, to waste little padding."""
    order = sorted(range(len(examples)), key=lambda i: len(examples[i][0]) + len(examples[i][1]))
    return [[examples[i] for i in order[s:s + size]] for s in range(0, len(order), size)]


def answer_loss(model, batch, pad_id):
    """Cross-entropy over the answer tokens, computing logits only for the end of each sequence (left padding)."""
    import torch
    import torch.nn.functional as F
    width = max(len(p) + len(a) for p, a in batch)
    ids = torch.full((len(batch), width), pad_id, dtype=torch.long)
    mask = torch.zeros_like(ids)
    labels = torch.full_like(ids, -100)
    for i, (p, a) in enumerate(batch):
        n = len(p) + len(a)
        ids[i, width - n:] = torch.tensor(p + a)
        mask[i, width - n:] = 1
        labels[i, width - len(a):] = torch.tensor(a)
    keep = max(len(a) for _, a in batch) + 1
    positions = (mask.cumsum(-1) - 1).clamp(min=0)
    ids, mask, positions, labels = ids.cuda(), mask.cuda(), positions.cuda(), labels.cuda()
    logits = model(input_ids=ids, attention_mask=mask, position_ids=positions, logits_to_keep=keep,
                   use_cache=False).logits
    targets = labels[:, -keep:]
    total = F.cross_entropy(logits[:, :-1].float().reshape(-1, logits.shape[-1]), targets[:, 1:].reshape(-1),
                            ignore_index=-100, reduction="sum")
    count = int((targets[:, 1:] != -100).sum())
    return total / count, count


def eval_loss(model, examples, pad_id, batch_size):
    import torch
    model.eval()
    total, count = 0.0, 0
    with torch.no_grad(), torch.autocast("cuda", dtype=torch.bfloat16):
        for batch in batches(examples, batch_size):
            loss, n = answer_loss(model, batch, pad_id)
            total += loss.item() * n
            count += n
    model.train()
    return total / count


def add_lora(model, cfg):
    from peft import LoraConfig, get_peft_model
    lora = LoraConfig(r=cfg["r"], lora_alpha=cfg["alpha"], lora_dropout=cfg["dropout"],
                      target_modules=cfg["target_modules"], task_type="CAUSAL_LM")
    model.config.use_cache = False
    model = get_peft_model(model, lora)
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    for p in model.parameters():
        if p.requires_grad:
            p.data = p.data.float()
    return model


def fit(model, tok, train_ex, val_ex, cfg, out_dir=None, seed=1, stop_loss=None, log=print):
    """Train and return one record per epoch."""
    import torch
    from transformers import get_cosine_schedule_with_warmup
    pad_id = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=cfg["lr"], weight_decay=cfg["weight_decay"])
    n_batches = math.ceil(len(train_ex) / cfg["batch_size"])
    per_epoch = math.ceil(n_batches / cfg["accum"])
    total_steps = per_epoch * cfg["epochs"]
    sched = get_cosine_schedule_with_warmup(opt, max(1, round(total_steps * cfg["warmup_frac"])), total_steps)
    model.train()
    history = []
    for epoch in range(1, cfg["epochs"] + 1):
        order = batches(train_ex, cfg["batch_size"])
        random.Random(f"{seed}:{epoch}").shuffle(order)
        start, running, tokens = time.time(), 0.0, 0
        for i, batch in enumerate(order):
            with torch.autocast("cuda", dtype=torch.bfloat16):
                loss, n = answer_loss(model, batch, pad_id)
            (loss / cfg["accum"]).backward()
            running += loss.item() * n
            tokens += n
            if (i + 1) % cfg["accum"] == 0 or i + 1 == len(order):
                torch.nn.utils.clip_grad_norm_(params, cfg["clip"])
                opt.step()
                sched.step()
                opt.zero_grad()
        rec = {"epoch": epoch, "train_loss": running / tokens, "seconds": round(time.time() - start, 1)}
        if val_ex:
            rec["val_loss"] = eval_loss(model, val_ex, pad_id, cfg["batch_size"])
        history.append(rec)
        log("  ".join(f"{k}={v:.4f}" if isinstance(v, float) else f"{k}={v}" for k, v in rec.items()))
        if out_dir:
            model.save_pretrained(str(Path(out_dir) / f"epoch{epoch}"))
        if stop_loss is not None and rec["train_loss"] < stop_loss:
            break
    return history


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", default=str(common.ROOT / "Data" / "processed" / "suff_v1.jsonl"))
    ap.add_argument("--config", default=str(common.CONFIGS / "lora_qwen15.json"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--epochs", type=int, help="override the configured number of epochs")
    ap.add_argument("--rank", type=int, help="override the LoRA rank (alpha stays twice the rank)")
    ap.add_argument("--input-mode", default="full", choices=["full", "question_only", "context_only"])
    ap.add_argument("--exclude-variants", default="", help="comma-separated variants left out of training")
    ap.add_argument("--limit", type=int, help="use only the first N training items (debugging)")
    args = ap.parse_args()

    import torch
    from transformers import set_seed

    cfg = common.read_json(args.config)
    if args.epochs:
        cfg["epochs"] = args.epochs
    if args.rank:
        cfg["r"], cfg["alpha"] = args.rank, 2 * args.rank
    set_seed(args.seed)

    excluded = {v for v in args.exclude_variants.split(",") if v}
    train_rows = [r for r in common.load_jsonl(args.data, "train") if r.get("variant") not in excluded]
    if args.limit:
        train_rows = train_rows[:args.limit]
    val_rows = common.load_jsonl(args.data, "val")

    tok = common.load_tokenizer(cfg["model"])
    train_ex = [encode(tok, r, cfg["max_len"], args.input_mode) for r in train_rows]
    val_ex = [encode(tok, r, cfg["max_len"], args.input_mode) for r in val_rows]
    longest = max(len(p) + len(a) for p, a in train_ex + val_ex)
    print(f"{len(train_ex)} training and {len(val_ex)} validation items, longest {longest} tokens")

    model = add_lora(common.load_model(cfg["model"]), cfg)
    model.print_trainable_parameters()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    torch.cuda.reset_peak_memory_stats()
    start = time.time()
    history = fit(model, tok, train_ex, val_ex, cfg, out_dir=out, seed=args.seed)
    model.save_pretrained(str(out / "final"))
    model_id, revision = common.model_ref(cfg["model"])
    common.write_json(out / "train_log.json", {
        "model": model_id, "revision": revision, "config": cfg, "seed": args.seed,
        "input_mode": args.input_mode, "excluded_variants": sorted(excluded),
        "data": common.rel(args.data), "data_sha256": common.sha256_file(args.data),
        "train_items": len(train_ex), "val_items": len(val_ex), "longest_tokens": longest,
        "epochs": history, "seconds": round(time.time() - start, 1),
        "peak_vram_gb": round(torch.cuda.max_memory_allocated() / 1e9, 2), "commit": common.git_commit(),
    })
    print(f"saved the adapter to {common.rel(out / 'final')}")


if __name__ == "__main__":
    main()
