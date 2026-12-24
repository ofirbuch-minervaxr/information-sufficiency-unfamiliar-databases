"""Tests of the three-answer system: reading replies, merging answers, votes, the decision, the strict check."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "top3"))
import core  # noqa: E402
import choose  # noqa: E402
import common  # noqa: E402
import demo  # noqa: E402
import evaluate  # noqa: E402
import failures  # noqa: E402
import report  # noqa: E402
import run  # noqa: E402
import spec_lib  # noqa: E402

ITEM = {"id": "t:1", "db_id": "city_hotels"}


class FakeDatabases:
    """Answers by query text, so that merging can be tested without a database."""

    def __init__(self, rows):
        self.rows = rows

    def run(self, item, sql):
        return (self.rows[sql], None) if sql in self.rows else (None, "no such column: x")


def draft(source, sql, meaning=""):
    return {"source": source, "sql": sql, "meaning": meaning}


def test_read_one_takes_the_first_statement_only():
    assert core.read_one("Sure:\n```sql\nSELECT a FROM t;\nDROP TABLE t;\n```") == "SELECT a FROM t"
    assert core.read_one("SELECT 1") == "SELECT 1"
    assert core.read_one("I cannot answer that.") is None


def test_read_many_pairs_each_meaning_with_its_query():
    reply = ("Meaning 1: every order\n```sql\nSELECT COUNT(*) FROM orders;\n```\n"
             "**Meaning 2:** only shipped orders\n```sql\nWITH x AS (SELECT 1) SELECT * FROM x\n```")
    assert core.read_many(reply) == [("every order", "SELECT COUNT(*) FROM orders"),
                                     ("only shipped orders", "WITH x AS (SELECT 1) SELECT * FROM x")]


def test_merge_joins_equal_results_and_drops_failures():
    dbs = FakeDatabases({"q1": [(5,)], "q2": [(5,)], "q3": [(7,)]})
    drafts = [draft("a", "q1"), draft("b", "q2", "all"), draft("c", "q3"), draft("d", "bad"), draft("e", None)]
    answers, failed = core.merge(ITEM, drafts, dbs)
    assert [a["sources"] for a in answers] == [["a", "b"], ["c"]]
    assert answers[0]["meaning"] == "all"
    assert [f["source"] for f in failed] == ["d", "e"]


def test_a_judge_sees_no_author_and_its_own_order():
    answers = [{"sql": f"SELECT {k}", "rows": [(k,)], "sources": ["existing"], "describe": f"number {k}"} for k in range(3)]
    order = core.shuffled(3, "t:1", "judge-a")
    text = core.ballot(answers, order)
    assert "existing" not in text and text.index("number " + str(order[0])) < text.index("number " + str(order[1]))
    assert order == core.shuffled(3, "t:1", "judge-a")
    assert len({tuple(core.shuffled(4, "t:1", f"judge-{k}")) for k in range(20)}) > 5


@pytest.mark.parametrize("reply, expected", [
    ("Because.\nBEST: B\nALSO: A, C", (0, [1, 2])),
    ("**BEST:** Answer A\n**ALSO:** NONE", (2, [])),
    ("BEST: C\nALSO: C", (1, [])),
    ("BEST: H\nALSO: NONE", (None, [])),
    ("I like the first one.", (None, [])),
])
def test_read_vote_maps_letters_back_to_answers(reply, expected):
    assert core.read_vote(reply, [2, 0, 1]) == expected


def test_rank_and_the_two_meaning_rules():
    answers = [{"sources": ["a"]}, {"sources": ["b", "c"]}, {"sources": ["d"]}]
    vote = lambda best, *also: {"best": best, "also": list(also)}  # noqa: E731
    clear = core.tally(answers, [vote(1)] * 4 + [vote(0)])
    assert core.rank(clear) == [1, 0, 2] and not core.split_vote(clear)
    split = core.tally(answers, [vote(1, 0), vote(1, 0), vote(1), vote(0, 1), vote(0, 1)])
    assert core.rank(split) == [1, 0, 2] and core.split_vote(split)
    assert core.second_fits(split, 0.8, 5) and not core.second_fits(clear, 0.6, 5)
    assert core.marked(split, {"judges_who_chose_another": 2}, 5) and not core.marked(clear, {"judges_who_chose_another": 2}, 5)
    assert core.marked(split, {"judges_who_accept_a_second_answer": 4}, 5)
    assert not core.marked(clear, {"judges_who_chose_another": 2, "judges_who_accept_a_second_answer": 3}, 5)
    assert not core.marked([], {"judges_who_chose_another": 2}, 5)
    assert core.marked(clear, {"interim_judge_at_least": 0.4}, 5, {"interim": 0.41})
    assert not core.marked(clear, {"interim_judge_at_least": 0.4}, 5, {"interim": 0.2})
    both = {"average_of_both_at_least": 0.5}
    assert core.marked(clear, both, 5, {"interim": 0.3, "writer": 0.8}) and not core.marked(clear, both, 5, {"interim": 0.3, "writer": 0.6})
    assert not core.marked(clear, both, 5)


def test_short_descriptions():
    assert core.short("The query returns the names of all company clients.") == "The names of all company clients."
    assert core.short("The query counts the number of repair requests.") == "The number of repair requests."
    assert core.short("The average floor area is calculated.") == "The average floor area is calculated."


def test_kappas():
    assert core.cohen([1, 1, 0, 0], [1, 1, 0, 0]) == pytest.approx(1)
    assert core.cohen([1, 1, 0, 0], [1, 0, 0, 0]) == pytest.approx(0.5)
    assert core.fleiss([[1, 1, 1], [0, 0, 0]]) == pytest.approx(1)
    assert core.pairwise([[1, 1, 0], [2, 2, 2]]) == pytest.approx((1 / 3 + 1) / 2)
    # Fleiss 1971, the worked example: 10 subjects, 14 raters, 5 categories, kappa 0.210
    table = [[0, 0, 0, 0, 14], [0, 2, 6, 4, 2], [0, 0, 3, 5, 6], [0, 3, 9, 2, 0], [2, 2, 8, 1, 1],
             [7, 7, 0, 0, 0], [3, 2, 6, 3, 0], [2, 5, 3, 2, 2], [6, 5, 2, 1, 0], [0, 2, 2, 3, 7]]
    raters = [[label for label, n in enumerate(row) for _ in range(n)] for row in table]
    assert core.fleiss(raters) == pytest.approx(0.210, abs=0.001)
    # Krippendorff 2011, "Computing Krippendorff's Alpha-Reliability": two observers, and four observers with gaps
    assert core.krippendorff([*zip("aabbdcccedda", "babbbccceddd")]) == pytest.approx(0.692, abs=0.001)
    x = None
    four = zip([1, 2, 3, 3, 2, 1, 4, 1, 2, x, x, x], [1, 2, 3, 3, 2, 2, 4, 1, 2, 5, x, 3],
               [x, 3, 3, 3, 2, 3, 4, 2, 2, 5, 1, x], [1, 2, 3, 3, 2, 4, 4, 1, 2, 5, 1, x])
    assert core.krippendorff([list(r) for r in four]) == pytest.approx(0.743, abs=0.001)


def test_every_right_query_runs_and_agrees_with_itself_on_the_copies():
    items = core.load_items("val")
    dbs, copies = core.Databases(), core.Copies(copies=3)
    assert len(items) == 87
    for i in items:
        for g in i["gold"]:
            rows, error = dbs.run(i, g["sql"])
            assert error is None and rows
            assert copies.agree(i, g["sql"], g["sql"])


def test_the_copies_catch_a_lucky_match():
    item = next(i for i in core.load_items("val") if i["question"].startswith("Give me the lowest list price per night"))
    gold = item["gold"][0]["sql"]
    lucky = gold + " AND hotel_id IN (SELECT hotel_id FROM hotels WHERE city IN ('Lisbon', 'Porto'))"
    dbs = core.Databases()
    assert core.is_right(dbs.run(item, lucky)[0], dbs.run(item, gold)[0])
    assert core.Copies().share(item, lucky, gold) < 0.8


def test_an_overlooked_note_is_its_own_type():
    item = next(i for i in core.load_items("val") if i["id"] == "property_management:a05:resolved")   # "How big is Cedar Court?"
    spec, checker = spec_lib.load_spec(common.spec_path(item["db_id"])), evaluate.Checker(core.Databases())
    from_where = "FROM units u JOIN buildings b ON b.building_id = u.building_id WHERE b.building_name = 'Cedar Court'"
    assert checker.hits(item, f"SELECT COUNT(*) {from_where}")[0]                       # the note: size is the number of flats
    kind = failures.first_type(item, f"SELECT SUM(u.floor_area) {from_where}", None, False, spec, checker)
    assert kind == "ignored_the_note"


def test_two_signs_must_be_clearly_better_than_one():
    f1 = lambda x: {"f1": x}  # noqa: E731
    one, other, two = "interim judge at least 0.4", "interim judge at least 0.6", "interim judge at least 0.4, or any judge disagrees"
    assert choose.best_mark({one: f1(80), other: f1(79), two: f1(84)}) == one
    assert choose.best_mark({one: f1(80), other: f1(79), two: f1(86)}) == two


def test_the_readmes_quote_the_stored_numbers():
    if not (core.RESULTS / "test" / "metrics.json").exists():
        pytest.skip("the test set has not run yet")
    for path in report.PAGES:
        assert report.text() in path.read_text(encoding="utf-8"), f"run Code/top3/report.py again: {path}"


def test_a_vote_that_cannot_be_read_is_no_disagreement():
    answers = [{"sources": ["a"]}, {"sources": ["b"]}]
    vote = lambda best: {"best": best, "also": []}  # noqa: E731
    assert not core.split_vote(core.tally(answers, [vote(0)] * 3 + [vote(None)] * 2))
    assert not core.split_vote(core.tally(answers, [vote(None)] * 5))
    assert core.split_vote(core.tally(answers, [vote(0)] * 2 + [vote(1)] * 2 + [vote(None)]))


def test_a_query_with_a_blank_line_is_read_whole():
    sql = "WITH best AS (\n  SELECT 1 AS a\n)\n\nSELECT a FROM best"
    assert core.read_one(f"```sql\n{sql};\n```") == sql
    assert core.read_one("SELECT 1\n\nThis query returns one.") == "SELECT 1"


def test_copies_with_a_tie_or_an_empty_answer_are_passed_over():
    """The most frequent guest, grouped by id: with a tie, another right query (grouped by name) may show another guest."""
    checker = evaluate.Checker(core.Databases())
    items = {i["id"]: i for i in core.load_items("val")}
    guest = items["city_hotels:a02:resolved"]
    by_name = ("SELECT g.full_name FROM reservations r JOIN guests g ON g.guest_id = r.guest_id WHERE r.status = 2 "
               "GROUP BY g.full_name ORDER BY COUNT(*) DESC LIMIT 1")
    assert checker.hits(guest, by_name)[0]
    leases = items["property_management:a02:ambiguous"]      # few copies have a tenancy that began in that month
    began = leases["gold"][1]["sql"]
    assert 1 in checker.hits(leases, began)[0]
    assert 1 not in checker.hits(leases, began + " AND l.status = 2")[0]
    found = checker.copies.usable(leases, began)
    assert len(found) == 10 and not any(core.says_little(rows) for _, rows in found)


def test_a_model_that_was_asked_eight_times():
    """Equal results are joined, and the most frequent answer comes first."""
    assert run.file_name("one_answer_x8") == "one_answer" and run.file_name("trained_writer_notes_two") == "trained_writer_notes"
    item = next(i for i in core.load_items("val") if i["id"] == "city_hotels:a02:resolved")
    ask = lambda sql: f"```sql\n{sql}\n```"  # noqa: E731
    replies = [ask("SELECT 1"), ask("SELECT 2"), ask("SELECT 2 AS two"), ask("SELECT no_such_column FROM guests")]
    drafts = run.read_drafts(replies, "one_answer_x8", "m")
    assert [d["source"] for d in drafts] == ["m:1", "m:2", "m:3", "m:4"]
    answers, failed = core.merge(item, drafts, core.Databases())
    assert len(failed) == 1 and max(answers, key=lambda a: len(a["sources"]))["sql"] == "SELECT 2"


def test_a_note_for_the_other_meaning():
    """Only the note changes, and the right answer with it."""
    if not core.SECOND_NOTES.exists():
        pytest.skip("the notes are not written yet")
    for split, count in (("val", 24), ("test", 72), ("train", 144)):
        usual = {i["id"].rsplit(":", 1)[0]: i for i in core.load_items(split) if i["kind"] == "settled"}
        other = {i["id"].rsplit(":", 1)[0]: i for i in core.load_items(f"{split}_second")}
        assert len(other) == count and set(other) == set(usual)
        for q, item in other.items():
            changed = set(item["context"].split("\n")) ^ set(usual[q]["context"].split("\n"))
            assert changed and all(ln.startswith("Table ") for ln in changed)
            assert item["gold"][0]["sql"] != usual[q]["gold"][0]["sql"] and item["question"] == usual[q]["question"]


def test_who_comes_first():
    """The trained model's answer stays first unless four of five judges choose another one."""
    answers = [{"sources": ["a"]}, {"sources": ["w7.trained_writer_notes:1", "b"]}, {"sources": ["c"]}]
    vote = lambda best: {"best": best, "also": []}  # noqa: E731
    first = {"draft": "w7.trained_writer_notes:1", "unless_votes": 4}
    stays = core.who_stays(answers, first)
    assert stays == 1 and core.who_stays(answers, None) is None and core.who_stays(answers[:1], first) is None
    three, four = core.tally(answers, [vote(0)] * 3 + [vote(2)] * 2), core.tally(answers, [vote(0)] * 4 + [vote(2)])
    assert core.rank(three) == [0, 2, 1] and core.rank(three, stays) == [1, 0, 2]
    assert core.rank(four, stays) == [0, 2, 1]


class PretendModels:
    """Stands in for the models, so that the whole run can be tested without a graphics card."""

    def get(self, name):
        self.name = name
        return self

    def generate(self, texts, max_new, start="", log=None, **more):
        def reply(text):
            if self.name == "existing" and "SQL query:" in text:
                return "The query returns the number of hotels, counted twice." if "* 1" in text else "The number of hotels."
            if self.name == "existing":
                return "```sql\nSELECT COUNT(*) * 1 FROM hotels\n```"
            if self.name == "trained":
                return "Two meanings.\nMeaning 1: hotels\n```sql\nSELECT COUNT(*) FROM hotels\n```\nMeaning 2: rooms\n```sql\nSELECT COUNT(*) FROM rooms\n```"
            return "I counted.\nBEST: A\nALSO: NONE"
        return [reply(t) for t in texts]


def test_the_whole_run_without_a_graphics_card(tmp_path):
    items, dbs = [i for i in core.load_items("val") if i["db_id"] == "city_hotels"][:3], core.Databases()
    cfg = {"existing": {"model": "existing", "prompt": "one_answer"}, "describer": "existing", "judges": [f"judge{k}" for k in range(5)],
           "drafts": [{"model": "trained", "prompt": "trained_writer_notes"}, {"model": "existing", "prompt": "one_answer"}],
           "mark": {"judges_who_chose_another": 2}, "first": {"draft": "trained.trained_writer_notes:1", "unless_votes": 4}}
    models = PretendModels()
    answers = run.make_answers(models, items, tmp_path, cfg, dbs)
    row = answers[items[0]["id"]]
    assert [a["sql"] for a in row["answers"]] == ["SELECT COUNT(*) FROM hotels", "SELECT COUNT(*) FROM rooms"]
    assert row["answers"][0]["sources"] == ["trained.trained_writer_notes:1", "existing.one_answer"]
    assert row["existing"] == {"sql": "SELECT COUNT(*) * 1 FROM hotels", "describe": "The query returns the number of hotels, counted twice."}
    votes = {j: run.make_votes(models, items, answers, tmp_path, j) for j in cfg["judges"]}
    decisions = run.decide(items, answers, votes, cfg, {i["id"]: {} for i in items})
    assert all(len(d["shown"]) == 2 and sum(c["votes"] for c in d["counts"]) == 5 for d in decisions)
    page = demo.view(items[0], row, decisions[0], "SELECT COUNT(*) * 1 FROM hotels", dbs, evaluate.Checker(dbs))
    assert page["old"]["says"] == "The number of hotels, counted twice." and len(page["answers"]) == 2 and page["old"]["result"]
    silent = demo.view(items[0], {"answers": row["answers"]}, decisions[0], None, dbs, evaluate.Checker(dbs))      # it wrote no query at all
    assert silent["old"]["error"] and not silent["old"]["right"] and len(silent["answers"]) == 2

