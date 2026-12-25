"""The demo: a question, the closest answer, up to two more, and a mark when the question can mean more than one thing.

Usage (from the repository root):
  python Code/top3/demo.py page                                     (one file with the stored test questions; no graphics card)
  python Code/top3/demo.py ask parcel_courier "How many stops did Rina Levi complete?"
  python Code/top3/demo.py serve                                    (the page plus a box for your own question)
`page` writes Results/top3/demo.html, which opens without internet. `ask` and `serve` load the models one after the
other, so a new question takes a few minutes. The server answers to this computer only (http://127.0.0.1:7861).
"""
import argparse
import json
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import common  # noqa: E402
import evaluate  # noqa: E402
import run  # noqa: E402

MAX_BODY = 10_000
EXAMPLES = {"problem": "Two meanings", "good": "A mistake that is fixed", "bad": "A mistake that stays", "steps": "Step by step"}


def full_contexts(split="test"):
    """The complete description of each database (the one shown with its clear questions)."""
    return {r["db_id"]: r["context"] for r in common.load_jsonl(common.DATA, split) if r["variant"] == "full"}


def settling_notes(items):
    """question id -> the note that settles its meaning: what the same question without the note does not have."""
    by_id, out = {i["id"]: i for i in items}, {}
    for i in items:
        twin = by_id.get(i["id"].rsplit(":", 1)[0] + ":ambiguous")
        if i["kind"] == "settled" and twin:
            before = {n.split(":")[0]: n for n in core.notes(twin["context"])}
            new = [n.removeprefix(before.get(n.split(":")[0], "")).strip() for n in core.notes(i["context"])]
            out[i["id"]] = " ".join(n for n in new if n)
    return out


def view(item, row, decision, old_sql, dbs, checker=None, note="", differ=None):
    """One question as the page shows it. `row`: its line in answers.jsonl, `differ`: how each answer understands the question."""
    answers = row["answers"]

    def is_right(sql):
        return {"right": bool(checker.hits(item, sql)[0])} if checker else {}
    said = {a["sql"]: a["describe"] for a in [row.get("existing"), *answers] if a}
    rows, error = dbs.run(item, old_sql) if old_sql else (None, "no SQL in the reply")
    old = {"sql": old_sql, "error": error, "result": core.plain(core.preview(rows)) if rows is not None else "",
           "says": core.short(said.get(old_sql, "")), **is_right(old_sql)}
    return {"id": item["id"], "db": item["db_id"], "question": item["question"], "note": note,
            "old": old, "mark": decision["two_meanings"],
            "answers": [{"says": core.short(answers[k]["describe"]), "how": differ[k] if differ else "", "sql": answers[k]["sql"], "result": core.plain(answers[k]["preview"]),
                         "votes": decision["counts"][k]["votes"], "alone": len(answers) == 1, **is_right(answers[k]["sql"])} for k in decision["shown"]],
            **({"gold": [{"meaning": g["meaning"], "result": core.plain(core.preview(dbs.run(item, g["sql"])[0]))}
                         for g in item["gold"]]} if item["gold"] else {})}


def stored(split, cfg):
    folder, dbs = core.RESULTS / split, core.Databases()
    checker = evaluate.Checker(dbs)
    answers = {r["id"]: r for r in common.load_jsonl(folder / "answers.jsonl")}
    decisions = {r["id"]: r for r in common.load_jsonl(folder / "decisions.jsonl")}
    old = evaluate.shown_by_model(folder, cfg["existing"]["model"], "one_answer", 1)
    items, words = core.load_items(split), folder / "differences.jsonl"
    settled, differ = settling_notes(items), {r["id"]: r["says"] for r in common.load_jsonl(words)} if words.exists() else {}
    return [view(i, answers[i["id"]], decisions[i["id"]], old[i["id"]][0], dbs, checker, settled.get(i["id"], ""), differ.get(i["id"]))
            for i in items]


def page(split, cfg, live=False, start=None):
    order = ("Five AI judges voted, each alone. The answer of the model we trained comes first, unless four of them agree on another one."
             if cfg.get("first") else "Five AI judges voted, each alone. The answer with the most votes comes first.")
    items, picked = stored(split, cfg), core.RESULTS / "examples.json"      # the examples of the slides get a button each
    known = {x["id"] for x in items}
    examples = [{"id": e["id"], "name": e.get("name") or EXAMPLES[e["use"]]} for e in (common.read_json(picked) if picked.exists() else [])
                if e["id"] in known]
    data = {"items": items, "contexts": full_contexts(split), "judges": len(cfg["judges"]), "live": live,
            "examples": examples, "start": start or (examples[0]["id"] if examples else None), "about": f"Real stored results on {len(items)} test questions about databases "
            f"the models never saw. {order}"}
    text = (HERE / "demo_page.html").read_text(encoding="utf-8")
    return text.replace("__DATA__", core.dump(data).replace("</", "<\\/"))


def ask(db_id, question, cfg, models, tell=lambda text: None):
    """Run the whole system on a new question. `tell` hears which step it has reached."""
    item = {"id": f"live:{db_id}:{question}", "db_id": db_id, "kind": "live", "question": question,
            "context": full_contexts()[db_id], "gold": [], "drop_columns": []}
    dbs = core.Databases()
    with tempfile.TemporaryDirectory() as tmp:
        folder, votes = Path(tmp), {}
        tell("writing queries and running them")
        answers = run.make_answers(models, [item], folder, cfg, dbs)
        differ = run.make_differences(models, [item], answers, folder, cfg) if cfg.get("say_how_answers_differ") else {}
        for k, j in enumerate(cfg["judges"], 1):
            tell(f"judge {k} of {len(cfg['judges'])}")
            votes[j] = run.make_votes(models, [item], answers, folder, j)
        tell("our two trained models look for a second meaning")
        doubts = run.make_doubts(models, [item], folder, "live", cfg)
        old = evaluate.shown_by_model(folder, cfg["existing"]["model"], "one_answer", 1)[item["id"]][0]
    return view(item, answers[item["id"]], run.decide([item], answers, votes, cfg, doubts)[0], old, dbs, differ=differ.get(item["id"]))


def as_text(x):
    lines = [f"Question: {x['question']}", "", "Existing model, one answer:",
             f"  {x['old']['result'] or x['old']['error']}    {' '.join((x['old']['sql'] or '').split())}", "", "New system:"]
    if x["mark"]:
        lines.append("  ! This question can mean more than one thing. "
                     + ("Check which answer you meant." if len(x["answers"]) > 1 else "Only one meaning was found."))
    for k, a in enumerate(x["answers"]):
        lines.append(f"  {'Closest answer' if not k else 'Also possible '}  {a['result']}    {a['says']}{' [' + a['how'] + ']' if a['how'] else ''}    ({'the only one, no vote' if a['alone'] else str(a['votes']) + ' votes'})")
    return "\n".join(lines)


def make_handler(html, cfg, port):
    hosts, lock, databases = {f"127.0.0.1:{port}", f"localhost:{port}"}, threading.Lock(), set(full_contexts())
    step = {"text": ""}

    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, body, kind="application/json"):
            raw = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            if self.headers.get("Host") not in hosts or self.path not in ("/", "/step"):
                return self.reply(404, "{}")
            self.reply(200, *((html, "text/html") if self.path == "/" else (json.dumps(step),)))

        def do_POST(self):
            size = int(self.headers.get("Content-Length") or 0)
            if (self.headers.get("Host") not in hosts or self.path != "/ask" or size > MAX_BODY
                    or self.headers.get_content_type() != "application/json"):
                return self.reply(400, json.dumps({"error": "not accepted"}))
            try:
                r = json.loads(self.rfile.read(size))
                if r["db"] not in databases or not str(r["question"]).strip():
                    raise ValueError("choose a database and write a question")
                with lock:
                    self.reply(200, core.dump(ask(r["db"], str(r["question"]).strip()[:400], cfg, run.Models(),
                                                  lambda text: step.update(text=text))))
            except (ValueError, KeyError, TypeError) as err:
                self.reply(400, json.dumps({"error": str(err)}))

        def log_message(self, *args):
            pass

    return Handler


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["page", "ask", "serve"])
    ap.add_argument("db", nargs="?")
    ap.add_argument("question", nargs="?")
    ap.add_argument("--set", default="test")
    ap.add_argument("--config", default=str(HERE / "config.json"))
    ap.add_argument("--start", help="id of the question the page opens with")
    ap.add_argument("--port", type=int, default=7861)
    args = ap.parse_args()
    cfg = common.read_json(args.config)
    if args.what == "ask":
        start = time.time()
        print(as_text(ask(args.db, args.question, cfg, run.Models())))
        print(f"({time.time() - start:.0f} seconds)")
        return
    html = page(args.set, cfg, live=args.what == "serve", start=args.start)
    if args.what == "page":
        path = core.RESULTS / "demo.html"
        path.write_text(html, encoding="utf-8", newline="\n")
        print("wrote", common.rel(path))
        return
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(html, cfg, args.port))
    print(f"open http://127.0.0.1:{args.port} (Ctrl+C stops it)", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
