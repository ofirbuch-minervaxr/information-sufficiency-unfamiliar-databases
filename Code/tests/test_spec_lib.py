import spec_lib

SPEC = {
    "db_id": "t", "domain": "test",
    "tables": [
        {"name": "doctors", "description": "Doctors.", "columns": [
            {"name": "doctor_id", "type": "INTEGER", "pk": True, "doc": "Id."},
            {"name": "name", "type": "TEXT", "label": True, "doc": "Name."},
            {"name": "dept", "type": "INTEGER", "doc": "Department code: 3 = heart."}],
         "rows": [[1, "A", 3], [2, "B", 1]]},
        {"name": "visits", "description": "Visits.", "columns": [
            {"name": "visit_id", "type": "INTEGER", "pk": True, "doc": "Id."},
            {"name": "doctor_id", "type": "INTEGER", "doc": "Doctor."},
            {"name": "status", "type": "INTEGER", "doc": "1 = done."},
            {"name": "fee", "type": "REAL", "doc": "Fee in euro."}],
         "rows": [[1, 1, 1, 10.0], [2, 1, 2, 20.0], [3, 2, 1, 5.0]]},
    ],
    "foreign_keys": [["visits.doctor_id", "doctors.doctor_id"]],
}


def uses(sql):
    con = spec_lib.connect(SPEC)
    info = spec_lib.analyse(SPEC, con, sql)
    assert info["error"] is None, info["error"]
    return info


def test_where_and_select_roles():
    info = uses("SELECT d.name FROM doctors d WHERE d.dept = 3")
    assert info["uses"]["doctors.name"] == {"select"}
    assert info["uses"]["doctors.dept"] == {"where"}
    assert spec_lib.role(info["uses"]["doctors.dept"]) == "WHERE"
    assert info["hard"] == {"doctors.dept"}  # the label column is not a hard need


def test_group_by_name_keeps_it_a_soft_need():
    info = uses("SELECT d.name, COUNT(*) FROM visits v JOIN doctors d ON v.doctor_id = d.doctor_id "
                "GROUP BY d.name ORDER BY COUNT(*) DESC")
    assert info["uses"]["doctors.name"] == {"select", "group_by"}
    assert "doctors.name" not in info["hard"]
    assert info["uses"]["visits.doctor_id"] == {"join_on"}


def test_ordering_or_filtering_by_name_is_a_hard_need():
    assert "doctors.name" in uses("SELECT name FROM doctors ORDER BY name")["hard"]
    assert "doctors.name" in uses("SELECT doctor_id FROM doctors WHERE name = 'A'")["hard"]


def test_aggregates_case_and_subqueries():
    info = uses("SELECT SUM(fee) FROM visits")
    assert info["uses"]["visits.fee"] == {"select", "aggregate"}
    info = uses("SELECT SUM(CASE WHEN status = 1 THEN fee ELSE 0 END) FROM visits")
    assert info["uses"]["visits.status"] == {"where", "aggregate"}
    info = uses("SELECT name FROM doctors WHERE doctor_id IN (SELECT doctor_id FROM visits WHERE status = 2)")
    assert info["uses"]["visits.doctor_id"] == {"where"} and info["uses"]["doctors.doctor_id"] == {"where"}


def test_a_dropped_column_is_an_error_even_in_double_quotes():
    con = spec_lib.connect(SPEC, drop_columns={"visits.status"})
    for sql in ('SELECT COUNT(*) FROM visits WHERE status = 1', 'SELECT COUNT(*) FROM visits WHERE "status" = 1'):
        rows, error = spec_lib.run_sql(con, sql)
        assert rows is None and error


def test_results_compare_as_bags():
    assert spec_lib.same_result([(1, "a"), (2, "b")], [("b", 2), ("a", 1)])
    assert spec_lib.same_result([(2.0,)], [(2,)])
    assert not spec_lib.same_result([(1,)], [(1,), (1,)])
    assert spec_lib.contains_result([("A", 5), ("B", 7)], [(7,), (5,)])
    assert not spec_lib.contains_result([("A", 5)], [(6,)])
    assert spec_lib.contains_result([(1, 2), (1, 3)], [(1,), (2,)])            # the first row has to give up its place
    assert not spec_lib.contains_result([(1, k) for k in range(60)], [(1,)] * 59 + [(99,)])      # and this ends quickly


def test_context_leaves_out_what_was_dropped():
    ctx = spec_lib.render_context(SPEC, drop_columns={"visits.fee"}, blank_docs={"doctors.dept"})
    assert "fee" not in ctx and "Department code" not in ctx and "- dept INTEGER" in ctx
    ctx = spec_lib.render_context(SPEC, drop_tables={"visits"})
    assert "visits" not in ctx and "Foreign keys" not in ctx


def test_hints_naming_a_dropped_column_go_with_it():
    spec = dict(SPEC, glossary=[{"term": "", "definition": "free visit refers to FEE = 0"},
                                {"term": "", "definition": "done refers to status = 1"}])
    assert "free visit" in spec_lib.render_context(spec, drop_columns={"visits.fee"})  # synthetic terms always stay
    spec["meta"] = {"terms_name_columns": True}
    ctx = spec_lib.render_context(spec, drop_columns={"visits.fee"})
    assert "free visit" not in ctx and "done refers to status" in ctx
    assert "free visit" in spec_lib.render_context(spec)


def test_term_mentions():
    assert spec_lib.mentions("How many Gold Circle members joined?", "Gold Circle member")
    assert not spec_lib.mentions("How many gold circles?", "Gold Circle member")
