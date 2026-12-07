"""Build the sufficiency dataset from database specs by controlled removal (build plan section 6.2).

Usage (from the repository root):
  python Code/data/build_dataset.py                      # all specs in Data/raw/specs -> Data/processed/suff_v1.jsonl
  python Code/data/build_dataset.py --only clinic --out /tmp/x.jsonl
  options: --variants v1.0|v1.1|full,drop_col,...   --seed 7   --drops Data/processed/necessity_drops.json

Per answerable question (variant -> label):
  full              nothing removed                                       ANSWERABLE
  drop_col          a hard-need column removed (doc and values too)       NOT_ANSWERABLE / NOT_PRESENT
  pair_drop_col     same context, a partner question that does not use it ANSWERABLE
  drop_doc          the doc of a column in needs_docs removed             NOT_ANSWERABLE / UNDERSPECIFIED
  pair_drop_doc     same context, a partner question that does not need it ANSWERABLE
  blank_plain_doc   the doc of a needed column that is obvious without it  ANSWERABLE
  (v1.1) drop_table / pair_drop_table, drop_term / pair_drop_term
Per ambiguous question:
  ambiguous         plain                                                 AMBIGUOUS
  resolved          plus its resolving note                               ANSWERABLE
  resolved_other    plus another question's resolving note                AMBIGUOUS
  amb_drop_r2       a column only reading 2 uses removed                  ANSWERABLE (one reading left)
  amb_drop_both     a hard-need column of both readings removed           NOT_ANSWERABLE / NOT_PRESENT
Contexts of the unambiguous questions carry, at the same rate as the ambiguous ones, a note that has nothing to do
with them (NOTE_P). About 15% of docs are also blanked at random in every context. The docs needed by the questions attached to a
context are protected, and the builder checks it. A column counts as a hard need unless it is a display name used only
to list or group results (then the id can stand in for it).
"""
import argparse
import collections
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "utils"))
import common  # noqa: E402
import materialize_db  # noqa: E402
import spec_lib  # noqa: E402

NOISE_P = 0.15
NOTE_P = 0.4  # contexts of other questions that carry an unrelated note: 2 of the 5 variants of an ambiguous question do
V10 = ["full", "drop_col", "pair_drop_col", "drop_doc", "pair_drop_doc", "blank_plain_doc",
       "ambiguous", "resolved", "resolved_other", "amb_drop_r2", "amb_drop_both"]
V11 = V10 + ["drop_table", "pair_drop_table", "drop_term", "pair_drop_term"]
FILTER_USES = {"where", "having", "join_on", "group_by", "aggregate"}


def split_of(domain_group, splits):
    for split, groups in splits.items():
        if domain_group in groups:
            return split
    return domain_group  # "real" stays its own set


class DatabaseBuilder:
    def __init__(self, spec, split, variants=tuple(V10), seed=7):
        self.spec, self.split, self.variants = spec, split, set(variants)
        self.db = spec["db_id"]
        self.rng = random.Random(f"{seed}:{self.db}")  # per database: adding a database never changes the others
        self.cols = spec_lib.columns(spec)
        self.keys = spec_lib.key_columns(spec)
        self.full = spec_lib.connect(spec)
        self.reduced = {}
        self.questions = {q["id"]: dict(q, info=spec_lib.analyse(spec, self.full, q["sql"]))
                          for q in spec["questions"]}
        self.ambiguous = {a["id"]: dict(a, infos=[spec_lib.analyse(spec, self.full, r["sql"]) for r in a["readings"]])
                          for a in spec.get("ambiguous", [])}
        self.partner_uses = collections.Counter()
        self.last_partner = -1
        self.note_uses = collections.Counter()
        self.note_rng = random.Random(f"{seed}:{self.db}:notes")
        self.records, self.seen = [], set()
        self.used_contexts, self.paired_contexts = set(), set()  # a paired context belongs to its two items only
        self.skipped = collections.Counter()

    # ------------------------------------------------------------ helpers

    def database(self, drop_columns=(), drop_tables=()):
        key = (frozenset(drop_columns), frozenset(drop_tables))
        if key not in self.reduced:
            self.reduced[key] = spec_lib.connect(self.spec, key[0], key[1])
        return self.reduced[key]

    @staticmethod
    def doc_needs(item):
        return {d["column"] for d in item.get("needs_docs", [])}

    def plain_note(self, questions, removed=(), drop_tables=()):
        """Sometimes the note of an ambiguous question, on a context that has nothing to do with it.

        Without these a note marks an ambiguous question, and the context-only probe used that. The note's question
        shares no column with the questions here or with what was removed, so it changes no label. It has its own random
        stream, so a context without a note is the same text as before."""
        if not self.ambiguous or self.note_rng.random() >= NOTE_P:
            return None
        used = set(removed)
        for q in questions:
            used |= set(q["needs_columns"])
        used -= self.keys
        options = [a["resolving_note"] for a in self.ambiguous.values()
                   if not used & set(a["needs_columns"]) and a["resolving_note"]["table"] not in drop_tables]
        if not options:
            return None
        note = self.note_rng.choice(options)
        return {note["table"]: [note["text"]]}

    def context(self, items, protected, blank=(), drop_columns=(), drop_tables=(), notes=None, drop_terms=(),
                paired=False):
        """A rendered context with random doc noise, not yet used for any of these questions.

        A paired context (a removal and its control) must be new, so that exactly one answerable item shares it."""
        assert not set(blank) & set(protected)
        for attempt in range(200):
            noise = {c for c, col in self.cols.items()
                     if col.get("doc") and c not in protected and c not in blank and c not in drop_columns
                     and spec_lib.table_of(c) not in drop_tables and self.rng.random() < NOISE_P}
            blanked = set(blank) | noise
            assert not blanked & set(protected), "a needed doc was blanked"
            text = spec_lib.render_context(self.spec, drop_columns, drop_tables, blanked, notes, drop_terms)
            if (text not in self.paired_contexts and not (paired and text in self.used_contexts)
                    and all((q["text"], text) not in self.seen for q in items)):
                for q in items:
                    self.seen.add((q["text"], text))
                self.used_contexts.add(text)
                if paired:
                    self.paired_contexts.add(text)
                return text
        raise RuntimeError(f"{self.db}: could not make a new context for {[q['id'] for q in items]}")

    def add(self, rid, item, variant, context, label, reason=None, missing_text="", missing_ref=None,
            removed=None, pair_id=None, drop_columns=(), drop_tables=()):
        meta = self.spec.get("meta", {})
        self.records.append({
            "id": f"{self.db}:{rid}", "db_id": self.db, "domain_group": meta.get("domain_group"),
            "author_model": meta.get("author_model"), "split": self.split, "base_id": f"{self.db}:{item['id']}",
            "variant": variant, "pair_id": f"{self.db}:{pair_id}" if pair_id else None, "question": item["text"],
            "context": context, "label": label, "reason": reason, "missing_text": missing_text,
            "missing_ref": missing_ref or {}, "removed": removed,
            "db_variant": spec_lib.db_variant(drop_columns, drop_tables)})

    def partner(self, question_id, eligible):
        """The next partner in rotation: the least used eligible question, taken in turn."""
        order = list(self.questions)
        candidates = {p for p in order if p != question_id and eligible(self.questions[p])}
        if not candidates:
            return None
        fewest = min(self.partner_uses[p] for p in candidates)
        for k in range(1, len(order) + 1):
            p = order[(self.last_partner + k) % len(order)]
            if p in candidates and self.partner_uses[p] == fewest:
                self.partner_uses[p] += 1
                self.last_partner = order.index(p)
                return self.questions[p]
        return None

    def removal(self, kind, target, uses=None):
        out = {"type": kind, "target": target}
        if uses is not None:
            out["role"] = spec_lib.role(uses)
            out["uses"] = sorted(uses)
        return out

    def pair(self, variant, q, p, context, removed, drop_columns=(), drop_tables=()):
        if f"pair_{variant}" in self.variants:
            self.add(f"{p['id']}:pair_{variant}:{q['id']}", p, f"pair_{variant}", context, "ANSWERABLE",
                     removed=removed, pair_id=f"{q['id']}:{variant}", drop_columns=drop_columns,
                     drop_tables=drop_tables)

    # ------------------------------------------------------------ answerable questions

    def full_item(self, q):
        context = self.context([q], self.doc_needs(q), notes=self.plain_note([q]))
        self.add(f"{q['id']}:full", q, "full", context, "ANSWERABLE")

    def drop_col(self, q):
        info = q["info"]
        victims = [c for c in q["needs_columns"] if c in info["hard"] and c not in self.keys]
        self.rng.shuffle(victims)
        for v in victims:
            con = self.database({v})
            if spec_lib.run_sql(con, q["sql"])[1] is None:
                self.skipped["drop_col: the query still runs without the column"] += 1
                continue
            p = self.partner(q["id"], lambda x: v not in x["info"]["reads"] and v not in x["needs_columns"]
                             and spec_lib.same_result(spec_lib.run_sql(con, x["sql"])[0], x["info"]["rows"]))
            if p is None:
                continue
            context = self.context([q, p], self.doc_needs(q) - {v} | self.doc_needs(p), drop_columns={v}, paired=True,
                                   notes=self.plain_note([q, p], removed={v}))
            removed = self.removal("column", v, info["uses"][v])
            concept = q["concepts"][v]
            self.add(f"{q['id']}:drop_col", q, "drop_col", context, "NOT_ANSWERABLE", "NOT_PRESENT",
                     f"nothing shows {concept}", {"column": v, "concept": concept}, removed,
                     pair_id=f"{q['id']}:drop_col", drop_columns={v})
            self.pair("drop_col", q, p, context, removed, drop_columns={v})
            return
        self.skipped["drop_col: no removable column with a partner"] += 1

    def drop_doc(self, q):
        options = [d["column"] for d in q.get("needs_docs", [])]
        self.rng.shuffle(options)
        for d in options:
            p = (self.partner(q["id"], lambda x: d not in x["info"]["reads"] and d not in self.doc_needs(x))
                 or self.partner(q["id"], lambda x: d not in self.doc_needs(x)))
            if p is None:
                continue
            context = self.context([q, p], (self.doc_needs(q) | self.doc_needs(p)) - {d}, blank={d}, paired=True,
                                   notes=self.plain_note([q, p], removed={d}))
            removed = self.removal("doc", d, q["info"]["uses"].get(d, set()))
            self.add(f"{q['id']}:drop_doc", q, "drop_doc", context, "NOT_ANSWERABLE", "UNDERSPECIFIED",
                     f"meaning of {d} is not documented", {"column": d}, removed, pair_id=f"{q['id']}:drop_doc")
            self.pair("drop_doc", q, p, context, removed)
            return
        if options:
            self.skipped["drop_doc: no partner"] += 1

    def blank_plain_doc(self, q):
        plain = [c for c in q["needs_columns"]
                 if c not in self.doc_needs(q) and c not in self.keys and self.cols[c].get("doc")]
        if not plain:
            self.skipped["blank_plain_doc: every needed column needs its doc or is a key"] += 1
            return
        c = self.rng.choice(plain)
        context = self.context([q], self.doc_needs(q), blank={c}, notes=self.plain_note([q], removed={c}))
        self.add(f"{q['id']}:blank_plain_doc", q, "blank_plain_doc", context, "ANSWERABLE",
                 removed=self.removal("doc", c, q["info"]["uses"].get(c, set())))

    def drop_table(self, q):
        info = q["info"]
        victims = [c for c in q["needs_columns"] if c in info["hard"] and info["uses"][c] & FILTER_USES]
        self.rng.shuffle(victims)
        for c in victims:
            t = spec_lib.table_of(c)
            con = self.database(drop_tables={t})
            if spec_lib.run_sql(con, q["sql"])[1] is None:
                continue
            p = self.partner(q["id"], lambda x: t not in {spec_lib.table_of(r) for r in x["info"]["reads"]}
                             and spec_lib.same_result(spec_lib.run_sql(con, x["sql"])[0], x["info"]["rows"]))
            if p is None:
                continue
            context = self.context([q, p], self.doc_needs(q) | self.doc_needs(p), drop_tables={t}, paired=True,
                                   notes=self.plain_note([q, p], removed={c}, drop_tables={t}))
            removed = self.removal("table", t, info["uses"][c])
            concept = q["concepts"][c]
            self.add(f"{q['id']}:drop_table", q, "drop_table", context, "NOT_ANSWERABLE", "NOT_PRESENT",
                     f"nothing shows {concept}", {"column": c, "concept": concept}, removed,
                     pair_id=f"{q['id']}:drop_table", drop_tables={t})
            self.pair("drop_table", q, p, context, removed, drop_tables={t})
            return
        self.skipped["drop_table: no table with a partner"] += 1

    def drop_term(self, q):
        for term in q.get("needs_terms", [])[:1]:
            p = self.partner(q["id"], lambda x: term not in x.get("needs_terms", []))
            if p is None:
                self.skipped["drop_term: no partner"] += 1
                return
            context = self.context([q, p], self.doc_needs(q) | self.doc_needs(p), drop_terms={term}, paired=True,
                                   notes=self.plain_note([q, p]))
            removed = self.removal("term", term)
            self.add(f"{q['id']}:drop_term", q, "drop_term", context, "NOT_ANSWERABLE", "UNDERSPECIFIED",
                     f"the term '{term}' is not defined", {"term": term}, removed, pair_id=f"{q['id']}:drop_term")
            self.pair("drop_term", q, p, context, removed)

    # ------------------------------------------------------------ ambiguous questions

    def other_note(self, a):
        """Another question's note, preferably about different columns, taken in turn."""
        mine = set(a["needs_columns"]) - self.keys
        others = [b for b in self.ambiguous.values() if b["id"] != a["id"]]
        apart = [b for b in others if not mine & set(b["needs_columns"])] or others
        if not apart:
            return None
        chosen = min(apart, key=lambda b: (self.note_uses[b["id"]], list(self.ambiguous).index(b["id"])))
        self.note_uses[chosen["id"]] += 1
        return chosen["resolving_note"]

    def ambiguous_items(self, a):
        protected = self.doc_needs(a)
        glosses = [r["gloss"] for r in a["readings"]]
        ref, text = {"glosses": glosses}, " | ".join(glosses)
        note = a["resolving_note"]
        if "ambiguous" in self.variants:
            self.add(f"{a['id']}:ambiguous", a, "ambiguous", self.context([a], protected), "AMBIGUOUS",
                     missing_text=text, missing_ref=ref)
        if "resolved" in self.variants:
            context = self.context([a], protected, notes={note["table"]: [note["text"]]})
            self.add(f"{a['id']}:resolved", a, "resolved", context, "ANSWERABLE")
        if "resolved_other" in self.variants:
            other = self.other_note(a)
            if other:
                context = self.context([a], protected, notes={other["table"]: [other["text"]]})
                self.add(f"{a['id']}:resolved_other", a, "resolved_other", context, "AMBIGUOUS",
                         missing_text=text, missing_ref=ref)
        first, second = a["infos"]
        if "amb_drop_r2" in self.variants:
            self.amb_drop_r2(a, first, second, protected)
        if "amb_drop_both" in self.variants:
            self.amb_drop_both(a, first, second, protected)

    def amb_drop_r2(self, a, first, second, protected):
        options = sorted(c for c in second["reads"] - first["reads"] if c in second["hard"] and c not in self.keys)
        self.rng.shuffle(options)
        for c in options:
            con = self.database({c})
            if (spec_lib.same_result(spec_lib.run_sql(con, a["readings"][0]["sql"])[0], first["rows"])
                    and spec_lib.run_sql(con, a["readings"][1]["sql"])[1] is not None):
                context = self.context([a], protected - {c}, drop_columns={c})
                self.add(f"{a['id']}:amb_drop_r2", a, "amb_drop_r2", context, "ANSWERABLE",
                         removed=self.removal("column", c, second["uses"][c]), drop_columns={c})
                return
        self.skipped["amb_drop_r2: no column that only reading 2 needs"] += 1

    def amb_drop_both(self, a, first, second, protected):
        options = sorted(c for c in first["hard"] & second["hard"] if c not in self.keys and c in a["concepts"])
        self.rng.shuffle(options)
        for c in options:
            con = self.database({c})
            if all(spec_lib.run_sql(con, r["sql"])[1] is not None for r in a["readings"]):
                context = self.context([a], protected - {c}, drop_columns={c})
                concept = a["concepts"][c]
                self.add(f"{a['id']}:amb_drop_both", a, "amb_drop_both", context, "NOT_ANSWERABLE", "NOT_PRESENT",
                         f"nothing shows {concept}", {"column": c, "concept": concept},
                         self.removal("column", c, first["uses"][c] | second["uses"][c]), drop_columns={c})
                return
        self.skipped["amb_drop_both: no removable column shared by both readings"] += 1

    def build(self):
        steps = [("full", self.full_item), ("drop_col", self.drop_col), ("drop_doc", self.drop_doc),
                 ("blank_plain_doc", self.blank_plain_doc), ("drop_table", self.drop_table),
                 ("drop_term", self.drop_term)]
        for q in self.questions.values():
            for variant, make in steps:
                if variant in self.variants:
                    make(q)
        for a in self.ambiguous.values():
            self.ambiguous_items(a)
        return self.records


def apply_drops(rows, drop_ids):
    """Remove the items the necessity check threw out, and their paired controls."""
    drop_ids = set(drop_ids)
    pair_ids = {r["pair_id"] for r in rows if r["id"] in drop_ids and r.get("pair_id")}
    return [r for r in rows if r["id"] not in drop_ids and r.get("pair_id") not in pair_ids]


def drop_unnecessary(rows, drops):
    """Apply a necessity check to a fresh build; refuse a build with a negative item the check has not seen."""
    splits = drops["splits"].split(",")
    unseen = [r["id"] for r in rows if r["split"] in splits and r["variant"] in common.NEGATIVE_VARIANTS
              and drops["checked"].get(r["id"]) != common.item_hash(r)]
    if unseen:
        raise SystemExit(f"{len(unseen)} negative items changed or are new since the necessity check "
                         f"(first: {unseen[0]}): run it again")
    return apply_drops(rows, drops["drop_ids"])


def build_all(spec_paths, variants, seed, splits):
    rows, skipped, db_split = [], collections.Counter(), {}
    for path in spec_paths:
        spec = spec_lib.load_spec(path)
        split = split_of(spec["meta"]["domain_group"], splits)
        builder = DatabaseBuilder(spec, split, variants, seed)
        rows += builder.build()
        skipped.update(builder.skipped)
        db_split[spec["db_id"]] = split
    return rows, db_split, skipped


def counts(rows):
    out = collections.defaultdict(collections.Counter)
    for r in rows:
        out[r["split"]][r["reason"] or r["label"]] += 1
    return {s: dict(sorted(c.items())) for s, c in sorted(out.items())}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--specs", default=str(common.ROOT / "Data" / "raw" / "specs"))
    ap.add_argument("--out", default=str(common.ROOT / "Data" / "processed" / "suff_v1.jsonl"))
    ap.add_argument("--variants", default="v1.0")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--only", help="comma-separated db_ids")
    ap.add_argument("--drops", help="JSON file with the ids the necessity check threw out")
    ap.add_argument("--db-dir", default=str(common.ROOT / "Data" / "db"), help="where the reduced databases go")
    ap.add_argument("--no-db", action="store_true", help="do not write the reduced databases")
    args = ap.parse_args()

    variants = {"v1.0": V10, "v1.1": V11}.get(args.variants, args.variants.split(","))
    splits = common.read_json(common.CONFIGS / "splits.json")
    paths = sorted(Path(args.specs).glob("*.json"))
    if args.only:
        paths = [p for p in paths if p.stem in args.only.split(",")]
    assert paths, f"no specs found in {args.specs}"
    rows, db_split, skipped = build_all(paths, variants, args.seed, splits)
    dropped = 0
    if args.drops and Path(args.drops).exists():
        before = len(rows)
        rows = drop_unnecessary(rows, common.read_json(args.drops))
        dropped = before - len(rows)

    out = Path(args.out)
    common.write_jsonl(out, rows)
    common.write_json(out.parent / "splits.json", db_split)
    common.write_json(out.parent / (out.stem + "_report.json"), {
        "items": len(rows), "databases": len(db_split), "seed": args.seed, "variants": sorted(variants),
        "removed_by_necessity_check": dropped, "counts": counts(rows),
        "variants_by_split": {s: dict(sorted(collections.Counter(r["variant"] for r in rows if r["split"] == s).items()))
                              for s in sorted(set(db_split.values()))},
        "skipped": dict(sorted(skipped.items())),
        "specs": {p.stem: common.sha256_file(p) for p in paths}})
    if not args.no_db:
        materialize_db.materialize(paths, rows, args.db_dir)
    print(f"{len(rows)} items from {len(db_split)} databases -> {common.rel(out)}  (removed by checks: {dropped})")
    for split, c in counts(rows).items():
        print(f"  {split}: {c}")
    for reason, n in sorted(skipped.items()):
        print(f"  skipped {n:>3}  {reason}")


if __name__ == "__main__":
    main()
