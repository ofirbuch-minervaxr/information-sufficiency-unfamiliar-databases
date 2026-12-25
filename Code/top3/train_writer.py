"""Train a writer that gives every meaning of a question: one SQL query for a clear question, two when it has two meanings.

Usage (from the repository root):
  python Code/top3/train_writer.py --config Code/top3/train_qwen15.json --out runs/top3/w15-seed1 --seed 1
  python Code/top3/train_writer.py --config Code/top3/train_qwen25coder7.json --out runs/top3/w7-seed1 --seed 1
  python Code/top3/train_writer.py --config Code/top3/train_qwen25coder7_real.json --out runs/top3/w7r-seed1 --seed 1      (round 4)
Trains a LoRA adapter on the 18 training databases (never the 9 test ones), in round 4 also on questions that people wrote about
other real databases (real_sets.py). The loss is taken on the answer only.
The training loop is the one of the interim model (Code/training/train_lora.py).
"""
import argparse
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "training"))
import core  # noqa: E402
import common  # noqa: E402
import run  # noqa: E402
import spec_lib  # noqa: E402
import train_lora  # noqa: E402


def target(gold):
    if len(gold) == 1:
        return f"One meaning.\n```sql\n{gold[0]['sql']}\n```"
    parts = [f"Meaning {k}: {g['meaning']}\n```sql\n{g['sql']}\n```" for k, g in enumerate(gold, 1)]
    return "Two meanings.\n" + "\n".join(parts)


def examples(split, second_notes=False):
    """Every item of the split that the database can answer, with the query of each meaning. With `second_notes` also every
    settled question with a note for its other meaning, so that only a writer that reads the note is right."""
    specs, out = {}, []
    for row in common.load_jsonl(common.DATA, split):
        if row["label"] != "NOT_ANSWERABLE":
            spec = specs.setdefault(row["db_id"], spec_lib.load_spec(common.spec_path(row["db_id"])))
            out.append(core.make_item(row, spec))
    return out + (core.second_meaning(split) if second_notes else [])


def encode(tok, item, max_len, prompt_name):
    prompt = common.prompt_ids(tok, [{"role": "user", "content": run.question_text(prompt_name, item)}])
    answer = tok(target(item["gold"]) + common.end_of_turn(tok), add_special_tokens=False)["input_ids"]
    if len(prompt) + len(answer) > max_len:
        raise ValueError(f"{item['id']}: {len(prompt) + len(answer)} tokens is over the limit of {max_len}")
    return prompt, answer


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--limit", type=int)
    args = ap.parse_args()

    import torch
    from transformers import set_seed
    cfg = common.read_json(args.config)
    set_seed(args.seed)
    train, val = (examples(split, cfg.get("second_notes", False)) for split in ("train", "val"))
    real = core.load_items(cfg["real_questions"]) if cfg.get("real_questions") else []
    if real:
        train, val = train + real, val + core.load_items("real_val")
    if args.limit:
        train, val = train[:args.limit], val[:args.limit]
    tok = common.load_tokenizer(cfg["model"])
    train_ex = [encode(tok, i, cfg["max_len"], cfg["prompt"]) for i in train]
    val_ex = [encode(tok, i, cfg["max_len"], cfg["prompt"]) for i in val]
    two = sum(len(i["gold"]) == 2 for i in train)
    print(f"{len(train)} training items ({two} with two meanings, {len(real)} written by people), {len(val)} validation items, "
          f"longest {max(len(p) + len(a) for p, a in train_ex + val_ex)} tokens", flush=True)

    if cfg.get("four_bit"):       # QLoRA: the big model stays frozen in 4 bits, only the small adapter learns
        from llm import LLM
        base = LLM(cfg["model"]).model
        for p in base.parameters():
            p.requires_grad = False
    else:
        base = common.load_model(cfg["model"])
    model = train_lora.add_lora(base, cfg)
    model.print_trainable_parameters()
    torch.cuda.reset_peak_memory_stats()
    start = time.time()
    history = train_lora.fit(model, tok, train_ex, val_ex, cfg, out_dir=args.out, seed=args.seed,
                             log=lambda s: print(time.strftime("%H:%M:%S"), s, flush=True))
    model.save_pretrained(str(Path(args.out) / "final"))
    model_id, revision = common.model_ref(cfg["model"])
    common.write_json(Path(args.out) / "train_log.json", {
        "model": model_id, "revision": revision, "config": cfg, "seed": args.seed,
        "data": common.rel(common.DATA), "data_sha256": common.sha256_file(common.DATA),
        **({"real_questions": common.rel(core.BIRD_QUESTIONS), "real_questions_sha256": common.sha256_file(core.BIRD_QUESTIONS)} if real else {}),
        "train_items": len(train), "with_two_meanings": two, "written_by_people": len(real), "val_items": len(val), "epochs": history,
        "seconds": round(time.time() - start, 1), "peak_vram_gb": round(torch.cuda.max_memory_allocated() / 1e9, 2)})
    print(f"saved the adapter to {common.rel(Path(args.out) / 'final')}")


if __name__ == "__main__":
    main()
