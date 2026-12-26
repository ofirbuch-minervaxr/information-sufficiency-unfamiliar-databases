"""Run the three-answer system on a set of questions, step by step. Finished steps are read from disk, not run again. If the
prompts, the models or the settings have changed since a step was stored, the run stops instead of mixing old and new.

Usage (from the repository root):
  python Code/top3/run.py --set test
  python Code/top3/run.py --set val,train120      (the development questions)
Writes Results/top3/<set>/: drafts.*.jsonl (what the writers wrote), answers.jsonl (after running and merging),
differences.jsonl (for the reader: how each answer understands the question), votes.*.jsonl (what each judge said), decisions.jsonl (the three answers and the mark for two meanings), run_info.json (every
run: date, commit, models, prompts, settings) and made_from.json (a fingerprint of what each stored step was made from).
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "evaluation"))
import core  # noqa: E402
import common  # noqa: E402

MAX_NEW = {"one_answer": 256, "one_answer_notes": 256, "three_answers": 640, "three_answers_notes": 640, "meanings": 720, "trained_writer": 512,
           "trained_writer_notes": 512, "describe": 90, "differences": 200, "judge": 512}
# these see the notes of the database once more, beside the question
WITH_NOTES = ("meanings", "judge", "one_answer_notes", "three_answers_notes", "trained_writer_notes")
TWO = "Two meanings.\nMeaning 1:"     # a prompt whose name ends in "_two": the reply has to begin like this
CHANCE = 0.8                          # a prompt whose name ends in "_x8" is asked 8 times, with this much chance (temperature)


def log(text):
    print(f"{time.strftime('%H:%M:%S')} {text}", flush=True)


def file_name(prompt):
    """The prompt file behind a name like "trained_writer_two" or "one_answer_x8"."""
    return re.sub(r"_(two|x\d+)$", "", prompt)


def question_text(prompt, item, extra=""):
    """Everything a model sees: the instructions, the description of the database, and the question or the query."""
    prompt = file_name(prompt)
    if prompt == "describe":
        return f"{core.load_prompt(prompt)}\n\nDatabase information:\n{core.without_rows(item['context'])}\n\n{extra}"
    if prompt == "differences":
        return (f"{core.load_prompt(prompt)}\n\nDatabase information:\n{core.without_rows(item['context'])}\n\n"
                f"Question: {item['question']}\n\n{extra}")
    parts = [core.load_prompt(prompt), f"Database information:\n{item['context']}", f"Question: {item['question']}"]
    if prompt in WITH_NOTES and core.notes(item["context"]):
        parts.append("Notes of this database:\n" + "\n".join(f"- {n}" for n in core.notes(item["context"])))
    return "\n\n".join(parts + ([extra] if extra else []))


class Models:
    """Keeps one model on the card at a time."""

    def __init__(self):
        self.name, self.llm = None, None

    def get(self, name):
        if name != self.name:
            from llm import LLM
            if self.llm:
                self.llm.close()
            start = time.time()
            entry = KNOWN.get(name, {})
            adapter = common.ROOT / entry["adapter"] if entry.get("adapter") else None
            self.llm, self.name = LLM(name, adapter=adapter, four_bit=not entry.get("full_precision")), name
            log(f"{name} loaded in {time.time() - start:.0f} s")
        return self.llm


def digest(*parts):
    return hashlib.sha256(core.dump(parts).encode("utf-8")).hexdigest()[:16]


KNOWN, PRINTS = common.read_json(common.CONFIGS / "models.json"), {}


def print_of(model):
    """The fingerprint of a model: its entry in models.json, and the file that our training wrote."""
    if model not in PRINTS:
        entry = {k: v for k, v in KNOWN.get(model, {}).items() if k in ("id", "revision", "adapter", "full_precision")}
        trained = common.ROOT / entry["adapter"] / "adapter_model.safetensors" if entry.get("adapter") else None
        PRINTS[model] = digest(model, entry, hashlib.sha256(trained.read_bytes()).hexdigest() if trained else "")
    return PRINTS[model]


def cached(path, make, made_from):
    """The rows of a finished step, or new ones. `made_from`: the fingerprint of everything that the step depends on."""
    record = path.parent / "made_from.json"
    known = common.read_json(record) if record.exists() else {}
    if path.exists():
        if path.name not in known:
            log(f"note: nothing says what {common.rel(path)} was made from")
        elif known[path.name] != made_from:
            raise SystemExit(f"{common.rel(path)} was made with other prompts, models, questions or settings. Move it away or use another --out.")
        return common.load_jsonl(path)
    rows = make()
    common.write_json(record, {**(common.read_json(record) if record.exists() else {}), path.name: made_from})
    half = path.with_name(path.name + ".half")      # a crash while writing must not leave a file that looks finished
    common.write_jsonl(half, rows)
    os.replace(half, path)
    log(f"wrote {common.rel(path)}")
    return rows


def write_drafts(models, items, folder, model, prompt):
    texts = [question_text(prompt, i) for i in items]
    start, times = TWO if prompt.endswith("_two") else "", re.search(r"_x(\d+)$", prompt)
    more = {"samples": int(times[1]), "temperature": CHANCE} if times else {}

    def make():
        replies = models.get(model).generate(texts, max_new=MAX_NEW[file_name(prompt)], start=start, log=log, **more)
        return [{"id": i["id"], "reply": r} for i, r in zip(items, replies)]
    made_from = digest(print_of(model), texts, MAX_NEW[file_name(prompt)], start, more)
    return {r["id"]: r["reply"] for r in cached(folder / f"drafts.{model}.{prompt}.jsonl", make, made_from)}


def read_drafts(reply, prompt, source):
    if isinstance(reply, list):       # asked several times
        return [d for k, r in enumerate(reply, 1) for d in read_drafts(r, file_name(prompt), f"{source}:{k}")]
    if prompt.startswith("one_answer"):
        return [{"source": source, "sql": core.read_one(reply), "meaning": ""}]
    found = core.read_many(reply)[:3]
    return [{"source": f"{source}:{k}", "sql": sql, "meaning": meaning} for k, (meaning, sql) in enumerate(found, 1)]


def make_answers(models, items, folder, cfg, dbs, name="answers"):
    """Steps 1 to 3: write, run, merge; then one plain sentence about each different answer. When the existing model's query
    led to an answer for which another writer's query stands, the demo still needs a sentence about it ("existing")."""
    base = f"{cfg['existing']['model']}.{cfg['existing']['prompt']}"
    drafts = {i["id"]: [] for i in items}
    for d in cfg["drafts"]:
        replies = write_drafts(models, items, folder, d["model"], d["prompt"])
        for i in items:
            drafts[i["id"]] += read_drafts(replies[i["id"]], d["prompt"], f"{d['model']}.{d['prompt']}")

    def make():
        out, todo = [], []
        for i in items:
            answers, failed = core.merge(i, drafts[i["id"]], dbs)
            answers = sorted(answers, key=lambda a: -len(a["sources"]))[:core.MAX_CANDIDATES]
            out.append({"id": i["id"], "answers": answers, "failed": failed})
            todo += [(i, a) for a in answers]
            own = next((d["sql"] for d in drafts[i["id"]] if d["source"] == base and any(base in a["sources"] for a in answers)), None)
            if own and all(a["sql"] != own for a in answers):
                out[-1]["existing"] = {"sql": own}
                todo.append((i, out[-1]["existing"]))
        texts = [question_text("describe", i, f"SQL query:\n{a['sql']}") for i, a in todo]
        for (_, a), reply in zip(todo, models.get(cfg["describer"]).generate(texts, max_new=MAX_NEW["describe"], log=log)):
            a["describe"] = " ".join(reply.split())
        for a in (a for r in out for a in r["answers"]):
            a["n_rows"], a["preview"] = len(a["rows"]), core.preview(a["rows"])
            a["rows"] = [list(r) for r in a["rows"][:50]]
        return out
    made_from = digest(print_of(cfg["describer"]), drafts, [question_text("describe", i) for i in items], MAX_NEW["describe"], core.MAX_CANDIDATES)
    return {r["id"]: r for r in cached(folder / f"{name}.jsonl", make, made_from)}


def make_differences(models, items, answers, folder, cfg):
    """For the reader only: a few words on how each answer understands the question. The judges do not see them, and they
    change no answer, no order and no mark. Returns question id -> one text per answer."""
    asked = [i for i in items if len(answers[i["id"]]["answers"]) > 1]
    texts = [question_text("differences", i, core.queries(answers[i["id"]]["answers"])) for i in asked]

    def make():
        replies = models.get(cfg["describer"]).generate(texts, max_new=MAX_NEW["differences"], log=log) if texts else []
        return [{"id": i["id"], "says": core.read_differences(r, len(answers[i["id"]]["answers"])), "reply": r} for i, r in zip(asked, replies)]
    made_from = digest(print_of(cfg["describer"]), texts, MAX_NEW["differences"])
    return {r["id"]: r["says"] for r in cached(folder / "differences.jsonl", make, made_from)}


def make_votes(models, items, answers, folder, judge):
    """Step 4 for one judge. A question with a single answer needs no vote.

    "qwen3_8@2" is the model qwen3_8 as a second judge: the same model, another order of the answers."""
    asked = [i for i in items if len(answers[i["id"]]["answers"]) > 1]
    orders = {i["id"]: core.shuffled(len(answers[i["id"]]["answers"]), i["id"], judge) for i in asked}
    texts = [question_text("judge", i, core.ballot(answers[i["id"]]["answers"], orders[i["id"]])) for i in asked]

    def make():
        out = []      # nothing to vote on (a new, clear question in the demo): the judge is not even loaded
        for i, reply in zip(asked, models.get(judge.split("@")[0]).generate(texts, max_new=MAX_NEW["judge"], log=log) if texts else []):
            best, also = core.read_vote(reply, orders[i["id"]])
            out.append({"id": i["id"], "best": best, "also": also, "none_is_right": core.says_none(reply), "order": orders[i["id"]], "reply": reply})
        return out
    return {r["id"]: r for r in cached(folder / f"votes.{judge}.jsonl", make, digest(print_of(judge.split("@")[0]), texts, MAX_NEW["judge"]))}


NEEDS = {"interim_judge_at_least": ("interim",), "trained_writer_at_least": ("writer",), "average_of_both_at_least": ("interim", "writer")}


def make_doubts(models, items, folder, name, cfg):
    """Per question, how likely each of our trained models finds two meanings: {"interim": .., "writer": ..}.

    interim: P(two meanings) / (P(two meanings) + P(one meaning)) of the interim judge. For the interim's own questions
             its stored predictions are used, so nothing about them can change.
    writer:  the trained writer begins its reply with "One meaning." or "Two meanings.": the probability of "Two"."""
    def interim():
        stored = common.ROOT / f"Results/predictions/t1-seed1.{'test' if name == 'audit' else name}.jsonl"
        if stored.exists():
            found = {r["id"]: r["probs"] for r in common.load_jsonl(stored)}
        else:
            import eval_model
            llm = models.get("t1")
            found = {r["id"]: r["probs"] for r in eval_model.predict(llm.model, llm.tok, items, modes=("score",))[0]}
        two, one = "AMBIGUOUS", "ANSWERABLE"
        return [{"id": i["id"], "doubt": round(found[i["id"]][two] / (found[i["id"]][two] + found[i["id"]][one] + 1e-9), 4)}
                for i in items]

    def writer(model, prompt):
        texts = [question_text(prompt, i) for i in items]
        return [{"id": i["id"], "doubt": round(p["Two"], 4)}
                for i, p in zip(items, models.get(model).first_word(texts, ("One", "Two")))]

    seen = [[i["id"], i["question"], i["context"]] for i in items]
    asked = {"interim", "writer"} if name != "live" else {who for sign in cfg["mark"] for who in NEEDS.get(sign, ())}      # a new question should not wait for models that have no say
    out = {i["id"]: {} for i in items}
    if "interim" in asked:
        for r in cached(folder / "doubts.interim.jsonl", interim, digest(print_of("t1"), seen)):
            out[r["id"]]["interim"] = r["doubt"]
    if "writer" in asked and cfg.get("doubting_writer") and name not in cfg["doubting_writer"].get("trained_on", []):
        model, prompt = cfg["doubting_writer"]["model"], cfg["doubting_writer"]["prompt"]
        for r in cached(folder / f"doubts.{model}.jsonl", lambda: writer(model, prompt), digest(print_of(model), prompt, core.load_prompt(prompt), seen)):
            out[r["id"]]["writer"] = r["doubt"]
    return out


def for_set(cfg, name):
    """The configuration for one set: a writer is left out on questions it was trained on."""
    return {**cfg, "drafts": [d for d in cfg["drafts"] if name not in d.get("trained_on", [])]}


def decide(items, answers, votes, cfg, doubts):
    """Step 5."""
    out = []
    for i in items:
        found = answers[i["id"]]["answers"]
        if len(found) > 1:
            ballots = [votes[j][i["id"]] for j in cfg["judges"]]
        else:
            ballots = [{"best": 0, "also": []} for _ in cfg["judges"]] if found else []
        counts = core.tally(found, ballots)
        order = core.rank(counts, core.who_stays(found, cfg.get("first")), cfg.get("first", {}).get("unless_votes", 4))
        out.append({"id": i["id"], "order": order, "counts": counts, "shown": order[:3],
                    "doubt": doubts[i["id"]],
                    "two_meanings": core.marked(counts, cfg["mark"], len(cfg["judges"]), doubts[i["id"]])})
    return out


def run_info(cfg):
    """What runs: date, commit, models with their exact versions, prompts word for word, and settings."""
    names = {cfg["existing"]["model"], cfg["describer"], *(j.split("@")[0] for j in cfg["judges"]), "t1",
             *(d["model"] for d in cfg["drafts"] + cfg.get("compare", []))}
    prompts = {file_name(d["prompt"]) for d in cfg["drafts"] + cfg.get("compare", [])} | {"describe", "judge"} | ({"differences"} if cfg.get("say_how_answers_differ") else set())
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=common.ROOT).stdout.strip()
    return {"started": time.strftime("%Y-%m-%d %H:%M"), "finished": None, "commit": commit, "config": cfg,
            "models": {n: {**KNOWN[n], "fingerprint": print_of(n)} for n in sorted(names)}, "prompts": {n: core.load_prompt(n) for n in sorted(prompts)},
            "settings": {"weights": "4 bits (NF4); models marked full_precision: 16 bits", "choice of words": f"the likeliest one, no chance (temperature 0); prompts that end in _x8: temperature {CHANCE}, top_p 0.95",
                         "longest reply in tokens": {n: MAX_NEW[n] for n in sorted(prompts)},
                         "card memory for one batch of texts": f"{os.environ.get('TOP3_BATCH_GB', 3.5)} GB"}}


def note_run(folder, info):
    """Adds this run to run_info.json, or brings its own entry up to date. Earlier entries stay as they are."""
    path = folder / "run_info.json"
    before = [r for r in (common.read_json(path) if path.exists() else []) if r["started"] != info["started"] or r["finished"]]
    common.write_json(path, before + [info])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", default="val", help="val, train120, test, audit, student_club, val_second or test_second; several with commas")
    ap.add_argument("--config", default=str(HERE / "config.json"))
    ap.add_argument("--out", default=str(core.RESULTS))
    ap.add_argument("--drafts-only", action="store_true", help="stop after the writers")
    args = ap.parse_args()
    cfg, dbs, models = common.read_json(args.config), core.Databases(), Models()
    info = run_info(cfg)      # reads every prompt now, so that no later edit can change this run
    work = [(name, core.load_items(name), Path(args.out).resolve() / name) for name in args.set.split(",")]
    log(", ".join(f"{name}: {len(items)} questions" for name, items, _ in work))
    for _, _, folder in work:
        note_run(folder, info)
    writers = {(d["model"], d["prompt"]): d for d in cfg.get("compare", []) + cfg["drafts"]}
    for model, prompt in sorted(writers):      # one model after the other, each on all sets
        for name, items, folder in work:
            if name not in writers[model, prompt].get("trained_on", []):
                write_drafts(models, items, folder, model, prompt)
    if args.drafts_only:
        return
    answers = {name: make_answers(models, items, folder, for_set(cfg, name), dbs) for name, items, folder in work}
    if cfg.get("say_how_answers_differ"):
        for name, items, folder in work:
            make_differences(models, items, answers[name], folder, cfg)
    votes = {name: {} for name, _, _ in work}
    for judge in cfg["judges"]:
        for name, items, folder in work:
            votes[name][judge] = make_votes(models, items, answers[name], folder, judge)
    for name, items, folder in work:
        doubts = make_doubts(models, items, folder, name, cfg)
        common.write_jsonl(folder / "decisions.jsonl", decide(items, answers[name], votes[name], cfg, doubts))
        note_run(folder, {**info, "finished": time.strftime("%Y-%m-%d %H:%M")})
        log(f"done: {common.rel(folder / 'decisions.jsonl')}")


if __name__ == "__main__":
    main()
