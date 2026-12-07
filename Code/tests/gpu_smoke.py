"""GPU smoke test (build plan, Step 1). Not a unit test: it needs the model and a GPU.

1. Load the model and answer 8 items.
2. Overfit 32 items with the training code until the loss is near zero; the 32 answers must come back exactly.

Usage (from the repository root):  python Code/tests/gpu_smoke.py [--data Data/archive/pilot_v0.jsonl]
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "utils"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "training"))
import common  # noqa: E402
import train_lora  # noqa: E402


def pilot_missing(r):
    """The 'missing' text of an old pilot record."""
    refs = r.get("missing_refs") or []
    if r["reason"] == "UNDERSPECIFIED":
        return f"meaning of {refs[0].replace('doc:', '')} is not documented"
    if r["reason"] == "NOT_PRESENT":
        return f"nothing shows {refs[0]}"
    if r["label"] == "AMBIGUOUS":
        return " | ".join(x.replace("reading: ", "") for x in refs)
    return ""


def generate(model, tok, rows, batch_size=8, max_new=160):
    import torch
    out = []
    for s in range(0, len(rows), batch_size):
        chunk = [common.prompt_ids(tok, common.messages(r)) for r in rows[s:s + batch_size]]
        width = max(map(len, chunk))
        pad = tok.pad_token_id
        ids = torch.tensor([[pad] * (width - len(c)) + c for c in chunk]).cuda()
        mask = torch.tensor([[0] * (width - len(c)) + [1] * len(c) for c in chunk]).cuda()
        with torch.no_grad():
            gen = model.generate(input_ids=ids, attention_mask=mask, max_new_tokens=max_new, do_sample=False,
                                 repetition_penalty=1.0, temperature=None, top_p=None, top_k=None, use_cache=True)
        out += tok.batch_decode(gen[:, width:], skip_special_tokens=True)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", default=str(common.ROOT / "Data" / "archive" / "pilot_v0.jsonl"))
    ap.add_argument("--out", default=str(common.ROOT / "Results" / "experiment_logs" / "smoke_test.json"))
    args = ap.parse_args()

    import torch
    from transformers import set_seed
    assert torch.cuda.is_available(), "no CUDA device"
    gpu = torch.cuda.get_device_name(0)
    set_seed(1)

    rows = common.load_jsonl(args.data)
    for r in rows:
        r["missing_text"] = pilot_missing(r)
    by_variant = {}
    for r in rows:
        by_variant.setdefault(r["variant"], []).append(r)
    eight, thirty_two = [], []
    for i in range(20):  # round-robin over variants so both samples are mixed
        for v in sorted(by_variant):
            if i < len(by_variant[v]):
                if len(eight) < 8 and i == 0:
                    eight.append(by_variant[v][i])
                if len(thirty_two) < 32:
                    thirty_two.append(by_variant[v][i])
    eight = (eight + thirty_two)[:8]

    cfg = common.read_json(common.CONFIGS / "lora_qwen15.json")
    tok = common.load_tokenizer(cfg["model"])
    t0 = time.time()
    model = common.load_model(cfg["model"])
    load_s = round(time.time() - t0, 1)

    replies = generate(model, tok, eight)
    parsed = sum(common.parse(x) is not None for x in replies)
    print(f"zero-shot: {parsed}/8 replies parse as JSON; example: {replies[0][:200]!r}")

    cfg = dict(cfg, epochs=60, batch_size=4, accum=1, dropout=0.0)
    model = train_lora.add_lora(model, cfg)
    examples = [train_lora.encode(tok, r, cfg["max_len"]) for r in thirty_two]
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    history = train_lora.fit(model, tok, examples, [], cfg, seed=1, stop_loss=0.003)
    train_s = round(time.time() - t0, 1)
    vram = round(torch.cuda.max_memory_allocated() / 1e9, 2)
    model.eval()
    model.config.use_cache = True
    answers = generate(model, tok, thirty_two)
    exact = sum(a.strip() == common.target(r) for a, r in zip(answers, thirty_two))
    for a, r in zip(answers, thirty_two):
        if a.strip() != common.target(r):
            print("  differs:", r["id"], "\n    want", common.target(r), "\n    got ", a.strip()[:300])

    result = {
        "gpu": gpu, "torch": torch.__version__, "model": common.model_ref(cfg["model"]),
        "load_seconds": load_s, "zero_shot_parsed_of_8": parsed, "overfit_items": len(thirty_two),
        "overfit_epochs": len(history), "final_train_loss": history[-1]["train_loss"], "exact_of_32": exact,
        "train_seconds": train_s, "peak_vram_gb": vram, "commit": common.git_commit(),
        "passed": exact == len(thirty_two),
    }
    common.write_json(args.out, result)
    print(result)
    sys.exit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
