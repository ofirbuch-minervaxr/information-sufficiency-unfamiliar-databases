"""The slides about the closest-answer system, in the design of our earlier decks: Slides/Final/closest-answer.pptx and .pdf, and
closest-answer-short.pptx and .pdf, ten of the same slides for six minutes.

Usage (from the repository root):
  python Code/top3/build_slides.py [--browser <path of Edge or Chrome>] [--preview <folder for one picture per slide>]
Every number is read from Results/top3/. The examples are picked in Results/top3/examples.json.
"""
import argparse
import html
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "slides"))
import core  # noqa: E402
import common  # noqa: E402
import deck_kit as kit  # noqa: E402
import demo  # noqa: E402
import evaluate  # noqa: E402
import run  # noqa: E402

OUT = common.ROOT / "Slides" / "Final"
FIG = common.ROOT / "Visuals" / "result_figures"
THEME = common.ROOT / "Slides" / "Proposal" / "Information Sufficiency in Unfamiliar Databases.pptx"
GREEN, ORANGE, RED, GREY, BLUE = "047857", "B45309", "B91C1C", "64748B", "2563EB"
OLD, NEW = "existing: one answer", "new system"


def sign_sentence(rule):
    """When a question gets the mark, in words, from the rule in config.json."""
    say = {"judges_who_chose_another": lambda k: "the five judges are split" if k == 2 else "one of the judges chooses another answer",
           "judges_who_accept_a_second_answer": lambda k: ("at least one judge finds" if k == 1 else f"at least {k} judges find")
           + " a second answer reasonable too",
           "interim_judge_at_least": lambda _: "our interim model finds two meanings",
           "trained_writer_at_least": lambda _: "the writer we trained finds two meanings",
           "average_of_both_at_least": lambda _: "our interim model and our new writer together find two meanings"}
    return "The mark appears when " + ", or when ".join(say[sign](k) for sign, k in rule.items())


def read(name, default=None):
    path = core.RESULTS / name
    return common.read_json(path) if path.exists() else default


def short_name(model):
    """The name people know, without the words that say how a copy was packed."""
    name = model["id"].split("/")[-1]
    for part in ("-unsloth", "-bnb-4bit", "-Instruct", "-instruct", "-it", "-2512"):
        name = name.replace(part, "")
    return name.replace("gemma", "Gemma")


class Numbers:
    """Everything the slides quote, read from the stored results."""

    def __init__(self):
        self.config = common.read_json(HERE / "config.json")
        self.models = common.read_json(common.CONFIGS / "models.json")
        self.m = read("test/metrics.json")
        self.s, self.n, self.total = self.m["strict"], self.m["strict"][NEW]["n"], self.m["questions"]
        self.old3 = self.m["several_answers"]      # the existing model with up to three answers: its best prompt on the development questions
        self.failures = read("test/failures_counts.json")
        self.examples = read("examples.json", [])
        self.views = {v["id"]: v for v in demo.stored("test", self.config)}
        self.answers = {r["id"]: r for r in common.load_jsonl(core.RESULTS / "test" / "answers.jsonl")}
        self.databases = len({v["db"] for v in self.views.values()})
        self.real = read("real_questions.json") or read("student_club/metrics.json")      # questions that people wrote: all sets, or the first one
        self.second = read("test_second/metrics.json")
        self.audit = read("audit/agreement.json")
        # two people who judged the same questions: {"questions", "best answer": {"agree", "kappa"}, ...}, or None
        self.people = next((v for k, v in (read("test/agreement.json") or {}).items() if "AI" not in k and isinstance(v, dict)), None)
        self.training = read("writer_training.json")
        self.rounds = read("rounds.json")     # the words; the numbers come from the stored measurement of each round
        for r in self.rounds["rounds"]:
            r["first_right"] = read(r["file"])["val"]["judges_and_panels"][r["row"]]["first_right"]
        self.left_out = left = self.rounds.get("left_out")
        if left:
            counts = read(left["decision"])["first answers right"]["real_val"]
            left["changed"] = left["changed"].format(more=self.training["round_4"]["written_by_people"], of=counts["questions"],
                                                     now=counts["with the new writer"], before=counts["before"])
            left["first_right"] = read(left["file"])["val"]["judges_and_panels"][left["row"]]["first_right"]

    def pct(self, system, kind, field, rule="strict"):
        return f"{self.m[rule][system][kind][field]:.0f}%"


def banner(s, text, y=6.05, size=22):
    s.card(0.9, y, 11.55, 0.95, [text], size, fill=kit.AMBER, anchor="middle", align="center")


def stack(s, texts, y=1.6, h=1.0, gap=0.2, size=24):
    for k, text in enumerate(texts):
        s.card(0.9, y + k * (h + gap), 11.55, h, [text], size, anchor="middle", align="center")


def big(s, x, w, number, text, colour, y=1.8, h=2.7):
    s.card(x, y, w, h, [], fill=colour)
    s.text(x, y + 0.12, w, 1.35, number, 60, kit.WHITE, True, "center", "middle")
    s.text(x + 0.2, y + 1.45, w - 0.4, h - 1.5, text, 20, kit.WHITE, False, "center", "top")


def source(s, text):
    s.text(0.9, 7.03, 11.55, 0.35, text, 11, "DCEBFA", align="center", anchor="middle")


# ---------------------------------------------------------------- the talk, one idea per slide

def cover(n):
    s = kit.Slide("The closest answer, and up to two more", kind="cover")
    s.text(0.9, 2.0, 11.55, 1.0, "“Who is our largest customer?”", 40, bold=True, align="center")
    s.text(0.9, 3.3, 11.55, 1.6, "What should a computer do when a question about a database can mean more than one thing?",
           30, align="center")
    s.text(0.9, 6.2, 11.55, 0.5, "Gilad Kogan and Ofir Buchshtab · LLM course, Holon Institute of Technology · "
                                 "Final presentation, January 2027", 16, align="center")
    return s


def example_slide(n, key, title):
    """One stored test question: what the existing model said, what the new system shows, and what was right."""
    s = kit.Slide(title)
    e = next(e for e in n.examples if e["use"] == key)
    v = n.views[e["id"]]
    s.card(0.9, 1.4, 11.55, 0.95, [f"**“{v['question']}”**"], 24, anchor="middle", align="center")
    old, two = v["old"], len(v["gold"]) > 1
    s.card(0.9, 2.55, 3.75, 0.6, ["Existing model"], 20, color=kit.WHITE, fill=GREY, anchor="middle", align="center", bold=True)
    s.card(0.9, 3.2, 3.75, 2.65, [f"**{old['result'] or 'the query did not run'}**", e.get("old", old["says"]),
                                 ("✓ one of the two meanings" if two else "✓ right") if old["right"] else "✗ wrong"], 17, anchor="top")
    s.card(4.85, 2.55, 7.6, 0.6, ["New system" + ("   ⚠ can mean more than one thing" if v["mark"] else "")], 20,
           color=kit.WHITE, fill=BLUE, anchor="middle", align="center", bold=True)
    says = e.get("new", [a["how"] or a["says"] for a in v["answers"]])      # the few words that say how the answers differ
    rows = [["", "Answer", "What it means", "Votes", ""]] + [
        [str(k + 1), f"**{a['result']}**", say, str(a["votes"]), "✓" if a["right"] else "✗"]
        for k, (a, say) in enumerate(zip(v["answers"], says))]
    s.table(4.85, 3.2, 7.6, rows, [0.35, 1.9, 4.0, 0.7, 0.45], 17 if max(map(len, says)) <= 62 else 15, row_h=0.62)
    banner(s, e["say"])
    votes = [a["votes"] for a in v["answers"]]
    source(s, f"Stored test question {e['id']}" + (" · our trained model’s answer stays first unless four of the five judges agree "
                                                   "on another one" if votes and votes[0] < max(votes) else ""))
    return s


def problem(n):
    return example_slide(n, "problem", "The problem: one question, two meanings")


def changed(n):
    s = kit.Slide("What changed since the interim")
    for x, head, body, colour in (
            (0.9, "Interim", ["The model says: can this question be answered, or not?", "It writes no answer itself."], GREY),
            (6.85, "Now", ["The system answers: the closest answer, and up to two more.",
                           "A mark tells the user that the question can mean more than one thing."], BLUE)):
        s.card(x, 1.7, 5.6, 1.1, [head], 34, color=kit.WHITE, fill=colour, anchor="middle", align="center", bold=True)
        s.card(x, 2.95, 5.6, 2.7, body, 24, anchor="middle", align="center")
    banner(s, "Same databases, same test questions, same rule: test topics are never seen in training")
    return s


def existing_fails(n):
    f = n.failures
    s = kit.Slide(f"The existing model falls short on {f['not_fully_answered']} of {f['questions']} questions")
    s.image(0.9, 1.45, 11.55, 4.4, FIG / "top3_failures.png")
    top = max(f["types"].values(), key=lambda t: t["all"])
    banner(s, f"The largest group ({top['all']}): the question has two meanings, and the user is shown only one"
           if top is f["types"]["one_of_two_meanings"] else f"The largest group ({top['all']}): {top['meaning'].lower()}")
    source(s, "Questions that Qwen2.5-Coder-7B, asked for one answer, did not fully answer, by reason (test set)")
    return s


def five_steps(n):
    """The visual abstract: the five steps, and what happened to one real test question in each of them."""
    e = next((e for e in n.examples if e["use"] == "steps"), next(e for e in n.examples if e["use"] == "problem"))
    v, row = n.views[e["id"]], n.answers[e["id"]]
    written = sum(len(a["sources"]) for a in row["answers"]) + len(row["failed"])
    votes = [str(a["votes"]) for a in v["answers"]]
    s = kit.Slide("The new system in five steps")
    s.card(0.9, 1.35, 11.55, 0.8, [f"**“{v['question']}”**"], 24, anchor="middle", align="center")
    steps = [("1. Write", "The existing model and the one we trained write queries, one for each meaning", [f"{written} queries"]),
             ("2. Run", "Every query runs on the database. Broken ones are thrown out",
              [f"{len(row['failed'])} did not run" if row["failed"] else "all of them ran"]),
             ("3. Merge", "Queries with the same result become one answer", [f"{len(row['answers'])} different answers"]),
             ("4. Vote", "Five AI judges each pick the best answer, alone", ["votes: " + ", ".join(votes)]),
             ("5. Show", "Our trained model’s answer first, unless 4 judges agree on another; up to two more; a mark"
              if n.config.get("first") else "Most votes first, up to two more, and a mark if there is more than one meaning",
              [f"{k}. {a['result']}" for k, a in enumerate(v["answers"], 1)] + (["⚠ marked"] if v["mark"] else []))]
    w, gap = 2.08, 0.285
    for k, (head, body, example) in enumerate(steps):
        x = 0.9 + k * (w + gap)
        s.card(x, 2.35, w, 0.65, [head], 22, color=kit.WHITE, fill=BLUE, anchor="middle", align="center", bold=True)
        s.card(x, 3.05, w, 1.6, [body], 15, anchor="middle", align="center")
        s.card(x, 4.75, w, 1.15, example, 13 if len(example) > 2 else 18, fill="DCEBFA", anchor="middle", align="center", bold=True)
        if k < 4:
            s.text(x + w - 0.09, 3.5, gap + 0.18, 0.7, "→", 24, align="center", anchor="middle")
    banner(s, "One graphics card, only open models, one command")
    source(s, f"In light blue: what really happened to test question {e['id']}")
    return s


def judges(n):
    s = kit.Slide("Five judges, each from another maker")
    right = n.m["judges"]["first answer right when only they vote"]
    rows = [["Judge", "Made by", "Right alone"]] + [[short_name(n.models[j]), n.models[j]["made_by"], f"{right['alone'][j]:.0f}%"] for j in n.config["judges"]]
    s.table(0.9, 1.6, 6.9, rows, [2.75, 2.45, 1.7], 18, row_h=0.62)
    s.card(8.0, 1.6, 4.45, 3.72, ["**Each judge works alone.**", "The answers come in another order for every judge.",
                                  "No judge is told who wrote an answer, or which one is from the existing model.",
                                  "A judge sees the question, the database, the query and its result."], 20, anchor="middle")
    banner(s, "Five votes, so no single model decides which answer comes first")
    source(s, f"Right alone: the first answer is right when only this judge votes ({n.total} test questions). Groups of three judges: "
              f"{right['three']:.0f}% on average. All five: {right['all']:.0f}%")
    return s


def bars(s, groups, base=5.35, full=2.85):
    """Pairs of bars, before and after, with the score above and the name below; the height is the score out of 100."""
    width = 11.55 / len(groups)
    for g, (name, before, after) in enumerate(groups):
        middle = 0.9 + (g + 0.5) * width
        for x, value, colour, label in ((middle - 2.2, before, "94A3B8", "before"), (middle + 0.1, after, BLUE, "after training")):
            h = full * value / 100
            s.text(x, base - h - 0.68, 2.1, 0.65, f"{value:.0f}%", 34, kit.WHITE, True, "center", "bottom")
            s.card(x, base - h, 2.1, h, [], fill=colour)
            s.text(x, base + 0.02, 2.1, 0.36, label, 14, "DCEBFA", False, "center")
        s.text(middle - width / 2, 1.3, width, 0.45, name, 20, kit.WHITE, True, "center")


def trained_writer(n):
    s = kit.Slide("We trained our own models to write queries")
    pairs = [("Small model (Qwen2.5-1.5B)", "small model, untrained", "small model, trained by us"),
             ("Big model (Qwen2.5-Coder-7B)", OLD, "big model, trained by us")]
    pairs = [p for p in pairs if p[2] in n.s]
    bars(s, [(name, n.s[a]["overall"]["first_right"], n.s[b]["overall"]["first_right"]) for name, a, b in pairs])
    t = n.training
    inside = [name for model, name in (("w15", "small"), ("w7", "big")) if any(d["model"] == model for d in n.config["drafts"])]
    who = "The trained models now write" if len(inside) == 2 else f"The {inside[0]} one now writes"
    banner(s, f"{t['questions']:,} practice questions on {t['databases']} other databases. {who} for our system")
    source(s, f"First answer right, {n.total} test questions · LoRA training, {t['minutes']} minutes for the small model"
           + (f", {t['minutes_big']} for the big one" if len(pairs) > 1 else "") + ", on one graphics card")
    return s


def cycles(n):
    s = kit.Slide("We improved it step by step")
    rows = [["", "What we saw", "What we changed", "First answer right"]]
    rows += [[r["name"], r["saw"], r["changed"], f"{r['first_right']:.0f}%"] for r in n.rounds["rounds"]]
    final, left = len(rows) - 1, n.left_out
    if left:      # after the test: it is better on our own questions, but not on the questions that it was made for
        rows.append([left["name"], left["saw"], left["changed"], f"{left['first_right']:.0f}%"])
    s.table(0.9, 1.45, 11.55, rows, [1.7, 4.0, 4.15, 1.7], 17 if not left else 16, highlight=[final], row_h=0.82 if not left else 0.76)
    total, (one, five) = n.rounds["questions"], [round(r["first_right"] * n.rounds["questions"] / 100) for r in n.rounds["rounds"][-2:]]
    source(s, f"Measured on {total} development questions, never on the test questions"
           + (f". Round 3 and Final: {one} and {five} right, too close to call. “Five judges” was decided before we saw this" if five <= one else ""))
    return s


def measured(n):
    s = kit.Slide("How we measured")
    stack(s, [f"**{n.total} test questions** on {n.databases} databases that no model was trained on: {n.n['clear']} clear, "
              f"{n.n['settled']} settled by a note, {n.n['two_meanings']} with two meanings",
              "**Right** means: the same rows as the correct query, also on at least 8 of 10 larger copies of the data",
              "**Fair**: the existing model may also show up to three answers, with the prompt that suited it best",
              "All choices were made on other questions. The test ran once"], y=1.55, h=0.98, gap=0.15, size=20)
    return s


def main_result(n):
    s = kit.Slide("The user finds the right meaning more often")
    s.image(0.9, 1.4, 11.55, 4.55, FIG / "top3_main.png")
    d = n.s["differences"]["meaning shown, new minus existing several answers"]
    banner(s, f"Up to three answers on both sides: {n.pct(n.old3, 'overall', 'found')} → {n.pct(NEW, 'overall', 'found')} "
              f"over all {n.total} questions")
    source(s, f"95% interval of the difference between the orange and the blue bars, all questions: {d[0]:+.0f} to {d[1]:+.0f} points")
    return s


def fixed_broken(n):
    c = n.s["differences"]["first answer, new minus existing"]
    s = kit.Slide("What got better, and what got worse")
    big(s, 0.9, 3.65, str(c["fixed"]), "first answers were wrong and are now right", GREEN)
    big(s, 4.85, 3.65, str(c["broken"]), "first answers were right and are now wrong", RED)
    big(s, 8.8, 3.65, f"{c['questions'] - c['fixed'] - c['broken']}", "stayed the same", GREY)
    s.card(0.9, 4.75, 11.55, 1.1, [f"The first answer alone is right in {n.pct(NEW, 'overall', 'first_right')} of the questions, "
                                  f"before {n.pct(OLD, 'overall', 'first_right')}"], 24, anchor="middle", align="center")
    lo, hi = c["interval_95"]
    banner(s, "One answer against one answer: " + ("a real improvement" if lo > 0 else "too close to call" if hi > 0 else "worse"))
    source(s, f"{c['questions']} test questions; 95% interval of the difference {lo:+.1f} to {hi:+.1f} points")
    return s


def the_mark(n):
    marks = n.m["two_meanings_mark"]
    s = kit.Slide("The mark: “this can mean more than one thing”")
    rows = [["", "Two meanings, and marked", "One meaning, but marked", "Mark is right when shown"],
            ["Existing model", "0 (it never says so)", "0", "-"]]
    for name, label in (("judges split 3-2 or wider", "The five judges are split"), ("interim judge (T1)", "Our interim model"),
                        ("new system", "New system")):
        if name.startswith("judges") and n.config["mark"] == {"judges_who_chose_another": 2}:
            continue        # the new system uses exactly this sign: one row is enough
        r = marks[name]["against clear and settled"]
        rows.append([label, f"{r['marked_right']} of {r['of']}", f"{r['marked_wrong']} of {r['clear_questions']}",
                     f"{r['precision']:.0f}%" if r["marked_right"] + r["marked_wrong"] else "-"])
    s.table(0.9, 1.6, 11.55, rows, [3.3, 2.9, 2.75, 2.6], 20, highlight=[len(rows) - 1], row_h=0.8)
    text = sign_sentence(n.config["mark"])
    banner(s, text, size=22 if len(text) < 78 else 20 if len(text) < 95 else 18)
    return s


def good_example(n):
    return example_slide(n, "good", "An example that got better")


def bad_example(n):
    return example_slide(n, "bad", "An example where the new system fails")


def real_sentence(d):
    """What the real questions show, in one sentence that follows the intervals and not our hopes."""
    (lo, hi), one, several = d["first answer, new minus existing"]["interval_95"], *(d[f"meaning shown, new minus existing {k}"] for k in ("one answer", "several answers"))
    if lo > 0:
        return "The first answer is right more often here too"
    first = "The first answer is right less often here" if hi < 0 else "First answer: no clear difference here"
    return first + (". The right answer is shown more often" if several[0] > 0 else
                    ". The right answer is shown more often than with one answer" if one[0] > 0 else "")


def real_questions(n):
    s = kit.Slide("Questions that real people wrote")
    r, k, sets = n.real["strict"], n.real["questions"], n.real.get("databases", 1)
    rows = [["", "First answer right", "Right answer shown", "Answers shown"]]
    for name, label in ((OLD, "Existing model, one answer"), (n.old3, "Existing model, up to three answers"),
                        ("big model, trained by us", "The same model after our training, alone"), (NEW, "New system")):
        rows.append([label, f"{r[name]['overall']['first_right']:.0f}%", f"{r[name]['overall']['found']:.0f}%",
                     f"{r[name]['answers_shown']:.1f}"])
    s.table(0.9, 1.6, 11.55, rows, [5.0, 2.3, 2.4, 1.85], 20, highlight=[4], row_h=0.76)
    lo, hi = r["differences"]["first answer, new minus existing"]["interval_95"]
    wrong = 100 - r[NEW]["overall"]["first_right"]
    text = real_sentence(r["differences"]) + (f", but {wrong:.0f}% are still wrong" if wrong > 40 else "")
    banner(s, text, size=22 if len(text) < 78 else 20)
    source(s, f"{k} questions of BIRD, " + (f"{sets} real databases" if sets > 1 else "database student_club") + " (CC BY-SA 4.0); right = the same rows on the real database; "
              f"first answers, new minus existing: 95% interval {lo:+.1f} to {hi:+.1f} points")
    return s


def agreement(n):
    j = n.m["judges"]
    s = kit.Slide("Do the judges agree?")
    rows = [["Who", "On what", "Agree", "Kappa"],
            ["The five AI judges", "which answer is best", f"{100 * j['best answer']['pairs_that_agree']:.0f}%",
             f"{j['best answer']['kappa']:.2f}"]]
    if n.audit:
        a = n.audit
        rows.append(["Our mark and one person", f"more than one meaning? ({a['questions']} older questions)", f"{100 * a['agree']:.0f}%",
                     f"{a['kappa']:.2f}"])
    pair = n.people
    rows.append(["Two people", "which answer is best"] + ([f"{100 * pair['best answer']['agree']:.0f}%",
                f"{pair['best answer']['kappa']:.2f}"] if pair else ["not yet", "not yet"]))
    s.table(0.9, 1.75, 11.55, rows, [3.4, 5.0, 1.5, 1.65], 20, row_h=0.85)
    if not pair:
        banner(s, "The page for 50 questions is ready. Two of us still have to fill it in, each alone")
    if n.audit and n.audit["interval_95"][0] <= 0:
        s.text(0.9, 1.75 + 0.85 * len(rows) + 0.12, 11.55, 0.5, f"{n.audit['questions']} questions are too few to say how well the mark agrees with a person: "
               f"the kappa could be {n.audit['interval_95'][0]:.2f} to {n.audit['interval_95'][1]:.2f}", 18, align="center", anchor="middle")
    source(s, "Kappa: 0 = no better than chance, 1 = full agreement. For “which answer is best”, chance is a blind choice among the answers")
    return s


WRITER = {"qwen25coder7/one_answer": "the existing model writes too", "qwen25coder7/meanings": "it is asked for different meanings", "w15/trained_writer": "our trained small model writes too",
          "w7/trained_writer_notes": "our trained model writes too",
          "w7/trained_writer_notes_two": "it also has to give two meanings"}
PROMPTS = {"one_answer": "Existing model, one answer", "one_answer_x8": "Existing model, asked 8 times", "three_answers": "Existing model, three answers",
           "three_answers_notes": "Existing model, three answers", "meanings": "Existing model, up to three meanings",
           "trained_writer": "The model we trained", "trained_writer_notes": "The model we trained"}


def each_part(n):
    s = kit.Slide("What each part adds")
    rows = [["", "First answer right", "User’s meaning shown", "Both meanings shown"]]
    parts = [(OLD, "Existing model, one answer"), ("big model, trained by us", "The same model after our training, alone")]
    parts += [(name, f"+ {WRITER[name.split(' + ')[-1].split(': ')[-1]]}") for name in n.s if name.startswith("no judges")]
    parts = [p for p in parts if p[0] in n.s] + [(NEW, "+ five judges choose (the new system)")]
    for name, label in parts:
        rows.append([label, n.pct(name, "overall", "first_right"), n.pct(name, "overall", "found"),
                     n.pct(name, "two_meanings", "all_found")])
    s.table(0.9, 1.45, 11.55, rows, [5.2, 2.1, 2.25, 2.0], 20, highlight=[len(rows) - 1], row_h=0.68)
    old, trained, new = (n.s[k]["overall"]["first_right"] if k in n.s else 0 for k in (OLD, "big model, trained by us", NEW))
    if 2 * (trained - old) > new - old:
        banner(s, "Most of the gain comes from our training. The judges add a little")
    source(s, f"{n.total} test questions; both meanings: the {n.n['two_meanings']} questions that have two")
    return s


def limits(n):
    s = kit.Slide("Limits, and what comes next")
    left, two = n.m["still_missing"]["first answer wrong"], n.people
    lost = left["a right query was lost when equal answers were joined"]
    alone, before = (n.real["strict"][k]["overall"]["first_right"] if n.real else 0 for k in ("big model, trained by us", OLD))
    for x, head, body in ((0.9, "Limits", [f"{left['questions']} first answers are still wrong. In {left['nobody wrote a right answer']} of them "
                                           "no model wrote the right query",
                                           "Most databases are small and written by us" + ("" if alone >= before else
                                           f". On real questions our training alone made the model weaker: {before:.0f}% before, {alone:.0f}% after"),
                                           "A new question takes two to five minutes on one card",
                                           f"Only two people judged the answers, on {two['questions']} questions" if two else
                                           "Two people have not judged the answers yet"]),
                          (6.85, "Next", ["More people judge more questions" if two else "Two of us judge 50 questions, each alone",
                                          "Train on more questions that have two meanings",
                                          *(["Compare answers on more rows before joining them"] if lost else []),
                                          "Ask the user one short question instead of showing three answers",
                                          f"A better writer for real databases. Training on {n.training['round_4']['written_by_people']:,} real questions did not help" if n.left_out else
                                          "Train on questions that real people wrote, too" if alone < before else "More real databases"])):
        s.card(x, 1.6, 5.6, 0.85, [head], 28, color=kit.WHITE, fill=BLUE, anchor="middle", align="center", bold=True)
        s.card(x, 2.6, 5.6, 3.9, ["• " + b for b in body], 21 if sum(map(len, body)) < 240 else 20, anchor="middle")
    return s


def the_end(n):
    s = kit.Slide("In one sentence")
    s.card(0.9, 2.0, 11.55, 2.8, ["When a question can mean more than one thing, showing up to three checked answers and "
                                  "saying so helps the user more than one confident answer."], 32, anchor="middle", align="center")
    s.text(0.9, 5.4, 11.55, 0.8, "Questions?", 36, align="center")
    return s


# ---------------------------------------------------------------- for questions

def backup_table(n):
    s = kit.Slide("Backup: the full table")
    labels = {OLD: "Existing model (Qwen2.5-Coder-7B), one answer",
              "existing: one answer, notes repeated": "Existing model, one answer, the notes repeated",
              "existing: three answers": "Existing model, three answers",
              "existing: three answers, notes repeated": "Existing model, three answers, the notes repeated",
              "existing: up to three meanings": "Existing model, up to three meanings",
              "existing: asked 8 times, the most frequent answers": "Existing model, asked 8 times, the most frequent",
              "interim writer: one answer": "Interim writer (Phi-4-mini), one answer",
              "small model, untrained": "Small model (Qwen2.5-1.5B), untrained",
              "small model, trained by us": "Small model, trained by us",
              "big model, trained by us": "Existing model, trained by us", NEW: "**New system**",
              "all candidates (upper limit)": "All answers, before the judges choose (limit)"}
    rows = [["", "First right: clear", "settled", "two", "Meaning shown: clear", "settled", "two", "Both", "Shown"]]
    for name, label in labels.items():
        if name not in n.s:
            continue
        r = n.s[name]
        rows.append([label + (" *" if name == n.old3 else "")] + ["-" if f == "first_right" and name.startswith("all") else f"{r[k][f]:.0f}" for f in ("first_right", "found") for k in ("clear", "settled", "two_meanings")]
                    + [f"{r['two_meanings']['all_found']:.0f}", f"{r['answers_shown']:.1f}"])
    s.table(0.6, 1.4, 12.15, rows, [4.3, 1.15, 0.9, 0.75, 1.35, 0.9, 0.75, 0.75, 0.8], 13, highlight=[len(rows) - 2], row_h=0.37)
    s.text(0.6, 6.45, 12.15, 0.95, f"Percent of {n.n['clear']} clear, {n.n['settled']} settled and {n.n['two_meanings']} "
           "two-meaning questions. “First right” on a two-meaning question: one of its two meanings. "
           "* The best way to ask the existing model on the development questions, so the main comparison uses it.", 13)
    return s


def backup_strict(n):
    s = kit.Slide("Backup: when is an answer right?")
    stack(s, ["It returns the same rows as the correct query. Extra columns and repeated rows are no mistake",
              "Our databases are small, so a wrong query can be right by luck. So it must also be right on at least 8 of 10 "
              "larger copies with other values"], y=1.45, h=0.95, gap=0.15, size=20)
    trained = "big model, trained by us"
    rows = [["First answer right", "Existing model", "After our training, alone", "New system"]]
    rows += [[label] + [n.pct(name, "overall", "first_right", rule) if name in n.m[rule] else "-" for name in (OLD, trained, NEW)]
             for rule, label in (("simple", "On the real database only"), ("strict", "Also on the copies (our rule)"),
                                 ("soft", "Our rule, but one right column is enough"))]
    s.table(0.9, 3.75, 11.55, rows, [4.8, 2.1, 2.75, 1.9], 19, highlight=[2], row_h=0.62)
    source(s, f"{n.total} test questions. One right column is enough: the room without its hotel counts too")
    return s


def backup_habit(n):
    s = kit.Slide("Backup: does it read the note, or guess by habit?")
    usual, other = n.s, n.second["strict"]
    rows = [["First answer right", "Our usual note", "A note for the other meaning"]]
    for name, label in ((OLD, "Existing model, one answer"), ("small model, trained by us", "Small model, trained by us"),
                        ("big model, trained by us", "Existing model, trained by us"), (NEW, "New system")):
        if name in usual and name in other:
            rows.append([label] + [f"{t[name]['settled']['first_right']:.0f}%" for t in (usual, other)])
    s.table(0.9, 1.6, 11.55, rows, [5.0, 2.9, 3.65], 20, highlight=[len(rows) - 1], row_h=0.72)
    lost = {name: usual[name]["settled"]["first_right"] - other[name]["settled"]["first_right"] for name in (OLD, NEW)}
    s.card(0.9, 5.4, 11.55, 1.55, ["In our data the note points to the first of the two meanings, so a model could be right by habit. "
                                  f"So we asked the same {n.second['questions']} test questions again, with a note for the other meaning.",
                                  f"Part of it is habit: the existing model loses {lost[OLD]:.0f} points, the new system {lost[NEW]:.0f}."
                                  if min(lost.values()) > 0 else ""], 18, anchor="middle", align="center")
    return s


def backup_judges_help(n):
    s = kit.Slide("Backup: where do the five judges help?")
    rows, gains = [["First answer right", "Without judges", "With judges", "Fixed", "Broken", "95% interval"]], []
    for m, label in ((n.m, f"Our {n.total} test questions"), (n.real, f"{n.real['questions']} questions that people wrote"),
                     (n.second, f"{n.second['questions']} questions with a note for the other meaning")):
        g = evaluate.judges_gain(m)
        gains.append(g["after"] - g["before"])
        rows.append([label, f"{g['before']:.0f}%", f"{g['after']:.0f}%", str(g["fixed"]), str(g["broken"]), "{:+.1f} to {:+.1f}".format(*g["interval_95"])])
    s.table(0.9, 1.6, 11.55, rows, [4.65, 1.6, 1.5, 1.1, 1.1, 1.6], 19, row_h=0.8)
    if gains[-1] == max(gains) and evaluate.judges_gain(n.second)["interval_95"][0] > 0:
        banner(s, "The judges help clearly only where the note points to the less usual meaning", 5.3)
    source(s, "Without judges: the answer that most of the three queries lead to comes first. Interval: with judges minus without, in points")
    return s


def backup_real_databases(n):
    s = kit.Slide("Backup: each real database by itself")
    first, shown = (n.real["strict"]["differences"][f"{what} by database"] for what in ("first answers right", "meaning shown"))
    rows = [["Database", "Questions", "First right: existing", "First right: new", "Shown: existing, up to three", "Shown: new"]]
    percent = lambda right, of: f"{100 * right / of:.0f}%"  # noqa: E731
    for db, r in sorted(first.items(), key=lambda x: -x[1]["questions"]):
        rows.append([db, str(r["questions"]), percent(r["existing"], r["questions"]), percent(r["new"], r["questions"]),
                     percent(shown[db]["existing"], r["questions"]), percent(shown[db]["new"], r["questions"])])
    s.table(0.9, 1.6, 11.55, rows, [3.35, 1.4, 1.75, 1.55, 2.1, 1.4], 18, row_h=0.72)
    better = sum(r["new"] > r["existing"] for r in first.values())
    banner(s, f"More right first answers in {better} of {len(first)} real databases, fewer in {sum(r['new'] < r['existing'] for r in first.values())}")
    source(s, "Questions of BIRD (CC BY-SA 4.0). First right: the existing model with one answer. Shown: the right answer is among the answers")
    return s


def backup_related(n):
    s = kit.Slide("Backup: earlier work that we build on")
    rows = [["Work", "What it does", "What we use"],
            ["AmbiQT (EMNLP 2023)", "Over 3,000 questions with two meanings each. Are both queries among a model’s top answers?",
             "The measure “both meanings are shown”"],
            ["AIR (EMNLP 2026)", "Two AI agents look for different meanings. Running the queries proves that they differ",
             "Queries with the same result are one answer"],
            ["CHASE-SQL (ICLR 2025)", "Writes many queries for one question, and a trained model picks the best",
             "Write several queries first, choose later"],
            ["Replacing Judges with Juries (2024)", "Three judges from different model families instead of one large judge",
             "Five judges, each from another maker"]]
    s.table(0.6, 1.5, 12.15, rows, [3.2, 5.3, 3.65], 16, row_h=0.8)
    banner(s, "New here: the user sees up to three checked answers and a mark, on databases new to the models", size=19)
    return s


def prompt_cards(s, columns, room=5.5):
    """The prompts word for word, in two columns. `columns`: per column the (title, prompt) pairs."""
    lines = lambda name: [x for x in core.load_prompt(name).splitlines() if x.strip()]  # noqa: E731
    for x, pairs in zip((0.6, 6.75), columns):
        size, y = [0.55 + sum(1 + len(t) // 88 for t in lines(name)) * 0.235 for _, name in pairs], 1.4
        fit = min(1.0, (room - 0.12 * (len(pairs) - 1)) / sum(size)) if pairs else 1
        for (title, name), h in zip(pairs, size):
            s.card(x, y, 6.0, h * fit, [f"**{title}**"] + lines(name), 11.5)
            y += h * fit + 0.12


def backup_prompts(n):
    s = kit.Slide("Backup: what the writers are asked, word for word")
    several = run.file_name(next(c["prompt"] for c in n.config["compare"] if c["name"] == n.old3))
    ours = list(dict.fromkeys(run.file_name(d["prompt"]) for d in n.config["drafts"]))
    prompt_cards(s, ([(PROMPTS[p], p) for p in dict.fromkeys(["one_answer", *ours])], [(PROMPTS[several], several)] if several != "one_answer" else []))
    source(s, "After these lines come the description of the database, the question and, except for the usual one-answer prompt, the notes of the database")
    return s


def backup_judge(n):
    s = kit.Slide("Backup: what the judges are asked, word for word")
    more = [("How the answers differ (only the user sees this)", "differences")] if n.config.get("say_how_answers_differ") else []
    prompt_cards(s, ([("Judge", "judge")], [("One sentence about each answer", "describe"), *more]))
    source(s, "All prompts: Code/top3/prompts/")
    return s


def backup_models(n):
    s = kit.Slide("Backup: models and settings")
    use = {n.config["existing"]["model"]: "existing model; writer; one-sentence descriptions",
           **{d["model"]: "writer, trained by us" for d in n.config["drafts"] if "adapter" in n.models[d["model"]]},
           **{j: "judge" for j in n.config["judges"]}}
    rows = [["Model", "Made by", "Licence", "Used as"]]
    for name, what in use.items():
        m = n.models[name]
        rows.append([m["id"], m["made_by"], m["license"], what])
    s.table(0.6, 1.5, 12.15, rows, [4.6, 2.9, 1.3, 3.35], 14, row_h=0.5)
    s.card(0.6, 5.75, 12.15, 1.2, ["All models run on one RTX 4080 (16 GB), one after the other, the big ones in 4 bits. "
                                  "The likeliest words win (temperature 0); only the comparison “asked 8 times” uses chance (0.8).",
                                  "Exact versions: Code/configs/models.json"], 14, anchor="middle")
    return s


TALK = [cover, problem, changed, existing_fails, five_steps, judges, trained_writer, cycles, measured, main_result, fixed_broken,
        the_mark, good_example, bad_example, each_part, real_questions, agreement, limits, the_end]
SHORT = [cover, problem, existing_fails, five_steps, judges, main_result, fixed_broken, bad_example, agreement, the_end]     # six minutes
BACKUP = [backup_table, backup_strict, backup_real_databases, backup_judges_help, backup_habit, backup_related, backup_prompts, backup_judge, backup_models]


def deck(n):
    """The slides of the full deck. Without the results of the two other sets, their slides stay out."""
    needs = {real_questions: n.real, backup_real_databases: n.real and n.real.get("databases", 1) > 1,
             backup_habit: n.second, backup_judges_help: n.real and n.second}
    return [make for make in TALK + BACKUP if needs.get(make, True)]


def write_pdf(slides, browser, pdf, preview=None):
    """Print the HTML twin of the slides, and report every box whose text does not fit."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        work = Path(tmp)
        with zipfile.ZipFile(THEME) as z:
            (work / "overlay.png").write_bytes(z.read("ppt/media/image2.png"))
        look = ("0097C4", "012354", work / "overlay.png", 0.3)
        page = work / "deck.html"
        page.write_text(kit.to_html(slides, look), encoding="utf-8")
        profile = work / "profile"
        dom = kit.browser(browser, profile, "--dump-dom", page.as_uri()).stdout
        start = dom.rfind('<pre id="check"')
        problems = json.loads(html.unescape(dom[dom.index(">", start) + 1:dom.index("</pre>", start)])) if start >= 0 else None
        print("layout check:", "not run" if problems is None else problems or "every box fits")
        result = kit.browser(browser, profile, "--no-pdf-header-footer", f"--print-to-pdf={pdf}", page.as_uri())
        if not pdf.exists():
            print(result.stderr[-800:])
        if preview:
            folder = Path(preview)
            folder.mkdir(parents=True, exist_ok=True)
            from PIL import Image
            for first in range(0, len(slides), 12):      # one tall picture of twelve slides, then cut
                part = slides[first:first + 12]
                page.write_text(kit.to_html(part, look), encoding="utf-8")
                kit.browser(browser, profile, f"--screenshot={work / 'tall.png'}", f"--window-size=1280,{720 * len(part)}", page.as_uri())
                with Image.open(work / "tall.png") as tall:
                    for k in range(len(part)):
                        tall.crop((0, 720 * k, 1280, 720 * (k + 1))).save(folder / f"p{first + k + 1:02d}.png")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--browser", default=shutil.which("msedge") or shutil.which("chrome") or
                    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
    ap.add_argument("--preview", help="also write one PNG per slide into this folder")
    args = ap.parse_args()
    n = Numbers()
    slides = [make(n) for make in deck(n)]
    OUT.mkdir(parents=True, exist_ok=True)
    kit.write_pptx(slides, THEME, OUT / "closest-answer.pptx")
    write_pdf(slides, args.browser, OUT / "closest-answer.pdf", args.preview)
    short = [make(n) for make in SHORT]
    kit.write_pptx(short, THEME, OUT / "closest-answer-short.pptx")
    write_pdf(short, args.browser, OUT / "closest-answer-short.pdf")
    print(f"{len(slides)} slides, and a short version with {len(short)} -> {common.rel(OUT)}")


if __name__ == "__main__":
    main()
