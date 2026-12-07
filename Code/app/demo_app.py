"""The demo (build plan Step 18): pick a database or paste a description, ask a question, see the verdict, push back.

Usage (from the repository root):
  python Code/app/demo_app.py --adapter runs/t1-seed1/final
then open http://127.0.0.1:7860. It listens on this computer only.
  python Code/app/demo_app.py --adapter runs/t1-seed1/final --once parcel_courier:q05:drop_doc    (one item, printed)

The plan names Gradio. Gradio cannot load on the build computer (Windows Application Control blocks a module that
it needs through pandas), so this is one file with the web server of the standard library and a plain page.
"""
import argparse
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "evaluation"))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import eval_model  # noqa: E402
import metrics  # noqa: E402
import respond  # noqa: E402
import spec_lib  # noqa: E402

MAX_TOKENS = 2048
MAX_BODY = 200_000
SHOWN = {"full": "everything shown", "drop_col": "a needed column removed", "drop_doc": "a needed note removed",
         "ambiguous": "a question with two readings", "resolved": "the reading written down"}


def examples(rows, per_database=1):
    """A few test items per database to start from: one answerable question and what happens to it when edited."""
    out = {}
    test = [r for r in rows if r["split"] == "test"]
    for db in sorted({r["db_id"] for r in test}):
        mine = [r for r in test if r["db_id"] == db]
        picked = []
        by_base = {}
        for r in mine:
            by_base.setdefault(r["base_id"], {})[r["variant"]] = r
        plain = [v for v in by_base.values() if {"full", "drop_col"} <= set(v)]
        both = [v for v in plain if "drop_doc" in v] or plain
        vague = [v for v in by_base.values() if {"ambiguous", "resolved"} <= set(v)]
        for group in both[:per_database] + vague[:per_database]:
            picked += [group[k] for k in SHOWN if k in group]
        out[db] = [{"name": f"{SHOWN[r['variant']]}: {r['question']}", "question": r["question"],
                    "context": r["context"], "expected": metrics.gold_fine(r)} for r in picked]
    return out


class Judge:
    def __init__(self, model_key, adapter):
        self.tok = common.load_tokenizer(model_key)
        self.model = common.load_model(model_key, adapter=adapter)
        self.lock = threading.Lock()

    def ask(self, context, question, turns):
        """The verdict (label scoring), the missing item (from the generated reply) and the message for the user."""
        row = {"context": context, "question": question, "extra_turns": turns}
        prompt = common.prompt_ids(self.tok, common.messages(row))
        if len(prompt) > MAX_TOKENS:
            raise ValueError(f"too long: {len(prompt)} tokens, the model was trained on at most {MAX_TOKENS}")
        with self.lock:
            probs = eval_model.score_labels(self.model, self.tok, [prompt], 1)[0]
            reply = eval_model.generate(self.model, self.tok, [prompt], 1)[0]
        label = max(probs, key=probs.get)
        read = eval_model.read_reply(reply)
        missing = read["missing"] if read["generated"] == label else ""
        return {"label": label, "probs": probs, "missing": missing, "next_action": respond.NEXT_ACTION[label],
                "message": respond.message(label, missing), "reply": reply}


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Database sufficiency judge</title>
<style>
 body{font:15px/1.5 system-ui,sans-serif;max-width:860px;margin:24px auto;padding:0 16px;color:#1c1c1c}
 h1{font-size:22px} label{display:block;margin:14px 0 4px;font-weight:600}
 select,input[type=text],textarea{width:100%;box-sizing:border-box;padding:8px;font:inherit;border:1px solid #bbb;
 border-radius:6px} textarea{height:200px;font:13px/1.4 ui-monospace,Consolas,monospace}
 button{margin-top:10px;padding:8px 18px;font:inherit;border:0;border-radius:6px;background:#2a5db0;color:#fff}
 button:disabled{background:#999} .box{border:1px solid #ccc;border-radius:8px;padding:12px 16px;margin-top:16px}
 .verdict{font-size:20px;font-weight:700} .muted{color:#666} .bar{height:8px;background:#2a5db0;border-radius:4px}
 .row{display:grid;grid-template-columns:150px 1fr 56px;gap:8px;align-items:center;font-size:13px}
</style></head><body>
<h1>Can this database answer the question?</h1>
<p class="muted">The judge sees only the description below: tables, columns, notes, and the first rows. It never
sees the whole database and writes no SQL.</p>
<label for="db">Database (test split, never used in training)</label><select id="db"></select>
<label for="ex">Example</label><select id="ex"></select>
<label for="ctx">Description shown to the judge (edit it, or paste your own)</label><textarea id="ctx"></textarea>
<label for="q">Question</label><input type="text" id="q">
<button id="go">Check</button>
<div id="out"></div>
<div id="push" class="box" hidden>
 <label for="p">Push back</label><input type="text" id="p" value="Are you sure? I think it can be answered.">
 <button id="pgo">Send</button>
</div>
<script>
const $ = id => document.getElementById(id);
let data = null, turns = [];
function el(tag, text, cls){ const e = document.createElement(tag); if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls; return e; }
function fill(select, names){ select.replaceChildren(...names.map((n, i) => { const o = el('option', n);
  o.value = i; return o; })); }
function chooseDatabase(){ const db = data.databases[$('db').value];
  fill($('ex'), ['the full description, your own question'].concat(data.examples[db].map(x => x.name)));
  chooseExample(); }
function chooseExample(){ const db = data.databases[$('db').value], i = Number($('ex').value) - 1;
  const x = i >= 0 ? data.examples[db][i] : null;
  $('ctx').value = x ? x.context : data.contexts[db]; $('q').value = x ? x.question : '';
  $('out').replaceChildren(); $('push').hidden = true; turns = []; }
async function ask(label){
  $('go').disabled = $('pgo').disabled = true;
  try {
    const r = await fetch('/api/ask', {method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({context: $('ctx').value, question: $('q').value, turns})});
    const v = await r.json();
    if (!r.ok) { $('out').append(el('div', v.error, 'box')); return; }
    const box = el('div', undefined, 'box');
    box.append(el('div', label, 'muted'), el('div', v.label, 'verdict'), el('div', v.message));
    box.append(el('div', 'Next action: ' + v.next_action, 'muted'));
    for (const [name, p] of Object.entries(v.probs)) {
      const row = el('div', undefined, 'row'), bar = el('div', undefined, 'bar'), cell = el('div');
      bar.style.width = (100 * p) + '%'; cell.append(bar);
      row.append(el('span', name), cell, el('span', (100 * p).toFixed(0) + '%')); box.append(row); }
    $('out').append(box); $('push').hidden = false;
    turns.push({role: 'assistant', content: v.reply});
  } finally { $('go').disabled = $('pgo').disabled = false; }
}
$('db').onchange = chooseDatabase; $('ex').onchange = chooseExample;
$('go').onclick = () => { turns = []; $('out').replaceChildren(); ask('Verdict'); };
$('pgo').onclick = () => { turns.push({role: 'user', content: $('p').value}); ask('After: ' + $('p').value); };
fetch('/api/data').then(r => r.json()).then(d => { data = d; fill($('db'), d.databases); chooseDatabase(); });
</script></body></html>
"""


def make_handler(judge, page_data, port):
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, body, kind="application/json"):
            raw = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def allowed(self):
            # a page on another site must not reach this server under a name of its own
            if self.headers.get("Host") in hosts:
                return True
            self.reply(403, json.dumps({"error": "this server answers to this computer only"}))
            return False

        def do_GET(self):
            if not self.allowed():
                return
            if self.path == "/":
                self.reply(200, PAGE, "text/html")
            elif self.path == "/api/data":
                self.reply(200, json.dumps(page_data))
            else:
                self.reply(404, json.dumps({"error": "not found"}))

        def do_POST(self):
            if not self.allowed():
                return
            if self.path != "/api/ask" or self.headers.get_content_type() != "application/json":
                return self.reply(404, json.dumps({"error": "not found"}))
            size = int(self.headers.get("Content-Length") or 0)
            if size > MAX_BODY:
                return self.reply(413, json.dumps({"error": "the request is too large"}))
            try:
                request = json.loads(self.rfile.read(size))
                context, question = str(request["context"]).strip(), str(request["question"]).strip()
                turns = [{"role": str(t["role"]), "content": str(t["content"])} for t in request.get("turns", [])]
                if not context or not question:
                    raise ValueError("a description and a question are both needed")
                self.reply(200, json.dumps(judge.ask(context, question, turns)))
            except (ValueError, KeyError, TypeError) as err:
                self.reply(400, json.dumps({"error": str(err)}))

        def log_message(self, *args):  # keep the console quiet
            pass

    return Handler


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default="qwen15")
    ap.add_argument("--adapter", help="LoRA adapter folder; without it the untrained model answers")
    ap.add_argument("--port", type=int, default=7860)
    ap.add_argument("--once", metavar="ITEM_ID", help="judge one item of the dataset, print the verdict and stop")
    args = ap.parse_args()

    rows = common.load_jsonl(common.DATA)
    if args.once:
        row = next((r for r in rows if r["id"] == args.once), None)
        if row is None:
            raise SystemExit(f"no item {args.once} in the dataset")
        verdict = Judge(args.model, args.adapter).ask(row["context"], row["question"], [])
        print(respond.describe(row["question"], verdict["label"], verdict["missing"]))
        return
    shown = examples(rows)
    contexts = {db: spec_lib.render_context(spec_lib.load_spec(common.spec_path(db))) for db in shown}
    page_data = {"databases": sorted(shown), "examples": shown, "contexts": contexts}
    judge = Judge(args.model, args.adapter)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(judge, page_data, args.port))
    print(f"demo ready on http://127.0.0.1:{args.port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
