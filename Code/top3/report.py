"""Write the results into the two READMEs (README.md and Code/top3/README.md), between the marks BEGIN closest / END closest.

Usage (from the repository root): python Code/top3/report.py
Every number comes from Results/top3/<set>/metrics.json. Run it after evaluate.py.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import common  # noqa: E402
import demo  # noqa: E402
import evaluate  # noqa: E402

OLD, NEW, TRAINED = "existing: one answer", "new system", "big model, trained by us"
HOW = {"existing: three answers": "asked for its three best answers",      # the best of these on the development questions: config.json, "several_answers"
       "existing: three answers, notes repeated": "asked for its three best answers, with the notes of the database beside the question",
       "existing: up to three meanings": "asked for up to three different meanings, with the notes of the database beside the question",
       "existing: asked 8 times, the most frequent answers": "asked eight times, and its most frequent answers are shown"}


def example_block(example, view):
    """One real test question: what goes in, and what each system gives back."""
    cell = lambda a, say: " ".join(f"**{a['result']}** {say}".replace("|", "/").split())  # noqa: E731
    says = example.get("new", [a["says"] for a in view["answers"]])
    new = (["⚠ This question can mean more than one thing."] if view["mark"] else []) + [
        f"{k}. {cell(a, say)}" for k, (a, say) in enumerate(zip(view["answers"], says), 1)]
    return f"""A real test question (`{example['id']}`): **“{view['question']}”**

| Existing model | New system |
|---|---|
| {cell(view['old'], example.get('old', view['old']['says']))} | {'<br>'.join(new)} |

"""


def test_block(m):
    s, d, mark, several = m["strict"], m["strict"]["differences"], m["two_meanings_mark"][NEW]["against clear and settled"], m["several_answers"]
    first, databases = d["first answer, new minus existing"], d["first answers right by database"]
    pct = lambda kind, field: " | ".join(f"{s[x][kind][field]:.1f}%" for x in (OLD, several, NEW))  # noqa: E731
    better, same = (sum(f(r["new"], r["existing"]) for r in databases.values()) for f in (int.__gt__, int.__eq__))
    low3, high3 = d["meaning shown, new minus existing several answers"]
    n, whole = s[NEW]["n"], first["interval_95_whole_databases"]
    wider = sum(r["new"] > r["existing"] for r in d["meaning shown by database"].values())
    return f"""| {m['questions']} test questions on {len(databases)} databases that we never trained on | Existing model, one answer | Existing model, up to three answers | New system |
|---|---|---|---|
| The first answer is right | {pct('overall', 'first_right')} |
| What the user meant is among the answers | {pct('overall', 'found')} |
| Both meanings are shown ({n['two_meanings']} questions with two) | {pct('two_meanings', 'all_found')} |
| Marked “this can mean more than one thing” | never | never | {mark['marked_right']} of {mark['of']}, and {mark['marked_wrong']} of the other {mark['clear_questions']} by mistake |

- First answers against the existing model: {first['fixed']} fixed, {first['broken']} broken (95% interval of the difference {first['interval_95'][0]:+.1f} to {first['interval_95'][1]:+.1f} points; {whole[0]:+.1f} to {whole[1]:+.1f} when whole databases are drawn instead of questions). More right answers in {better} of {len(databases)} databases, as many in {same}.
- Up to three answers against up to three: the difference in “what the user meant is among the answers” is {low3:+.1f} to {high3:+.1f} points (95% interval). The new system is ahead in {wider} of {len(databases)} databases.
- The existing model is Qwen2.5-Coder-7B with a usual prompt. The interim had no model that answers the user, so it is a stand-in. For up to three answers it is {HOW[several]}: of all the ways that we tried, this one did best on our development questions.
- An answer is right when it returns the same rows as the right query, on the database and on at least 8 of 10 larger copies of it."""


def parts_block(m):
    """How much comes from the training, and how much from the rest of the system."""
    s, d = m["strict"], m["strict"]["differences"]["new minus each other system"][TRAINED]
    first, (lo, hi), (low, high) = d["first answer"], d["first answer"]["interval_95"], d["meaning shown"]
    return f"""
- Where the gain comes from: the same existing model after our training, alone, is right first in {s[TRAINED]['overall']['first_right']:.1f}% and shows what the user meant in {s[TRAINED]['overall']['found']:.1f}%. The whole system: {s[NEW]['overall']['first_right']:.1f}% ({first['fixed']} fixed, {first['broken']} broken, {lo:+.1f} to {hi:+.1f} points) and {s[NEW]['overall']['found']:.1f}% ({low:+.1f} to {high:+.1f} points)."""


def missing_block(m):
    """What still goes wrong, and why."""
    first, two = m["still_missing"]["first answer wrong"], m["still_missing"]["two meanings, not both shown"]
    return f"""
- What still goes wrong: {first['questions']} first answers. In {first['nobody wrote a right answer']} of them no model wrote the right query, in {first['a right answer is shown lower']} a right answer is shown second or third, and in {first['a right query was lost when equal answers were joined']} a right query was written but lost when equal answers were joined: a wrong one that came before it gave the same rows on the small real database. In {two['questions']} questions with two meanings the user does not see both; in {two['nobody wrote both']} of these no model wrote the second one."""


def real_block(m, sets=()):
    """Questions that people wrote: all of them together, and each set by itself."""
    s, several, many = m["strict"], m["several_answers"], m.get("databases", 1) > 1
    d, span = s["differences"], lambda x: f"{x[0]:+.1f} to {x[1]:+.1f}"
    fixed = d["first answer, new minus existing"]
    first, one, more = fixed["interval_95"], d["meaning shown, new minus existing one answer"], d["meaning shown, new minus existing several answers"]
    out = f"""
- On {m['questions']} questions that people wrote about {f"{m['databases']} real databases (BIRD)" if many else "a real database (BIRD `student_club`)"} the first answer is right in {s[OLD]['overall']['first_right']:.1f}% with the existing model and {s[NEW]['overall']['first_right']:.1f}% with the new system ({fixed['fixed']} fixed, {fixed['broken']} broken, 95% interval of the difference {span(first)} points{": no clear difference" if first[0] <= 0 <= first[1] else ""}{f"; {span(fixed['interval_95_whole_databases'])} when whole databases are drawn" if "interval_95_whole_databases" in fixed else ""}). The right answer is among the answers shown in {s[OLD]['overall']['found']:.1f}% with one answer, {s[several]['overall']['found']:.1f}% with up to three, and {s[NEW]['overall']['found']:.1f}% with the new system (new minus one answer: {span(one)} points; new minus up to three: {span(more)})."""
    if many:      # the set names, and the same numbers for each of them
        part = lambda k: f"{k['strict'][OLD]['overall']['first_right']:.1f}% to {k['strict'][NEW]['overall']['first_right']:.1f}% first right, {k['strict'][several]['overall']['found']:.1f}% (up to three) to {k['strict'][NEW]['overall']['found']:.1f}% shown"  # noqa: E731
        out += "\n- Each set by itself, existing model to new system: " + "; ".join(f"`{name}` ({k['questions']} questions) {part(k)}" for name, k in sets) + "."
    alone = s[TRAINED]["overall"]["first_right"] if TRAINED in s else None
    if alone is not None and alone < s[OLD]["overall"]["first_right"]:
        out += f"""
- On these questions the model that we trained is weaker than before the training when it works alone: {alone:.1f}%. It learned only from questions and small databases that we made."""
    return out


def round4_block(decision, training):
    counts = decision["first answers right"]["real_val"]
    return f"""
- We tried to repair that, and it failed: the same model was trained once more, with {training['written_by_people']:,} more questions that people wrote about {training['their_databases']} other databases. On {counts['questions']} real questions the whole system was then right on {counts['with the new writer']}, before on {counts['before']}. By the rule that was written before, the new model was left out."""


def judges_block(sets):
    """What the judges add, on every set that was measured."""
    say = lambda g: f"{g['before']:.1f}% to {g['after']:.1f}% ({g['fixed']} fixed, {g['broken']} broken, 95% interval {g['interval_95'][0]:+.1f} to {g['interval_95'][1]:+.1f} points)"  # noqa: E731
    return "\n- What the five judges add to the first answer: " + "; ".join(f"{name} {say(evaluate.judges_gain(m))}" for name, m in sets) + "."


def second_block(usual, other):
    pair = lambda name: f"{other['strict'][name]['settled']['first_right']:.1f}% (usual note: {usual['strict'][name]['settled']['first_right']:.1f}%)"  # noqa: E731
    return f"""
- Reading or habit? In our data the note that settles a question points to the first of its two meanings. With a note for the other meaning ({other['questions']} questions) the first answer is right in {pair(OLD)} with the existing model and in {pair(NEW)} with the new system."""


def mark_block(a):
    low, high = a["interval_95"]
    return (f"\n- The mark against one person, on {a['questions']} older questions: the same decision on {100 * a['agree']:.0f}%, kappa {a['kappa']:.2f} "
            f"(95% interval {low:+.2f} to {high:+.2f})" + (". That is too few questions to say how well they agree." if low <= 0 else "."))


def people_block(agreement):
    pairs = {k: v for k, v in (agreement or {}).items() if "AI" not in k and isinstance(v, dict)}
    if pairs:
        return "".join(f"\n- Two people ({k}) judged {v['questions']} questions alone. Which answer is best: they agree on "
                       f"{100 * v['best answer']['agree']:.0f}%, kappa {v['best answer']['kappa']:.2f}." for k, v in pairs.items())
    return "\n- Two people have not judged the questions yet, so there is no kappa between people for this system."


PAGES = (common.ROOT / "README.md", HERE / "README.md")


def text():
    read = lambda name: common.read_json(core.RESULTS / name) if (core.RESULTS / name).exists() else None  # noqa: E731
    test, second, real = read("test/metrics.json"), read("test_second/metrics.json"), read("real_questions.json") or read("student_club/metrics.json")
    sets, decision = [(name, read(f"{name}/metrics.json")) for name in (real or {}).get("sets", ())], read("rounds/4/decision.json")
    example = next((e for e in read("examples.json") or [] if e["use"] == "problem"), None)
    views = {v["id"]: v for v in demo.stored("test", common.read_json(HERE / "config.json"))} if example else {}
    return ((example_block(example, views[example["id"]]) if example else "")
            + test_block(test) + (parts_block(test) if TRAINED in test["strict"] else "") + missing_block(test)
            + (second_block(test, second) if second else "") + (real_block(real, sets) if real else "")
            + (round4_block(decision, read("writer_training.json")["round_4"]) if decision and not decision["taken"] else "")
            + (judges_block([("on our test questions", test), ("on the questions that people wrote", real), ("with a note for the other meaning", second)]) if real and second else "")
            + (mark_block(read("audit/agreement.json")) if read("audit/agreement.json") else "") + people_block(read("test/agreement.json")))


def main():
    block = text()
    for path in PAGES:
        new, count = re.subn(r"(<!-- BEGIN closest -->\n).*?(<!-- END closest -->)", lambda k: k[1] + block + "\n" + k[2],
                             path.read_text(encoding="utf-8"), flags=re.S)
        if count != 1:
            raise SystemExit(f"{path}: the marks BEGIN closest / END closest are missing")
        path.write_text(new, encoding="utf-8", newline="\n")
        print("wrote", common.rel(path))


if __name__ == "__main__":
    main()
