"""Fifty questions for two people to judge alone, as the five AI judges did, and the agreement between them.

Usage (from the repository root):
  python Code/top3/label_page.py make  --set test --raters ofir,gilad
  python Code/top3/label_page.py score --set test --raters ofir,gilad
`make` writes Data/audit/top3_<rater>.html, one page per person (open it in a browser, nothing to install). The page keeps
its answers in the browser; "Save my answers" downloads answers_<rater>_top3.csv, which goes into Data/audit/.
`score` needs at least one such file and writes Results/top3/<set>/agreement.json: how often two people agree, and the five
judges (their majority) and the system (its first answer) with each person, for two decisions: which answer fits best, and is
there a second one that also fits. "kappa": 0 = no better than chance, 1 = full agreement.
"""
import argparse
import csv
import itertools
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import common  # noqa: E402

AUDIT = common.ROOT / "Data" / "audit"
SAMPLE = {"clear": 20, "two_meanings": 20, "settled": 10}

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Which answer fits the question?</title>
<style>
 body{font:16px/1.5 system-ui,Segoe UI,Arial,sans-serif;max-width:900px;margin:0 auto;padding:16px;color:#1b1b1b;background:#fff}
 h1{font-size:19px;margin:6px 0}.muted{color:#5a5a5a}.q{font-size:23px;font-weight:650;margin:16px 0}
 .card{border:1px solid #c9c9c9;border-radius:10px;padding:10px 14px;margin:8px 0}
 .card.best{border:2px solid #1f4fd8;background:#f1f5ff}.card.also{border:2px solid #15803d;background:#f0faf3}
 .how{color:#1f4fd8}
 .res{font:14px ui-monospace,Consolas,monospace;margin:4px 0;overflow-wrap:anywhere}
 button{font:inherit;padding:7px 12px;margin:4px 6px 4px 0;border:1px solid #888;border-radius:8px;background:#fff;cursor:pointer;color:#1b1b1b}
 button.on{background:#1f4fd8;border-color:#1f4fd8;color:#fff}button.on2{background:#15803d;border-color:#15803d;color:#fff}
 pre{background:#f6f6f4;border:1px solid #ddd;border-radius:8px;padding:12px;white-space:pre-wrap;font-size:13px}
 summary{cursor:pointer}ul{margin:4px 0 10px;padding-left:22px;font-size:15px}
 .bar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:8px 0}
</style></head><body>
<h1>Which answer fits the question? <span class="muted" id="who"></span></h1>
<p class="muted">Work alone, and before you open the demo page: it shows the right answers. For each question mark the <b>one answer that fits best</b>. If another answer is also a
reasonable way to understand the question, mark it too. If no answer is right, press "None of them is right".</p>
<div class="bar"><button id="prev">Back</button><button id="next">Next</button><button id="todo">First open question</button>
<button id="save">Save my answers</button><span id="progress" class="muted"></span></div>
<div class="q" id="question"></div>
<details open><summary>Notes of this database</summary><ul id="notes" class="muted"></ul></details>
<div id="cards"></div>
<button id="none">None of them is right</button>
<details><summary>What the database holds</summary><pre id="context"></pre></details>
<script type="application/json" id="data">__DATA__</script>
<script>
const D = JSON.parse(document.getElementById('data').textContent), KEY = 'top3:' + D.rater;
let A = {}; try { A = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) {}
let i = 0; const $ = id => document.getElementById(id);
const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(A)); } catch (e) {} };
const el = (tag, text, cls) => { const e = document.createElement(tag); e.textContent = text; if (cls) e.className = cls; return e; };
const mine = () => (A[D.items[i].jid] ||= {best: '', also: []});
$('who').textContent = '(' + D.rater + ')';
function show() {
  const item = D.items[i], a = mine();
  const done = D.items.filter(x => A[x.jid] && A[x.jid].best).length;
  $('progress').textContent = 'Question ' + (i + 1) + ' of ' + D.items.length + ', answered ' + done;
  $('question').textContent = item.question; $('context').textContent = item.context;
  $('notes').replaceChildren(...item.notes.map(t => el('li', t)));
  $('cards').replaceChildren(...item.answers.map(x => {
    const card = el('div', '', 'card' + (a.best === x.letter ? ' best' : a.also.includes(x.letter) ? ' also' : ''));
    card.append(el('b', x.letter + '.  ' + x.describe), ...(x.how ? [el('div', '→ ' + x.how, 'how')] : []), el('div', 'Result: ' + x.result, 'res'));
    const best = el('button', 'Fits best', a.best === x.letter ? 'on' : '');
    best.onclick = () => { a.best = x.letter; a.also = a.also.filter(y => y !== x.letter); keep(); show(); };
    const also = el('button', 'Also reasonable', a.also.includes(x.letter) ? 'on2' : '');
    also.onclick = () => { if (a.best === x.letter) a.best = '';
      a.also = a.also.includes(x.letter) ? a.also.filter(y => y !== x.letter) : a.also.concat(x.letter); keep(); show(); };
    card.append(best, also); return card; }));
  $('none').className = a.best === 'NONE' ? 'on' : '';
}
const go = n => { i = Math.min(Math.max(n, 0), D.items.length - 1); show(); window.scrollTo(0, 0); };
$('prev').onclick = () => go(i - 1); $('next').onclick = () => go(i + 1);
$('todo').onclick = () => { const n = D.items.findIndex(x => !(A[x.jid] && A[x.jid].best)); if (n >= 0) go(n); };
$('none').onclick = () => { const a = mine(); a.best = a.best === 'NONE' ? '' : 'NONE'; a.also = []; keep(); show(); };
$('save').onclick = () => {
  const lines = ['jid,best,also'].concat(D.items.map(x => { const a = A[x.jid] || {best: '', also: []};
    return [x.jid, a.best, a.also.join(' ')].join(','); }));
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob([lines.join('\\n')], {type: 'text/csv'}));
  link.download = 'answers_' + D.rater + '_top3.csv'; link.click(); };
show();
</script></body></html>
"""


def pick(items, answers, seen=()):
    """The same fifty questions for everyone, drawn by chance among those with at least two different answers. Not the examples
    of the slides (`seen`, with or without the note that settles them): people already know what is right there."""
    known = {q.rsplit(":", 1)[0] for q in seen}
    rng, out = random.Random(20261224), []
    for kind, n in SAMPLE.items():
        ids = sorted(i["id"] for i in items if i["kind"] == kind and len(answers[i["id"]]["answers"]) > 1
                     and i["id"].rsplit(":", 1)[0] not in known)
        out += rng.sample(ids, min(n, len(ids)))
    rng.shuffle(out)
    return out


def make(items, answers, raters, differ):
    """`differ`: a few words on how each answer understands the question. The AI judges read the query instead."""
    slides = core.RESULTS / "examples.json"
    chosen = pick(items, answers, [e["id"] for e in common.read_json(slides)] if slides.exists() else [])
    by_id = {i["id"]: i for i in items}
    names = {q: f"q{k:02d}" for k, q in enumerate(chosen, 1)}
    common.write_json(AUDIT / "top3_map.json", {names[q]: q for q in chosen})
    for rater in raters:
        order = sorted(chosen, key=lambda q: random.Random(f"{rater}|{q}").random())
        page = []
        for q in order:
            found = answers[q]["answers"]
            page.append({"jid": names[q], "question": by_id[q]["question"], "context": by_id[q]["context"],
                         "notes": core.notes(by_id[q]["context"]),
                         "answers": [{"letter": letter, "describe": core.short(found[k]["describe"]), "how": differ[q][k] if q in differ else "", "result": core.plain(found[k]["preview"])}
                                     for letter, k in zip(core.LETTERS, core.shuffled(len(found), q, rater))]})
        data = core.dump({"rater": rater, "items": page}).replace("</", "<\\/")
        path = AUDIT / f"top3_{rater}.html"
        path.write_text(PAGE.replace("__DATA__", data), encoding="utf-8", newline="\n")
        print("wrote", common.rel(path), len(page), "questions")


def read_person(rater, names, answers):
    """question id -> (index of the best answer or None, was a second one also reasonable)."""
    path = AUDIT / f"answers_{rater}_top3.csv"
    if not path.exists():
        return {}
    out = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            q = names.get(r["jid"].strip())
            if q and r["best"].strip():
                order = core.shuffled(len(answers[q]["answers"]), q, rater)
                best = r["best"].strip().upper()
                out[q] = (None if best == "NONE" else order[core.LETTERS.index(best)], bool(r["also"].strip()))
    return out


def compare(a, b, options):
    """`options`: how many choices each question offers. The answers of two questions have nothing to do with each other, so for
    "which is best" chance is a blind choice (core.blind_choice_kappa); Cohen's usual kappa is stored beside it."""
    both = sorted(set(a) & set(b))
    best = [[str(x[q][0]) for x in (a, b)] for q in both]
    return {"questions": len(both),
            "best answer": {"agree": sum(x == y for x, y in best) / len(both), "kappa": core.blind_choice_kappa(best, [options[q] for q in both]),
                            "cohen_kappa": core.cohen(*zip(*best))},
            "a second answer also fits": {"agree": sum(a[q][1] == b[q][1] for q in both) / len(both),
                                          "kappa": core.cohen([a[q][1] for q in both], [b[q][1] for q in both])}}


def score(answers, decisions, raters, folder):
    names = common.read_json(AUDIT / "top3_map.json")
    people = {r: read_person(r, names, answers) for r in raters}
    people = {r: p for r, p in people.items() if p}
    if not people:
        sys.exit("No answers yet: each person opens Data/audit/top3_<name>.html, and saves the file into Data/audit/.")
    options = {q: len(answers[q]["answers"]) + 1 for q in names.values()}      # one more: "None of them is right"
    system = {q: (decisions[q]["order"][0], decisions[q]["two_meanings"]) for q in names.values()}
    judges = {q: (core.rank(decisions[q]["counts"])[0], core.split_vote(decisions[q]["counts"])) for q in names.values()}
    result = {f"{who} (AI) and {r}": compare(ai, p, options) for r, p in people.items() for who, ai in (("five judges", judges), ("system", system))}
    done = sorted(people)
    for a, b in itertools.combinations(done, 2):
        result[f"{a} and {b}"] = compare(people[a], people[b], options)
    if len(done) < 2:
        result["between two people"] = "not measured yet: only one person has answered"
    common.write_json(folder / "agreement.json", result)
    for pair, r in result.items():
        print(pair, core.dump(r))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["make", "score"])
    ap.add_argument("--set", default="test")
    ap.add_argument("--raters", default="ofir,gilad")
    args = ap.parse_args()
    folder = core.RESULTS / args.set
    answers = {r["id"]: r for r in common.load_jsonl(folder / "answers.jsonl")}
    if args.what == "make":
        words = folder / "differences.jsonl"
        differ = {r["id"]: r["says"] for r in common.load_jsonl(words)} if words.exists() else {}
        make(core.load_items(args.set), answers, args.raters.split(","), differ)
    else:
        decisions = {r["id"]: r for r in common.load_jsonl(folder / "decisions.jsonl")}
        score(answers, decisions, args.raters.split(","), folder)


if __name__ == "__main__":
    main()
