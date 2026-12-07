"""Validate a database spec, format v1 (build plan section 6.1; format in Project Notes/pilot/README.md).

Usage:  python Code/data/validate_spec.py Data/raw/specs/<db>.json [more.json ...] [--relaxed]
Exit code 1 when there are errors. Warnings are advice: read each one and fix the real ones.
--relaxed skips the size requirements (used for the small example spec). Standard library only.
"""
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "utils"))
import spec_lib  # noqa: E402

GROUPS = ["healthcare", "food_service", "transport", "education", "media_library", "retail",
          "hospitality_property", "finance", "logistics", "human_resources", "real"]
AUTHORS = ["opus", "sonnet", "haiku", "human", "bird"]
TYPES = {"INTEGER": int, "TEXT": str, "REAL": (int, float)}
VAGUE = r"\b(recent|recently|top|best|worst|popular|active|big|biggest|large|largest|busy|busiest|main|major|common|" \
        r"frequent|good|strong|weak|new|old|high|low|important|typical|usual)\b"
CODED_NAME = r"(status|type|kind|grade|code|level|plan|tier|category|flag|state|mode|class|band|group|stage)"
UNIT_NAME = r"(amount|price|fee|cost|duration|distance|weight|length|rate|salary|balance|total|size|capacity|score)"
MAX_CONTEXT_CHARS = 3900  # about 1,300 tokens, so that the full prompt stays under 2,048


def validate(spec, file_stem=None, relaxed=False):
    errs, warns = [], []
    err, warn = errs.append, warns.append

    # ---- top level
    for key in ("db_id", "domain", "tables", "questions", "ambiguous"):
        if key not in spec:
            err(f"missing top-level key '{key}'")
    if errs:
        return errs, warns
    if file_stem and spec["db_id"] != file_stem:
        err(f"db_id '{spec['db_id']}' must equal the file name '{file_stem}'")
    meta = spec.get("meta", {})
    if meta.get("spec_version") != 1:
        err("meta.spec_version must be 1")
    if not relaxed and meta.get("domain_group") not in GROUPS:
        err(f"meta.domain_group must be one of {GROUPS[:-1]}")
    if meta.get("author_model") not in AUTHORS:
        err(f"meta.author_model must be one of {AUTHORS}")

    # ---- tables
    names = [t["name"] for t in spec["tables"]]
    if len(set(names)) != len(names):
        err("duplicate table names")
    if not relaxed and not 5 <= len(spec["tables"]) <= 6:
        err(f"{len(spec['tables'])} tables (need 5 or 6)")
    total_columns = 0
    for t in spec["tables"]:
        tn = t["name"]
        if not re.fullmatch(r"[a-z][a-z0-9_]*", tn):
            err(f"table name '{tn}' must be lower_snake_case")
        if len(t.get("description", "").split()) > 14:
            warn(f"{tn}: shorten the table description (14 words at most)")
        cols = [c["name"] for c in t["columns"]]
        total_columns += len(cols)
        if len(set(cols)) != len(cols):
            err(f"{tn}: duplicate column names")
        if not relaxed and not 3 <= len(cols) <= 8:
            err(f"{tn}: {len(cols)} columns (need 3 to 8)")
        if sum(bool(c.get("label")) for c in t["columns"]) > 1:
            err(f"{tn}: at most one column may have \"label\": true")
        for c in t["columns"]:
            cn = f"{tn}.{c['name']}"
            if not re.fullmatch(r"[a-z][a-z0-9_]*", c["name"]):
                err(f"column name '{cn}' must be lower_snake_case")
            if c.get("type") not in TYPES:
                err(f"{cn}: type must be INTEGER, TEXT or REAL")
            if not c.get("doc", "").strip():
                err(f"{cn}: every column needs a one-sentence doc")
            elif len(c["doc"].split()) > 18:
                warn(f"{cn}: doc is long ({len(c['doc'].split())} words); keep it under 18")
            if c.get("label") and c.get("type") != "TEXT":
                err(f"{cn}: a label column must be TEXT")
        rows = t.get("rows", [])
        if not relaxed and not 8 <= len(rows) <= 14:
            err(f"{tn}: {len(rows)} rows (need 10 to 12)")
        elif not relaxed and not 10 <= len(rows) <= 12:
            warn(f"{tn}: {len(rows)} rows (10 to 12 is the target)")
        for r in rows:
            if len(r) != len(cols):
                err(f"{tn}: row has {len(r)} values for {len(cols)} columns: {r}")
                continue
            for c, v in zip(t["columns"], r):
                if v is not None and c.get("type") in TYPES and (not isinstance(v, TYPES[c["type"]]) or
                                                                 isinstance(v, bool)):
                    err(f"{tn}.{c['name']}: value {v!r} is not {c['type']}")
        for i, c in enumerate(t["columns"]):
            if c.get("pk") and rows and len({r[i] for r in rows if len(r) == len(cols)}) != len(rows):
                err(f"{tn}.{c['name']}: primary key values repeat")
    if total_columns > 30 and not relaxed:
        err(f"{total_columns} columns in total (keep it to 30 at most)")
    if errs:
        return errs, warns

    cols = spec_lib.columns(spec)
    keys = spec_lib.key_columns(spec)
    values = {}
    for t in spec["tables"]:
        for i, c in enumerate(t["columns"]):
            values[f"{t['name']}.{c['name']}"] = [r[i] for r in t["rows"]]
    for pair in spec.get("foreign_keys", []):
        child, parent = pair
        if child not in cols or parent not in cols:
            err(f"foreign key refers to an unknown column: {child} -> {parent}")
            continue
        orphans = {v for v in values[child] if v is not None} - set(values[parent])
        if orphans:
            err(f"foreign key {child} -> {parent}: values {sorted(map(str, orphans))[:5]} have no parent row")

    con = spec_lib.connect(spec)

    def check_sql(owner, sql):
        if '"' in sql:
            err(f"{owner}: no double-quoted identifiers or strings in SQL (use single quotes for text)")
        if re.search(r"'now'|\bcurrent_(date|time|timestamp)\b", sql, re.I):
            err(f"{owner}: no current-date functions (the result must not depend on the day it runs)")
        if not re.match(r"\s*(select|with)\b", sql, re.I) or ";" in sql.strip().rstrip(";"):
            err(f"{owner}: SQL must be one SELECT statement")
            return None
        info = spec_lib.analyse(spec, con, sql)
        if info["error"]:
            err(f"{owner}: SQL error: {info['error']}")
            return None
        rows = info["rows"]
        if not rows or (len(rows) == 1 and all(v in (None, 0) for v in rows[0])):
            err(f"{owner}: SQL returns nothing, 0 or NULL on your rows; it must return a real result")
        return info

    # ---- glossary
    glossary = spec.get("glossary", [])
    terms = [g.get("term", "") for g in glossary]
    if not relaxed and not 3 <= len(glossary) <= 4:
        err(f"glossary has {len(glossary)} entries (need 3 or 4)")
    for g in glossary:
        if not g.get("term") or not g.get("definition"):
            err("every glossary entry needs a term and a definition")
        if g.get("term") and re.fullmatch(VAGUE.replace(r"\b", ""), g["term"].strip().lower()):
            err(f"glossary term '{g['term']}' is an ordinary vague word; use house jargon or a proper name")
    if len(set(t.lower() for t in terms)) != len(terms):
        err("duplicate glossary terms")

    # ---- questions
    seen_ids, seen_texts = set(), set()
    term_users = {}
    with_docs, with_terms, doc_columns = 0, 0, set()

    def check_common(item, qid):
        text = item.get("text", "")
        if qid in seen_ids:
            err(f"{qid}: duplicate id")
        seen_ids.add(qid)
        if not text.strip():
            err(f"{qid}: no text")
        if text.strip().lower() in seen_texts:
            err(f"{qid}: the same question text appears twice")
        seen_texts.add(text.strip().lower())
        if re.search(r"\b(columns?|tables?|schema|database|rows?|records?)\b", text, re.I):
            warn(f"{qid}: the question uses database words; ask as a business user would")
        listed = item.get("needs_terms", [])
        for term in listed:
            if term not in terms:
                err(f"{qid}: needs_terms '{term}' is not in the glossary")
            elif not spec_lib.mentions(text, term):
                err(f"{qid}: the question must contain the term '{term}' it needs")
            term_users.setdefault(term, []).append(qid)
        for term in terms:
            if term and term not in listed and spec_lib.mentions(text, term):
                err(f"{qid}: contains the glossary term '{term}' but does not list it in needs_terms")

        needed = item.get("needs_columns", [])
        if not needed:
            err(f"{qid}: needs_columns is empty")
        for c in needed:
            if c not in cols:
                err(f"{qid}: unknown needed column {c}")
            phrase = item.get("concepts", {}).get(c, "").strip()
            if not phrase:
                err(f"{qid}: concepts has no phrase for {c}")
            elif len(phrase.split()) < 2 or phrase.lower().replace(" ", "_") == c.split(".")[-1]:
                warn(f"{qid}: concept phrase for {c} should say it in the question's own words, e.g. "
                     f"\"each doctor's specialty\"")
        for d in item.get("needs_docs", []):
            c = d.get("column")
            if c not in needed:
                err(f"{qid}: needs_docs column {c} must also be in needs_columns")
            elif not cols.get(c, {}).get("doc"):
                err(f"{qid}: {c} has no doc to remove")
            if not d.get("fact"):
                err(f"{qid}: a needs_docs entry has no fact")
            doc_columns.add(c)

    def looks_coded(c):
        kind, name, vals = cols[c]["type"], c.split(".")[1], [v for v in values[c] if v is not None]
        if re.search(CODED_NAME, name) and len(set(vals)) <= 8:
            return True
        if kind in ("INTEGER", "REAL") and re.search(UNIT_NAME, name):
            return True
        return kind == "TEXT" and bool(vals) and all(len(str(v)) <= 3 for v in vals)

    for q in spec["questions"]:
        qid = q.get("id", "?")
        check_common(q, qid)
        info = check_sql(qid, q.get("sql", ""))
        if info is None:
            continue
        for c in q.get("needs_columns", []):
            if c in cols and c not in info["reads"]:
                err(f"{qid}: needs_columns lists {c} but the SQL never reads it")
        for c in sorted(info["reads"] - set(q.get("needs_columns", [])) - keys):
            err(f"{qid}: the SQL reads {c}; add it to needs_columns (only pure join keys may be left out)")
        if not (info["hard"] & set(q.get("needs_columns", [])) - keys):
            warn(f"{qid}: no needed column can be removed (only keys or display names); it gets no drop_col variant")
        doc_listed = {d.get("column") for d in q.get("needs_docs", [])}
        for c in q.get("needs_columns", []):
            if c in cols and c not in doc_listed and c not in keys and looks_coded(c):
                warn(f"{qid}: {c} looks coded or unit-bearing; list it in needs_docs if a reader needs its doc")
        with_docs += bool(q.get("needs_docs"))
        with_terms += bool(q.get("needs_terms"))
        if re.search(VAGUE, q.get("text", ""), re.I):
            warn(f"{qid}: contains a vague word; make sure only one reading is possible (or move it to ambiguous)")

    # ---- ambiguous questions
    only_second, shared_hard = 0, 0
    for a in spec["ambiguous"]:
        aid = a.get("id", "?")
        check_common(a, aid)
        if a.get("needs_terms"):
            err(f"{aid}: ambiguous questions may not use glossary terms")
        readings = a.get("readings", [])
        if len(readings) != 2:
            err(f"{aid}: need exactly 2 readings")
            continue
        infos = [check_sql(f"{aid} reading {i + 1}", r.get("sql", "")) for i, r in enumerate(readings)]
        if any(i is None for i in infos):
            continue
        if spec_lib.same_result(infos[0]["rows"], infos[1]["rows"]):
            err(f"{aid}: both readings return the same result; they must differ on your rows")
        for n, (r, info) in enumerate(zip(readings, infos), start=1):
            if not r.get("gloss"):
                err(f"{aid} reading {n}: no gloss")
            listed = set(r.get("columns", []))
            for c in sorted(listed - info["reads"]):
                err(f"{aid} reading {n}: columns lists {c} but that SQL never reads it")
            for c in sorted(info["reads"] - listed - keys):
                err(f"{aid} reading {n}: the SQL reads {c}; add it to this reading's columns")
            for c in sorted((listed | info["reads"]) - keys - set(a.get("needs_columns", []))):
                err(f"{aid}: add {c} to needs_columns (it must list every column either reading uses)")
        only_second += bool((infos[1]["hard"] - infos[0]["reads"]) - keys)
        shared_hard += bool((infos[0]["hard"] & infos[1]["hard"]) - keys)
        note = a.get("resolving_note", {})
        if note.get("table") not in names or not note.get("text"):
            err(f"{aid}: resolving_note needs an existing table and a text")
        elif any(spec_lib.mentions(note["text"], t) for t in terms if t):
            err(f"{aid}: the resolving note may not use a glossary term")

    # ---- counts
    if not relaxed:
        if not 10 <= len(spec["questions"]) <= 13:
            err(f"{len(spec['questions'])} questions (need 10 to 13)")
        if len(spec["ambiguous"]) != 8:
            err(f"{len(spec['ambiguous'])} ambiguous questions (need exactly 8)")
        if with_docs < 7:
            err(f"only {with_docs} questions have needs_docs (need at least 7)")
        if len(doc_columns) < 4:
            err(f"only {len(doc_columns)} different columns are in needs_docs (need at least 4 coded or unit columns)")
        if with_terms < 3:
            err(f"only {with_terms} questions have needs_terms (need 3)")
        if only_second < 5:
            err(f"only {only_second} ambiguous questions have a column that only reading 2 uses (need at least 5; a "
                f"display name used only for output does not count)")
        if shared_hard < 4:
            warn(f"only {shared_hard} ambiguous questions share a removable column between both readings (aim for 5+)")
    for term, users in term_users.items():
        if len(users) > 1:
            err(f"glossary term '{term}' is used by {users}; each term belongs to one question")
    for term in terms:
        if term and term not in term_users:
            warn(f"glossary term '{term}' is not used by any question")

    # ---- twins and size (look-alike names: PRACTIQ's similar-column sweep, see reverse_engineering/RE1_PRACTIQ.md)
    for i, a in enumerate(cols):
        for b in list(cols)[i + 1:]:
            if a in keys or b in keys:
                continue
            if len(set(values[a])) > 2 and values[a] == values[b]:
                warn(f"{a} and {b} hold the same values; no two columns may hold the same information")
            elif not (cols[a].get("label") or cols[b].get("label")) and \
                    SequenceMatcher(None, a.split(".")[1], b.split(".")[1]).ratio() > 0.9:
                warn(f"{a} and {b} have nearly the same name; check that neither can stand in for the other")
    notes = {}
    for a in spec["ambiguous"]:
        note = a.get("resolving_note", {})
        if note.get("table") in names and len(note.get("text", "")) > len(" ".join(notes.get(note["table"], []))):
            notes = {note["table"]: [note["text"]]}
    size = len(spec_lib.render_context(spec, notes=notes))
    if size > MAX_CONTEXT_CHARS:
        err(f"the visible description is {size} characters (limit {MAX_CONTEXT_CHARS}): shorten docs, table "
            f"descriptions, text values or glossary definitions, or drop a column")
    return errs, warns


def main(argv):
    relaxed = "--relaxed" in argv
    paths = [a for a in argv if not a.startswith("--")]
    if not paths:
        sys.exit(__doc__)
    bad = 0
    for p in paths:
        try:
            spec = spec_lib.load_spec(p)
            errs, warns = validate(spec, Path(p).stem, relaxed)
        except (ValueError, KeyError, TypeError) as e:
            errs, warns = [f"cannot read the spec: {type(e).__name__}: {e}"], []
        print(f"{p}: {len(errs)} errors, {len(warns)} warnings")
        for e in errs:
            print("  ERROR  ", e)
        for w in warns:
            print("  warning", w)
        bad += bool(errs)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
