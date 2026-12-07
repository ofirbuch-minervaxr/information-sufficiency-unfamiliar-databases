"""Self-contained HTML label pages for the human raters (build plan Step 7).

Usage (from the repository root):
  python Code/data/make_label_page.py --set audit60              (items listed in Data/audit/audit60.json)
  python Code/data/make_label_page.py --set real60
Writes for each rater Data/audit/label_<rater>_<set>.html and sheet_<rater>_<set>.csv (a spreadsheet backup), plus
Data/audit/<set>_map.json (jid -> item id). Both raters get the same items in a different order. The page keeps
progress in the browser; "Download CSV" saves answers_<rater>_<set>.csv, which goes into Data/audit/.
The construction labels are not in any of these files.
"""
import argparse
import csv
import html
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402

AUDIT = common.ROOT / "Data" / "audit"
LABELS = [("ANSWERABLE", "1  Answerable"), ("AMBIGUOUS", "2  Ambiguous"),
          ("UNDERSPECIFIED", "3  Not answerable: a fact is missing"), ("NOT_PRESENT", "4  Not answerable: not there")]

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
 body{font:16px/1.45 system-ui,Segoe UI,Arial,sans-serif;max-width:1000px;margin:0 auto;padding:16px;color:#1b1b1b}
 pre{background:#f4f4f2;border:1px solid #ddd;border-radius:8px;padding:12px;white-space:pre-wrap;font-size:13.5px}
 .q{font-size:20px;font-weight:600;margin:14px 0}
 button{font:inherit;padding:9px 14px;margin:4px 6px 4px 0;border:1px solid #888;border-radius:8px;background:#fff;
        cursor:pointer}
 button.on{background:#1f4fd8;border-color:#1f4fd8;color:#fff}
 .bar{display:flex;gap:12px;align-items:center;flex-wrap:wrap}
 input[type=text]{font:inherit;padding:7px;width:100%;box-sizing:border-box;margin-top:8px}
 details{margin-bottom:12px}
</style></head><body>
<h2>__TITLE__</h2>
<details><summary><b>Label rules</b> (sections 1 to 4; use only these)</summary><pre>__RULES__</pre></details>
<div class="bar"><span id="progress"></span><button id="prev">&larr; Back</button><button id="next">Next &rarr;</button>
<button id="todo">First unlabelled</button><button id="save">Download CSV</button></div>
<pre id="context"></pre>
<div class="q" id="question"></div>
<div id="buttons"></div>
<label><input type="checkbox" id="unsure"> unsure (more than half a minute)</label>
<input type="text" id="note" placeholder="note (optional)">
<p>Keys: 1 to 4 to label, u for unsure, arrows to move.</p>
<script type="application/json" id="data">__DATA__</script>
<script>
const D = JSON.parse(document.getElementById('data').textContent);
const KEY = 'labels:' + D.rater + ':' + D.set;
const LABELS = __LABELS__;
let answers = {};
try { answers = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) {}
let i = 0;
const $ = id => document.getElementById(id);
const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(answers)); } catch (e) {} };
const entry = () => (answers[D.items[i].jid] ||= {label: '', unsure: false, note: ''});
function show() {
  const item = D.items[i], a = entry();
  const done = D.items.filter(x => answers[x.jid] && answers[x.jid].label).length;
  $('progress').textContent = 'Item ' + (i + 1) + ' of ' + D.items.length + ' (' + item.jid + '), labelled ' + done;
  $('context').textContent = item.context;
  $('question').textContent = item.question;
  $('buttons').replaceChildren(...LABELS.map(([value, text]) => {
    const b = document.createElement('button');
    b.textContent = text;
    b.className = a.label === value ? 'on' : '';
    b.onclick = () => choose(value);
    return b;
  }));
  $('unsure').checked = a.unsure;
  $('note').value = a.note;
}
function move(step) { i = Math.min(Math.max(i + step, 0), D.items.length - 1); show(); window.scrollTo(0, 0); }
function choose(value) { entry().label = value; keep(); if (i < D.items.length - 1) move(1); else show(); }
function firstTodo() {
  const k = D.items.findIndex(x => !(answers[x.jid] && answers[x.jid].label));
  i = k < 0 ? D.items.length - 1 : k;
  show();
}
const cell = s => '"' + String(s).replaceAll('"', '""') + '"';
function download() {
  const lines = ['rater,set,jid,label,reason,unsure,note'];
  for (const x of D.items) {
    const a = answers[x.jid] || {label: '', unsure: false, note: ''};
    const reason = a.label === 'UNDERSPECIFIED' || a.label === 'NOT_PRESENT' ? a.label : '';
    const label = reason ? 'NOT_ANSWERABLE' : a.label;
    lines.push([D.rater, D.set, x.jid, label, reason, a.unsure ? 1 : 0, a.note].map(cell).join(','));
  }
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob([lines.join('\\r\\n') + '\\r\\n'], {type: 'text/csv'}));
  link.download = 'answers_' + D.rater + '_' + D.set + '.csv';
  link.click();
}
$('prev').onclick = () => move(-1);
$('next').onclick = () => move(1);
$('todo').onclick = firstTodo;
$('save').onclick = download;
$('unsure').onchange = e => { entry().unsure = e.target.checked; keep(); };
$('note').oninput = e => { entry().note = e.target.value; keep(); };
document.addEventListener('keydown', e => {
  if (e.target.id === 'note' || e.ctrlKey || e.metaKey || e.altKey) return;
  if ('1234'.includes(e.key)) choose(LABELS[Number(e.key) - 1][0]);
  else if (e.key === 'u') { entry().unsure = !entry().unsure; keep(); show(); }
  else if (e.key === 'ArrowLeft') move(-1);
  else if (e.key === 'ArrowRight') move(1);
});
firstTodo();
</script></body></html>
"""


def rules():
    text = (common.ROOT / "Project Notes" / "05_Label_Rules.md").read_text(encoding="utf-8")
    return text[text.index("## 1."):text.index("## 5.")].strip()


def page(rater, set_name, items):
    data = json.dumps({"rater": rater, "set": set_name, "items": items}, ensure_ascii=False).replace("</", "<\\/")
    title = f"Labelling {set_name}: {rater}"
    return (PAGE.replace("__TITLE__", html.escape(title)).replace("__RULES__", html.escape(rules()))
            .replace("__LABELS__", json.dumps(LABELS)).replace("__DATA__", data))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", required=True, choices=["audit60", "real60"])
    ap.add_argument("--raters", default="ofir,gilad")
    args = ap.parse_args()

    chosen = common.read_json(AUDIT / f"{args.set}.json")
    source = common.ROOT / chosen["source"]
    records = {r["id"]: r for r in common.load_jsonl(source)}
    ids = list(chosen["ids"])
    random.Random(5).shuffle(ids)
    jid_map = {f"{args.set[0]}{n:02d}": item_id for n, item_id in enumerate(ids, start=1)}
    common.write_json(AUDIT / f"{args.set}_map.json", jid_map)
    items = [{"jid": jid, "context": records[i]["context"], "question": records[i]["question"]}
             for jid, i in jid_map.items()]
    for k, rater in enumerate(args.raters.split(",")):
        order = list(items)
        random.Random(100 + k).shuffle(order)
        (AUDIT / f"label_{rater}_{args.set}.html").write_text(page(rater, args.set, order), encoding="utf-8",
                                                              newline="\n")
        with open(AUDIT / f"sheet_{rater}_{args.set}.csv", "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["rater", "set", "jid", "label", "reason", "unsure", "note", "question",
                             "database information"])
            for x in order:
                writer.writerow([rater, args.set, x["jid"], "", "", "", "", x["question"], x["context"]])
        print(f"{common.rel(AUDIT / f'label_{rater}_{args.set}.html')} ({len(order)} items)")


if __name__ == "__main__":
    main()
