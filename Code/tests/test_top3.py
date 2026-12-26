"""Tests of the three-answer system: reading replies, merging answers, votes, the decision, the strict check."""
import json
import sys
import threading
import urllib.error
import urllib.request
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
import round4  # noqa: E402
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
    ("Nothing fits.\nBEST: NONE\nALSO: NONE", (None, [])),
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
            if self.name == "existing" and "Query B:" in text:
                return "Here:\n**A:** all hotels\nB. every room of the hotels."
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
    assert run.make_differences(models, items, answers, tmp_path, cfg)[items[0]["id"]] == ["all hotels", "every room of the hotels"]
    votes = {j: run.make_votes(models, items, answers, tmp_path, j) for j in cfg["judges"]}
    decisions = run.decide(items, answers, votes, cfg, {i["id"]: {} for i in items})
    assert all(len(d["shown"]) == 2 and sum(c["votes"] for c in d["counts"]) == 5 for d in decisions)
    page = demo.view(items[0], row, decisions[0], "SELECT COUNT(*) * 1 FROM hotels", dbs, evaluate.Checker(dbs))
    assert page["old"]["says"] == "The number of hotels, counted twice." and len(page["answers"]) == 2 and page["old"]["result"]
    silent = demo.view(items[0], {"answers": row["answers"]}, decisions[0], None, dbs, evaluate.Checker(dbs))      # it wrote no query at all
    assert silent["old"]["error"] and not silent["old"]["right"] and len(silent["answers"]) == 2


def test_the_existing_model_gets_its_best_prompt(monkeypatch, tmp_path):
    right = lambda c, folder, items, dbs: {i["id"]: [i["gold"][0]["sql"] if c["prompt"] == "meanings" else None] for i in items}  # noqa: E731
    monkeypatch.setattr(choose.evaluate, "shown_by", right)
    monkeypatch.setattr(sys, "argv", ["choose.py", "--existing", "--root", str(tmp_path)])
    choose.main()
    found = common.read_json(tmp_path / "development_existing.json")
    assert found["chosen"] == "existing: up to three meanings" and found["all"][found["chosen"]]["first_right"] == 100


def test_the_words_that_tell_answers_apart():
    read = core.read_differences
    assert read("A: by the number of seats.\nB: by the floor space", 2) == ["by the number of seats", "by the floor space"]
    assert read("Query A: all rooms\n- Query B: only open rooms\nC: x", 2) == ["all rooms", "only open rooms"]
    assert read("A: all rooms\nB: All rooms\nC: only open rooms", 3) == ["", "", "only open rooms"]      # the same words say nothing
    assert read("Both count rooms.", 2) == ["", ""] and read("A: one", 2) == ["one", ""]


def test_where_the_remaining_mistakes_come_from():
    items = [{"id": "a", "kind": "clear"}, {"id": "b", "kind": "clear"}, {"id": "c", "kind": "clear"}, {"id": "d", "kind": "two_meanings"}]
    line = lambda first, found: {"first": first, "found": found, "all": found == 1}  # noqa: E731
    new = {"a": line(True, 1), "b": line(False, 1), "c": line(False, 0), "d": line(True, 0.5)}
    left = evaluate.still_missing(items, new, new, {**new, "d": line(True, 1)})
    assert left["first answer wrong"] == {
        "questions": 2, "a right answer is shown lower": 1, "a right answer was cut off after the third": 0,
        "a right query was lost when equal answers were joined": 0, "nobody wrote a right answer": 1}
    assert left["two meanings, not both shown"] == {"questions": 1, "both were written": 1, "nobody wrote both": 0}
    written = {**new, "c": line(False, 1)}      # somebody did write a right query for c
    cut = evaluate.still_missing(items, new, written, written)["first answer wrong"]
    lost = evaluate.still_missing(items, new, new, written)["first answer wrong"]
    assert cut["a right answer was cut off after the third"] == 1 and lost["a right query was lost when equal answers were joined"] == 1
    assert cut["nobody wrote a right answer"] == lost["nobody wrote a right answer"] == 0


def test_a_new_question_in_the_browser(monkeypatch):
    """The page's server answers a question, says which step it has reached, and refuses everybody else."""
    context = next(i for i in core.load_items("val") if i["db_id"] == "city_hotels")["context"]
    monkeypatch.setattr(demo, "full_contexts", lambda split="test": {"city_hotels": context})
    monkeypatch.setattr(demo.run, "Models", PretendModels)
    cfg = {"existing": {"model": "existing", "prompt": "one_answer"}, "describer": "existing", "judges": [f"judge{k}" for k in range(5)],
           "drafts": [{"model": "existing", "prompt": "one_answer"}, {"model": "trained", "prompt": "trained_writer_notes"}],
           "mark": {"judges_who_chose_another": 2}, "say_how_answers_differ": True}
    server = demo.ThreadingHTTPServer(("127.0.0.1", 0), None)
    port = server.server_address[1]
    server.RequestHandlerClass = demo.make_handler("<p>page</p>", cfg, port)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def call(path, body=None, host=None):
        ask = urllib.request.Request(f"http://127.0.0.1:{port}{path}", json.dumps(body).encode() if body else None,
                                     {"Content-Type": "application/json", **({"Host": host} if host else {})})
        try:
            with urllib.request.urlopen(ask) as reply:
                return reply.status, reply.read().decode()
        except urllib.error.HTTPError as err:
            return err.code, err.read().decode()
    try:
        assert call("/") == (200, "<p>page</p>") and call("/step") == (200, '{"text": ""}')
        assert call("/", host="somewhere.example")[0] == 404 and call("/secret")[0] == 404
        assert call("/ask", {"db": "unknown", "question": "How many?"})[0] == 400
        status, text = call("/ask", {"db": "city_hotels", "question": "How many hotels are there?"})
        found = json.loads(text)
        assert status == 200 and len(found["answers"]) == 2 and sum(a["votes"] for a in found["answers"]) == 5 and "gold" not in found
        assert sorted(a["how"] for a in found["answers"]) == ["all hotels", "every room of the hotels"]
        assert found["old"]["sql"] == "SELECT COUNT(*) * 1 FROM hotels" and json.loads(call("/step")[1]) == {"text": "our two trained models look for a second meaning"}
    finally:
        server.shutdown()
        server.server_close()


def test_what_counts_as_the_same_answer():
    assert core.is_right([("Ann",), ("Ann",), ("Bob",)], [("Bob",), ("Ann",)])          # a name that is listed twice
    assert core.is_right([(1, "Ann"), (2, "Ann")], [("Ann",), ("Ann",)])                # one more column
    assert not core.is_right([("Ann", 1), ("Ann", 2)], [("Ann",)]) and not core.is_right([("Ann",)], [("Ann", 1)])
    assert core.is_right([(0.63,)], [(0.625,)]) and core.is_right([(-0.63,)], [(-0.625,)]) and not core.is_right([(0.62,)], [(0.63,)])
    assert core.same_answer([("Ann", 1)], [("Ann",)]) and not core.is_right(None, [(1,)])


def test_the_softer_check_accepts_one_right_column():
    """The right query gives the hotel and the room. Only the room: strictly wrong, softly right. Another room: always wrong."""
    item = next(i for i in core.load_items("val") if i["id"] == "city_hotels:a01:resolved")
    checker = evaluate.Checker(core.Databases())
    room = "SELECT room_no FROM rooms WHERE kind = 3 ORDER BY list_rate {} LIMIT 1"
    assert not checker.hits(item, room.format("DESC"))[0] and checker.soft_hits(item, room.format("DESC")) == {0}
    assert not checker.soft_hits(item, room.format("ASC")) and not checker.soft_hits(item, None)
    assert checker.soft_hits(item, item["gold"][0]["sql"]) == {0}


def test_new_names_in_a_copy_do_not_hold_an_old_one():
    """LIKE '%Cedar Court%' is as right as = 'Cedar Court', so no other building of a copy may contain that name."""
    spec = spec_lib.load_spec(common.spec_path("property_management"))
    copy = core.reshuffled(spec, 0)
    table, before = (next(t for t in x["tables"] if t["name"] == "buildings") for x in (copy, spec))
    k = next(i for i, c in enumerate(table["columns"]) if c["name"] == "building_name")
    names, old = [r[k] for r in table["rows"]], {r[k] for r in before["rows"]}
    assert len(set(names)) == len(names) == 4 * len(old)
    assert all(sum(o in n for n in names) == 1 for o in old)


def test_agreement_beyond_a_blind_choice():
    """Randolph's free-marginal kappa: with two answers per question chance is one half; the order of the answers plays no role."""
    table = [[0, 0, 0, 0, 1], [1, 1, 1, 1, 1]]
    assert core.blind_choice_kappa(table, [2, 2]) == pytest.approx((0.8 - 0.5) / 0.5)
    assert core.blind_choice_kappa([[1, 1, 1, 1, 0], [1] * 5], [2, 2]) == core.blind_choice_kappa(table, [2, 2])
    assert core.says_none("I think...\nBEST: NONE\nALSO: NONE") and not core.says_none("None is perfect.\nBEST: A\nALSO: NONE")
    assert all(f([]) != f([]) for f in (core.fleiss, core.krippendorff, core.pairwise))      # nothing measured is no number


def test_a_run_never_mixes_old_and_new(tmp_path):
    path, rows = tmp_path / "drafts.x.jsonl", [{"id": "q", "reply": "a"}]
    assert run.cached(path, lambda: rows, "made with prompt 1") == rows
    assert run.cached(path, lambda: 1 / 0, "made with prompt 1") == rows      # read from disk, not made again
    with pytest.raises(SystemExit):
        run.cached(path, lambda: rows, "made with prompt 2")
    info = {"started": "now", "finished": None, "commit": "1"}
    run.note_run(tmp_path, info)
    run.note_run(tmp_path, {**info, "finished": "later"})
    run.note_run(tmp_path, {**info, "started": "next day", "commit": "2"})
    assert [(r["commit"], r["finished"]) for r in common.read_json(tmp_path / "run_info.json")] == [("1", "later"), ("2", None)]


def test_every_real_question_has_one_right_answer():
    items = core.load_items("student_club")
    assert len(items) == 153
    if not Path(items[0]["db_file"]).exists():
        pytest.skip("the real database is not on this computer")
    dbs = core.Databases()
    for i in items:
        gold = i["gold"][0]["sql"].strip().rstrip(";")
        rows, error = dbs.run(i, gold)
        assert error is None and any(v is not None for row in rows for v in row)
        assert not core.tie_at_the_limit(dbs.get(i), gold, rows), i["id"]


def test_real_questions_to_learn_from_never_meet_the_test():
    sets = {name: core.load_items(name) for name in ("bird_train", "real_val", "real_test", "student_club")}
    dbs = {name: {i["db_id"] for i in items} for name, items in sets.items()}
    dbs["ours"] = {r["db_id"] for r in common.load_jsonl(common.DATA) if r["split"] != "train"}      # both train sets have a "university": two different databases
    names = list(dbs)
    assert not any(dbs[a] & dbs[b] for n, a in enumerate(names) for b in names[n + 1:])
    asked = {name: {" ".join(i["question"].lower().split()) for i in items} for name, items in sets.items()}
    assert not asked["bird_train"] & (asked["real_val"] | asked["real_test"] | asked["student_club"])
    assert {name: len(items) for name, items in sets.items()} == {"bird_train": 1025, "real_val": 120, "real_test": 196, "student_club": 153}
    assert all(core.clean_sql(i["gold"][0]["sql"]) for items in sets.values() for i in items)


def test_the_labelled_questions_are_asked_once():
    """14 of the 42 questions that a person has labelled are test questions: their answers come from the test run."""
    test, audit = ({i["id"] for i in core.load_items(name)} for name in ("test", "audit"))
    labelled = set(common.read_json(common.ROOT / "Data" / "audit" / "audit60_map.json").values())
    assert not test & audit and len(audit) == 28 and len(labelled & test) == 14


def test_a_batch_that_does_not_fit_on_the_card_is_split(monkeypatch):
    torch = pytest.importorskip("torch")
    import llm
    monkeypatch.setattr(torch.Tensor, "cuda", lambda self: self)
    monkeypatch.setattr(torch.cuda, "empty_cache", lambda: None)
    sizes = []

    class Model:
        def generate(self, input_ids, **how):
            sizes.append(len(input_ids))
            if len(input_ids) > 2:
                raise torch.cuda.OutOfMemoryError("full")
            return torch.cat([input_ids, input_ids[:, -1:] + 100], dim=1)      # the "reply" is the last token plus 100

    class Tok:
        pad_token_id = 0

        def batch_decode(self, rows, skip_special_tokens):
            return [str(int(r[0])) for r in rows]
    m = llm.LLM.__new__(llm.LLM)
    m.name, m.model, m.tok, m.max_tokens, m.prompt = "fake", Model(), Tok(), 10_000, lambda text: [7] * len(text) + [int(text)]
    said = []
    assert m.generate([str(n) for n in range(1, 8)], max_new=3, log=said.append) == [str(n + 100) for n in range(1, 8)]
    assert max(sizes) == 7 and any("two halves" in s for s in said) and "4/4 batches" in said[-1]

    class FirstWord:      # believes in "One" with 1 part in e^(last token) against "Two"
        def __call__(self, input_ids, **how):
            sizes.append(len(input_ids))
            if len(input_ids) > 2:
                raise torch.cuda.OutOfMemoryError("full")
            rows = torch.zeros(len(input_ids), 1, 10)
            rows[:, 0, 2] = input_ids[:, -1].float()
            return type("Out", (), {"logits": rows})()
    m.model, sizes[:] = FirstWord(), []
    m.tok = type("Words", (), {"pad_token_id": 0, "__call__": lambda self, w, **how: {"input_ids": [{"One": 1, "Two": 2}[w]]}})()
    found = m.first_word([str(n) for n in range(1, 8)], ("One", "Two"))
    assert max(sizes) == 7 and [round(f["Two"], 4) for f in found] == [round(1 / (1 + 2.718281828 ** -n), 4) for n in range(1, 8)]


def test_an_answer_rounded_to_one_decimal_is_right():
    right = core.is_right
    assert right([(8.3,)], [(8.3333,)]) and right([(8.33,)], [(8.3333,)]) and right([(8.3333,)], [(8.3,)]) and right([(8.3,)], [(8.3489,)])
    assert not right([(8.4,)], [(8.3333,)]) and not right([(8.0,)], [(8.3333,)]) and not right([(8,)], [(8.3333,)]) and not right([(12.51,)], [(12.54,)])
    assert right([("a", 4.3), ("b", 4.3)], [("a", 4.31), ("b", 4.33)]) and not right([(4.3,)], [(4.31,), (4.33,)])


def test_people_do_not_judge_the_examples_of_the_slides():
    import label_page
    items = core.load_items("val")
    answers = {i["id"]: {"answers": [{}, {}]} for i in items}
    before = label_page.pick(items, answers)
    twin = next(q for q in before if q.endswith(":ambiguous"))
    after = label_page.pick(items, answers, [twin])
    assert len(before) == len(after) == len(set(after)) == sum(label_page.SAMPLE.values())
    assert not any(q.startswith(twin.rsplit(":", 1)[0] + ":") for q in after)


def test_a_large_table_stays_in_its_file_and_the_loading_leaves_nothing_behind(tmp_path):
    pytest.importorskip("transformers")
    torch = pytest.importorskip("torch")
    import os

    import llm
    import transformers.modeling_utils as loading
    from safetensors.torch import save_file
    table, path = torch.arange(24, dtype=torch.bfloat16).view(6, 4), str(tmp_path / "model.safetensors")
    save_file({"a.other": torch.ones(3), "a.table.weight": table}, path)
    before = loading.safe_open, loading.accelerate_dispatch
    with pytest.raises(KeyError), llm.table_on_disk("a.table"):
        with loading.safe_open(path, framework="pt", device="cpu") as f:
            part = f.get_slice("a.table.weight")
            assert sorted(f.keys()) == ["a.other", "a.table.weight"] and torch.equal(f.get_slice("a.other")[...], torch.ones(3))
        assert isinstance(part, llm.OnDisk) and part.get_dtype() == "BF16" and part.get_shape() == [6, 4]
        assert torch.equal(part[...], table) and part[...].to(device="cpu", dtype=torch.bfloat16).data_ptr() == part[...].data_ptr()
        assert loading.accelerate_dispatch is not before[1] and os.environ["HF_DEACTIVATE_ASYNC_LOAD"] == "1"
        raise KeyError("the loading failed")
    assert (loading.safe_open, loading.accelerate_dispatch) == before and "HF_DEACTIVATE_ASYNC_LOAD" not in os.environ
    with llm.table_on_disk(None):
        assert (loading.safe_open, loading.accelerate_dispatch) == before and "HF_DEACTIVATE_ASYNC_LOAD" not in os.environ


def test_the_interval_can_draw_whole_databases():
    items = [{"id": f"{db}:q{k}:full", "db_id": db} for db in ("a", "b") for k in range(20)]
    old, new = ({i["id"]: {"first": float(db_wins and i["db_id"] == "a")} for i in items} for db_wins in (False, True))
    low, high = evaluate.bootstrap(items, old, new, "first")
    assert 25 < low < 50 < high < 75      # 40 questions, half of them better
    assert evaluate.bootstrap(items, old, new, "first", whole=1) == [0.0, 100.0]      # two databases: all better or none
    assert evaluate.by_database(items, old, new) == {"a": {"questions": 20, "existing": 0, "new": 20}, "b": {"questions": 20, "existing": 0, "new": 0}}


def test_two_sets_can_be_counted_as_one():
    one, stored = evaluate.together(["student_club"]), common.read_json(core.RESULTS / "student_club" / "metrics.json")
    for name in ("existing: one answer", "existing: up to three meanings", "big model, trained by us", "new system"):
        assert one["strict"][name] == stored["strict"][name] and one["first_query_does_not_run"][name] == stored["first_query_does_not_run"][name]
    assert one["strict"]["differences"] == stored["strict"]["differences"] and one["questions"] == stored["questions"] and one["databases"] == 1
    assert evaluate.judges_gain(one) == evaluate.judges_gain(stored)
    both, other = evaluate.together(["student_club", "real_val"]), common.read_json(core.RESULTS / "real_val" / "metrics.json")
    assert both["questions"] == stored["questions"] + other["questions"] and both["databases"] == 4
    right = lambda m, name: round(m["strict"][name]["overall"]["first_right"] * m["questions"] / 100)  # noqa: E731
    for name in ("existing: one answer", "new system"):
        assert right(both, name) == right(stored, name) + right(other, name)
    assert "small model, trained by us" not in both["strict"]      # it answered only one of the two sets
    with pytest.raises(SystemExit):
        evaluate.together(["student_club", "student_club"])


def test_queries_that_do_not_run_are_counted():
    items = [{"id": k} for k in "abcd"]
    shown = {"a": ["SELECT 1", "SELECT broken"], "b": ["SELECT broken", "SELECT 1"], "c": [], "d": [None]}
    assert evaluate.does_not_run(items, shown, FakeDatabases({"SELECT 1": [(1,)]})) == 3


def test_the_second_count_gives_the_same_numbers():
    import recount
    numbers, _ = recount.count("val", core.RESULTS / "val", common.read_json(core.HERE / "config.json"))
    known = recount.stored(common.read_json(core.RESULTS / "val" / "metrics.json"), numbers)
    assert len(numbers) == 19 and all(abs(v - known[k]) < 0.006 for k, v in numbers.items())
    right = recount.is_right
    assert right([(8.3, "x")], [("x", 8.33)]) and right([(1, "a", 5), (2, "b", 5)], [("b",), ("a",)]) and right([("a",), ("a",)], [("a",)])
    assert not right([(1, "a"), (2, "b")], [(1, "b"), (2, "a")]) and not right([(8.4,)], [(8.33,)]) and not right([], [(0,)]) and not right(None, [(1,)])


def test_the_rule_of_round_four():
    old = {"val": 78, "real_val": 80}
    assert round4.take_it(old, {"val": 76, "real_val": 81})
    assert not round4.take_it(old, {"val": 75, "real_val": 95})      # too much is lost on our own questions
    assert not round4.take_it(old, {"val": 87, "real_val": 80})      # nothing is won on the real ones


def test_round_four_only_reuses_what_the_new_writer_cannot_change(tmp_path):
    old, new = tmp_path / "old", tmp_path / "new"
    files = [*round4.SAME, "drafts.w7.trained_writer_notes_two.jsonl", "answers.jsonl", "votes.qwen3_8.jsonl"]
    for f in files:
        common.write_jsonl(old / "val" / f, [{"id": 1}])
    common.write_json(old / "val" / "made_from.json", {f: "print of " + f for f in files})
    assert round4.reuse("val", old, new) == sorted(round4.SAME)
    assert {f.name for f in (new / "val").iterdir()} == {*round4.SAME, "made_from.json"}
    assert common.read_json(new / "val" / "made_from.json")["doubts.interim.jsonl"] == "print of doubts.interim.jsonl"
    cfg = common.read_json(round4.CONFIG)
    assert not any(cfg["existing"]["model"] not in d["model"] and d["model"] != "w7r" for d in cfg["drafts"])
    before = common.read_json(round4.HERE / "config.json")
    assert {k: v for k, v in cfg.items() if k not in ("compare", "drafts", "doubting_writer", "mark")} == {
        k: v for k, v in before.items() if k not in ("compare", "drafts", "doubting_writer", "mark")}      # judges and prompts stay


def test_a_judge_is_not_loaded_when_there_is_nothing_to_vote_on(tmp_path):
    class Models:
        def get(self, name):
            raise AssertionError(f"{name} was loaded")
    item = {"id": "live:x", "db_id": "x", "question": "How many?", "context": "Table t: things"}
    answers = {"live:x": {"answers": [{"sql": "SELECT 1", "sources": ["a"]}]}}
    assert run.make_votes(Models(), [item], answers, tmp_path, "qwen3_8") == {}
    assert run.make_differences(Models(), [item], answers, tmp_path, {"describer": "qwen25coder7"}) == {}


def test_sample_rows_hold_no_address_or_telephone_number_of_a_person():
    import real_sets
    text = "(1, 'a.b@gmail.com', '(916) 186-9423', '2013-02-21', 94258), (2, 'x@school.org', '+1 650 219 4782', 312.745, '10-2008-0012')"
    assert real_sets.no_contacts(text) == ("(1, 'name@gmail.com', '(916) 555-0100', '2013-02-21', 94258), "
                                           "(2, 'name@school.org', '+1 650 555 0100', 312.745, '10-2008-0012')")
    stored = common.read_json(core.BIRD_DESCRIPTIONS)
    assert all(real_sets.no_contacts(v) == v for v in stored.values())


def test_the_round_that_failed_is_told_with_its_numbers():
    import build_slides
    import report
    n = build_slides.Numbers()
    d = common.read_json(core.RESULTS / "rounds" / "4" / "decision.json")
    assert not d["taken"] and n.left_out and f"{d['first answers right']['real_val']['with the new writer']} right, before {d['first answers right']['real_val']['before']}" in n.left_out["changed"]
    assert all(r["name"] != n.left_out["name"] for r in n.rounds["rounds"])      # it is no step on the way to the system
    text = report.round4_block(d, n.training["round_4"])
    assert "it failed" in text and "1,025" in text and "120 real questions" in text


def test_a_cut_reply_is_recognised_and_more_room_changed_nothing():
    import longer_replies
    assert longer_replies.is_cut("```sql\nSELECT a, b") and not longer_replies.is_cut("```sql\nSELECT a\n```")
    stored = common.read_json(core.RESULTS / "real_test" / "longer_replies.json")
    assert stored["existing: one answer"]["cut_replies"] == 14 and stored["existing: one answer"]["first_right"]["with_more_room"] == 0


def test_stored_real_answers_hold_no_contacts():
    import real_sets
    for path in (core.RESULTS / "real_test").glob("*.json*"):
        text = path.read_text(encoding="utf-8")
        assert real_sets.no_contacts(text) == text, path.name
