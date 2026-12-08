"""Database specs: SQLite databases built from them, SQL runs, how a query uses columns, and the visible context.

A column is named "table.column" everywhere. Only the standard library is used (spec authors run the validator with
any Python 3.12 or newer).
"""
import hashlib
import json
import re
import sqlite3

# ---------------------------------------------------------------- reading a spec


def load_spec(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def columns(spec):
    """"table.column" -> column dict, in spec order."""
    return {f"{t['name']}.{c['name']}": c for t in spec["tables"] for c in t["columns"]}


def table_of(column):
    return column.split(".", 1)[0]


def key_columns(spec):
    """Primary keys and both ends of every foreign key."""
    keys = {k for k, c in columns(spec).items() if c.get("pk")}
    keys |= {x for pair in spec.get("foreign_keys", []) for x in pair}
    return keys


# ---------------------------------------------------------------- databases


def harden(con):
    """A missing column must be an error, never silently read as a text value (SQLite's double-quoted strings)."""
    con.setconfig(sqlite3.SQLITE_DBCONFIG_DQS_DML, False)
    con.setconfig(sqlite3.SQLITE_DBCONFIG_DQS_DDL, False)


def connect(spec, drop_columns=(), drop_tables=(), path=":memory:"):
    """A database holding the spec's rows, without the dropped columns and tables."""
    con = sqlite3.connect(path, cached_statements=0)
    harden(con)
    for t in spec["tables"]:
        if t["name"] in drop_tables:
            continue
        keep = [i for i, c in enumerate(t["columns"]) if f"{t['name']}.{c['name']}" not in drop_columns]
        ddl = ", ".join(f'"{t["columns"][i]["name"]}" {t["columns"][i]["type"]}' for i in keep)
        con.execute(f'CREATE TABLE "{t["name"]}" ({ddl})')
        con.executemany(f'INSERT INTO "{t["name"]}" VALUES ({",".join("?" * len(keep))})',
                        [[row[i] for i in keep] for row in t["rows"]])
    con.commit()
    return con


def run_sql(con, sql, max_steps=2000):
    """(rows, None) or (None, error text). A runaway query is stopped after max_steps thousand VM steps."""
    steps = [0]

    def progress():
        steps[0] += 1
        return 1 if steps[0] > max_steps else 0

    con.set_progress_handler(progress, 1000)
    try:
        return con.execute(sql).fetchall(), None
    except (sqlite3.Error, sqlite3.Warning, ValueError) as e:
        return None, str(e)
    finally:
        con.set_progress_handler(None, 1000)


_READ_ONLY = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE}


def run_select(con, sql, max_steps=2000):
    """run_sql for a query written by a model: only reading is allowed (no writes, no ATTACH, no PRAGMA)."""
    con.set_authorizer(lambda action, *_: sqlite3.SQLITE_OK if action in _READ_ONLY else sqlite3.SQLITE_DENY)
    try:
        return run_sql(con, sql, max_steps)
    finally:
        con.set_authorizer(None)


def read_columns(con, sql):
    """(set of columns the query reads, rows, error)."""
    seen = set()

    def authorise(action, first, second, db, source):
        if action == sqlite3.SQLITE_READ and second:
            seen.add(f"{first}.{second}")
        return sqlite3.SQLITE_OK

    con.set_authorizer(authorise)
    try:
        rows, error = run_sql(con, sql)
    finally:
        con.set_authorizer(None)
    return seen, rows, error


# ---------------------------------------------------------------- comparing results


def _value(v):
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, float):
        v = round(v, 2)
        return int(v) if v.is_integer() else v
    return v.strip() if isinstance(v, str) else v


def _bag(rows):
    """A result as a multiset of rows; row order, column names and column order are ignored."""
    return sorted(tuple(sorted(repr(_value(v)) for v in row)) for row in rows)


def same_result(a, b):
    return a is not None and b is not None and _bag(a) == _bag(b)


def contains_result(bigger, smaller):
    """True when every row of `smaller` is inside its own row of `bigger` (same number of rows, extra columns)."""
    if bigger is None or smaller is None or len(bigger) != len(smaller) or not smaller:
        return False
    big = [list(row) for row in _bag(bigger)]
    used = [False] * len(big)

    def fits(small_row, big_row):
        pool = list(big_row)
        for v in small_row:
            if v not in pool:
                return False
            pool.remove(v)
        return True

    small = _bag(smaller)

    def place(i):
        if i == len(small):
            return True
        for j, row in enumerate(big):
            if not used[j] and fits(small[i], row):
                used[j] = True
                if place(i + 1):
                    return True
                used[j] = False
        return False

    return len(smaller) <= 200 and place(0)


# ---------------------------------------------------------------- where a query uses a column

_TOKEN = re.compile(
    r"(?P<space>\s+)|(?P<comment>--[^\n]*|/\*.*?\*/)|(?P<string>'(?:[^']|'')*')|"
    r"(?P<quoted>\"(?:[^\"]|\"\")*\"|`[^`]*`|\[[^\]]*\])|(?P<number>\d+(?:\.\d+)?)|(?P<word>[A-Za-z_]\w*)|"
    r"(?P<op><>|!=|<=|>=|==|\|\||[(),.;*=<>+\-/%&|~?:])", re.S)
_AGGREGATES = {"count", "sum", "avg", "min", "max", "total", "group_concat", "string_agg"}
_KEYWORDS = set(
    "select from where group by having order limit offset join inner left right full outer cross natural on using as "
    "and or not in is null like glob between exists case when then else end union all intersect except distinct asc "
    "desc with over partition window rows range unbounded preceding following current row filter collate cast "
    "escape true false".split())
_FILTERS = {"where", "having", "join_on"}


def tokenize(sql):
    out = []
    for m in _TOKEN.finditer(sql):
        kind = m.lastgroup
        if kind in ("space", "comment"):
            continue
        text = m.group(0)
        if kind == "quoted":
            kind, text = "word", text[1:-1]
        out.append((kind, text))
    return out


def column_uses(sql, spec_columns, reads):
    """column -> set of places: select, where, having, join_on, group_by, order_by, plus 'aggregate'.

    `reads` (from read_columns) says which columns the query really reads; the tokens say where. A column that is read
    but cannot be located (SELECT *, NATURAL JOIN) gets 'unknown'.
    """
    toks = tokenize(sql)
    low = [t.lower() for _, t in toks]
    read = {c.lower(): c for c in reads}
    tables = {c.split(".")[0].lower() for c in spec_columns}

    alias = {}  # alias -> table
    for i, (kind, _) in enumerate(toks):
        if kind == "word" and low[i] in tables and i > 0:
            j = i + 1
            if j < len(toks) and low[j] == "as":
                j += 1
            if j < len(toks) and toks[j][0] == "word" and low[j] not in _KEYWORDS:
                alias.setdefault(low[j], set()).add(low[i])

    uses = {c: set() for c in reads}
    stack = [{"clause": "select", "agg": False, "filtering": False, "case": False}]
    for i, (kind, text) in enumerate(toks):
        frame = stack[-1]
        word = low[i]
        if word == "(":
            new = dict(frame)
            following = low[i + 1] if i + 1 < len(toks) else ""
            if i > 0 and low[i - 1] in _AGGREGATES:
                new["agg"] = True
            elif following in ("select", "with"):
                new = {"clause": "select", "agg": False, "case": False,
                       "filtering": frame["filtering"] or frame["case"] or frame["clause"] in _FILTERS}
            stack.append(new)
            continue
        if word == ")":
            if len(stack) > 1:
                stack.pop()
            continue
        if kind != "word":
            continue
        if word in _KEYWORDS:
            if word in ("select", "where", "having"):
                frame["clause"] = word
            elif word in ("from", "join"):
                frame["clause"] = "from"
            elif word in ("on", "using"):
                frame["clause"] = "join_on"
            elif word == "group":
                frame["clause"] = "group_by"
            elif word == "partition":
                frame["clause"] = "group_by"
            elif word == "order":
                frame["clause"] = "order_by"
            elif word in ("limit", "offset"):
                frame["clause"] = "limit"
            elif word in ("case", "when"):
                frame["case"] = True
            elif word in ("then", "else", "end"):
                frame["case"] = False
            continue
        if i + 1 < len(toks) and toks[i + 1][1] in ("(", "."):
            continue  # a function name or a table qualifier
        if i >= 2 and toks[i - 1][1] == ".":
            qualifier = low[i - 2]
            candidates = [f"{t}.{word}" for t in (alias.get(qualifier) or {qualifier})]
        else:
            if i > 0 and low[i - 1] == "as":
                continue  # a new name given to a result
            candidates = [c for c in read if c.split(".", 1)[1] == word]
        place = "where" if frame["filtering"] or frame["case"] else frame["clause"]
        for c in candidates:
            if c in read:
                uses[read[c]].add(place)
                if frame["agg"]:
                    uses[read[c]].add("aggregate")
    for found in uses.values():
        if not found:
            found.add("unknown")
    return uses


def role(uses):
    """PRACTIQ's two roles: a column used to filter (WHERE) or only to build the output (SELECT)."""
    return "WHERE" if uses & _FILTERS else "SELECT"


def is_label_only(column, uses, spec_columns):
    """A display-name column whose id can stand in for it: only listed or grouped by, never filtered or computed."""
    return bool(spec_columns.get(column, {}).get("label")) and bool(uses) and uses <= {"select", "group_by"}


def analyse(spec, con, sql):
    """Everything the builder needs to know about one query on the full database."""
    cols = columns(spec)
    reads, rows, error = read_columns(con, sql)
    reads = {c for c in reads if c in cols}
    uses = column_uses(sql, cols, reads) if not error else {}
    hard = {c for c in reads if not is_label_only(c, uses.get(c, set()), cols)}
    return {"reads": reads, "uses": uses, "hard": hard, "rows": rows, "error": error}


# ---------------------------------------------------------------- the visible context


def words(text):
    """The text as space-separated lower-case words, padded, so that `words(a) in words(b)` matches whole words."""
    return " " + " ".join(re.findall(r"[a-z0-9]+", text.lower())) + " "


def render_context(spec, drop_columns=(), drop_tables=(), blank_docs=(), notes=None, drop_terms=()):
    """What a model sees: tables, columns, docs, foreign keys, the first 3 rows of each table, business terms."""
    notes = notes or {}
    lines = [f"Database: {spec['db_id']} ({spec['domain']})"]
    samples = []
    for t in spec["tables"]:
        if t["name"] in drop_tables:
            continue
        keep = [i for i, c in enumerate(t["columns"]) if f"{t['name']}.{c['name']}" not in drop_columns]
        lines.append(f"Table {t['name']}: " + " ".join([t["description"]] + notes.get(t["name"], [])))
        for i in keep:
            c = t["columns"][i]
            name = f"{t['name']}.{c['name']}"
            doc = "" if name in blank_docs else c.get("doc", "")
            pk = " (primary key)" if c.get("pk") else ""
            lines.append(f"  - {c['name']} {c['type']}{pk}" + (f": {doc}" if doc else ""))
        names = ", ".join(t["columns"][i]["name"] for i in keep)
        rows = "; ".join(str(tuple(row[i] for i in keep)) for row in t["rows"][:3])
        samples.append(f"{t['name']}({names}): {rows}")

    def gone(column):
        return column in drop_columns or table_of(column) in drop_tables

    fks = [f"{a} -> {b}" for a, b in spec.get("foreign_keys", []) if not gone(a) and not gone(b)]
    if fks:
        lines.append("Foreign keys: " + ", ".join(fks))
    lines.append("Sample rows (first 3 per table):")
    lines += ["  " + s for s in samples]
    terms = [g for g in spec.get("glossary", []) if not g.get("term") or g["term"] not in drop_terms]
    if spec.get("meta", {}).get("terms_name_columns"):
        # Hints copied from a real database quote column names; a database without a column must not still name it.
        gone = [words(c.split(".", 1)[1]) for c in drop_columns] + [words(t) for t in drop_tables]
        terms = [g for g in terms if not any(name in words(g["definition"]) for name in gone)]
    if terms:
        lines.append("Business terms:")
        lines += [f"  - {g['term']}: {g['definition']}" if g.get("term") else f"  - {g['definition']}" for g in terms]
    return "\n".join(lines)


def db_variant(drop_columns=(), drop_tables=()):
    """Name of the database content a record sees ('full' or a short hash of what was dropped)."""
    if not drop_columns and not drop_tables:
        return "full"
    key = "|".join(sorted(drop_columns)) + "#" + "|".join(sorted(drop_tables))
    return "less_" + hashlib.sha256(key.encode("utf-8")).hexdigest()[:10]


def mentions(text, term):
    """Does a question use a glossary term (also in the plural)?"""
    pattern = r"(?<![A-Za-z0-9])" + re.escape(term.strip()) + r"(?:s|es)?(?![A-Za-z0-9])"
    return re.search(pattern, text, re.I) is not None
