"""Shared helpers: prompts, training targets, reply parsing, files and model loading.

The same system prompt (judge_prompt.md) is used for training and for evaluation.
"""
import hashlib
import json
import os
import subprocess
from pathlib import Path

# transformers 5 downloads and runs extra "kernels" from the Hugging Face Hub by default. This project runs no code
# from the Hub, so the feature is switched off before transformers is imported (every script imports this file first).
os.environ["USE_HUB_KERNELS"] = "NO"

ROOT = Path(__file__).resolve().parents[2]
UTILS = ROOT / "Code" / "utils"
CONFIGS = ROOT / "Code" / "configs"

FINE = ["ANSWERABLE", "AMBIGUOUS", "UNDERSPECIFIED", "NOT_PRESENT"]
THREE = ["ANSWERABLE", "AMBIGUOUS", "NOT_ANSWERABLE"]

# The four fixed continuations whose log-likelihoods give the scored label (plan section 8.3). Each ends with the comma
# after "reason": a tokeniser may join a closing quote and that comma into one token, and a continuation that stops
# between them gets almost no likelihood from a model that writes the answer correctly (see continuation_ids).
CONTINUATIONS = {
    "ANSWERABLE": '{"label": "ANSWERABLE", "reason": null,',
    "AMBIGUOUS": '{"label": "AMBIGUOUS", "reason": null,',
    "UNDERSPECIFIED": '{"label": "NOT_ANSWERABLE", "reason": "UNDERSPECIFIED",',
    "NOT_PRESENT": '{"label": "NOT_ANSWERABLE", "reason": "NOT_PRESENT",',
}


# ---------------------------------------------------------------- prompts

def system_prompt():
    return (UTILS / "judge_prompt.md").read_text(encoding="utf-8").strip()


def rules_text():
    """The rules without the output section (for judges that answer in another format)."""
    return system_prompt().split("## Output")[0].strip()


def user_message(row, input_mode="full"):
    if input_mode == "question_only":
        return f"Question: {row['question']}"
    if input_mode == "context_only":
        return f"Database information:\n{row['context']}"
    return f"Database information:\n{row['context']}\n\nQuestion: {row['question']}"


def messages(row, system=None, shots=(), input_mode="full"):
    out = [{"role": "system", "content": system if system is not None else system_prompt()}]
    for ex in shots:
        out.append({"role": "user", "content": user_message(ex, input_mode)})
        out.append({"role": "assistant", "content": target(ex)})
    out.append({"role": "user", "content": user_message(row, input_mode)})
    out.extend(row.get("extra_turns") or [])  # later turns, used by the pressure test
    return out


def target(row):
    return json.dumps({"label": row["label"], "reason": row["reason"], "missing": row.get("missing_text", "")},
                      ensure_ascii=False)


def continuation_ids(tok):
    """label -> token ids of its continuation, checked: they must be the first tokens of a real answer with that label."""
    out = {}
    for fine, text in CONTINUATIONS.items():
        label, reason = (fine, None) if fine in ("ANSWERABLE", "AMBIGUOUS") else ("NOT_ANSWERABLE", fine)
        ids = list(tok(text, add_special_tokens=False)["input_ids"])
        for missing in ("", "meaning of table.column is not documented"):
            answer = tok(target({"label": label, "reason": reason, "missing_text": missing}), add_special_tokens=False)
            if list(answer["input_ids"])[:len(ids)] != ids:
                raise ValueError(f"the {fine} continuation does not end at a token boundary of its answer: {text!r}")
        out[fine] = ids
    return out


def prompt_ids(tok, msgs):
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    return tok(text, add_special_tokens=False)["input_ids"]


def end_of_turn(tok):
    """The text the chat template puts right after an assistant reply (for Qwen: <|im_end|>)."""
    marker = "@@END@@"
    text = tok.apply_chat_template([{"role": "user", "content": "x"}, {"role": "assistant", "content": marker}],
                                   tokenize=False)
    return text.split(marker, 1)[1].rstrip()


def json_objects(text, key):
    """Every JSON object in a reply that has this key, in order."""
    decoder = json.JSONDecoder()
    i = text.find("{")
    while i != -1:
        try:
            obj, end = decoder.raw_decode(text, i)
        except ValueError:
            i = text.find("{", i + 1)
            continue
        if isinstance(obj, dict) and key in obj:
            yield obj
            i = text.find("{", end)
        else:
            i = text.find("{", i + 1)


def parse(text):
    """The last JSON object in a reply that has a "label" key, or None."""
    found = None
    for found in json_objects(text, "label"):
        pass
    return found


# ---------------------------------------------------------------- evaluation sets

DATA = ROOT / "Data" / "processed" / "suff_v1.jsonl"
SUBSET = ROOT / "Data" / "processed" / "subset150.json"
REAL = ROOT / "Data" / "real" / "real_v1.jsonl"


def spec_path(db_id):
    """The spec file of a database: the synthetic ones are in Data/raw/specs, the real one in Data/real."""
    synthetic = ROOT / "Data" / "raw" / "specs" / f"{db_id}.json"
    return synthetic if synthetic.exists() else ROOT / "Data" / "real" / f"{db_id}.json"


def load_set(name):
    """(rows of a named evaluation set, the split whose prediction file covers it): val, test, subset150, real."""
    if name == "real":
        return load_jsonl(REAL), "real"
    if name == "subset150":
        ids = set(read_json(SUBSET)["ids"])
        return [r for r in load_jsonl(DATA, "test") if r["id"] in ids], "test"
    return load_jsonl(DATA, name), name


# ---------------------------------------------------------------- files

def load_jsonl(path, split=None):
    with open(path, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    return [r for r in rows if split is None or r.get("split") == split]


def jsonl_text(rows):
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def write_jsonl(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(jsonl_text(rows))


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# items whose label says "not answerable" because something was removed: the necessity check reads these
NEGATIVE_VARIANTS = ("drop_col", "drop_doc", "drop_table", "drop_term", "amb_drop_both")


def item_hash(record):
    """What a solver was shown: the description and the question."""
    return sha256_text(record["context"] + "\n" + record["question"])


def rel(path):
    """A path relative to the repository root, for logs (no absolute paths in results)."""
    try:
        return Path(path).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return Path(path).name


def git_commit():
    try:
        out = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                             check=True)
        return out.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


# ---------------------------------------------------------------- models (torch is imported only when needed)

def model_ref(name):
    """(model id, revision) for a short name from configs/models.json, or the name itself."""
    models = read_json(CONFIGS / "models.json")
    if name in models:
        return models[name]["id"], models[name].get("revision")
    return name, None


def load_tokenizer(name):
    from transformers import AutoTokenizer
    model_id, revision = model_ref(name)
    return AutoTokenizer.from_pretrained(model_id, revision=revision)


def load_model(name, adapter=None, merge=True):
    import torch
    from transformers import AutoModelForCausalLM
    model_id, revision = model_ref(name)
    model = AutoModelForCausalLM.from_pretrained(model_id, revision=revision, dtype=torch.bfloat16).cuda()
    if adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, str(adapter))
        if merge:
            model = model.merge_and_unload()
    model.eval()
    return model
