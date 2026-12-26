"""Was the existing model cut off by our limit on the length of a reply? Its cut replies are written again with much more room.

Usage (from the repository root, needs the graphics card):
  python Code/top3/longer_replies.py --set real_test
Writes Results/top3/<set>/longer_replies.json. No stored reply and no number of the test changes: this only checks how much the limit matters.
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import common  # noqa: E402
import evaluate  # noqa: E402
import run  # noqa: E402

ROOM = 1536      # tokens; the test allowed 256 for one answer and 720 for up to three


def is_cut(reply):
    """The SQL block was opened and never closed."""
    return reply.count("```") % 2 == 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", default="real_test")
    args = ap.parse_args()
    folder, items = core.RESULTS / args.set, {i["id"]: i for i in core.load_items(args.set)}
    before = {r["id"]: r for r in common.load_jsonl(folder / "per_question.jsonl")}
    from llm import LLM
    model, checker, out = LLM("qwen25coder7"), evaluate.Checker(core.Databases()), {"room_in_tokens": ROOM}
    for prompt, name, most in (("one_answer", "existing: one answer", 1), ("meanings", "existing: up to three meanings", 3)):
        cut = [r["id"] for r in common.load_jsonl(folder / f"drafts.qwen25coder7.{prompt}.jsonl") if is_cut(r["reply"])]
        replies = model.generate([run.question_text(prompt, items[q]) for q in cut], max_new=ROOM, batch_size=2) if cut else []
        shown = {q: [d["sql"] for d in run.read_drafts(r, prompt, "")][:most] for q, r in zip(cut, replies)}
        new = evaluate.score([items[q] for q in cut], shown, checker)
        out[name] = {"cut_replies": len(cut), "still_cut": sum(map(is_cut, replies)),
                     "first_right": {"before": sum(before[q][name]["first"] for q in cut), "with_more_room": sum(new[q]["first"] for q in cut)},
                     "right_answer_shown": {"before": sum(before[q][name]["found"] for q in cut), "with_more_room": sum(new[q]["found"] for q in cut)},
                     "of_these_the_new_system_is_right_first": sum(before[q]["new system"]["first"] for q in cut),
                     "replies": [{"id": q, "reply": r, "right": new[q]["first"]} for q, r in zip(cut, replies)]}
        print(name, {k: v for k, v in out[name].items() if k != "replies"}, flush=True)
    common.write_json(folder / "longer_replies.json", out)


if __name__ == "__main__":
    main()
