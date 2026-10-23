"""Bounded-exhaustive specifications: every input inside a stated bound, not a sample.

Each test states a property, enumerates its whole bounded domain, and keeps a few
counterexamples. A pass proves the property only inside that bound and only for the Python
code as written. It does not prove Db2 acceptance. docs/test-design/bounded-verification.md
gives the method, every bound and the trusted base.
"""

from __future__ import annotations

import itertools
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import db2check  # noqa: E402
import db2sql
import paths
import qa
from sqltext import emit_sql, inspect_sql, validate_statement

# Every lexically significant character class: both quote kinds, comment openers and closers,
# the outer terminator, CR, LF, space, a word character and a digit.
ALPHABET = ("'", '"', "-", "/", "*", ";", "\r", "\n", " ", "A", "1")
MAX_LENGTH = 5  # 177,156 strings
EXAMPLES = 5


def strings(alphabet=ALPHABET, max_length=MAX_LENGTH):
    for length in range(max_length + 1):
        for chars in itertools.product(alphabet, repeat=length):
            yield "".join(chars)


def without_leading_line_comments(sql):
    """split_script starts a statement at its first code or /* character, so leading
    whitespace and -- lines are not part of the statement text (see test_leading_comment_asymmetry)."""
    sql = sql.lstrip()
    while sql.startswith("--"):
        end = sql.find("\n")
        sql = "" if end < 0 else sql[end + 1:].lstrip()
    return sql.strip()


class Counterexamples(dict):
    def note(self, prop, value):
        found = self.setdefault(prop, [])
        if len(found) < EXAMPLES:
            found.append(value)


class LexerSpecs(unittest.TestCase):
    """split_script, tokenize and inspect_sql are three independent lexers for the same text."""

    @classmethod
    def setUpClass(cls):
        bad = cls.bad = Counterexamples()
        cls.count = 0
        for s in strings():
            cls.count += 1
            try:
                tokens = db2sql.tokenize(s)
            except db2sql.ParseError:
                tokens = None
            except Exception as error:  # noqa: BLE001 - the property is "nothing else escapes"
                bad.note("tokenize raises only ParseError", (s, repr(error)))
                continue
            try:
                statements = db2sql.split_script(s)
            except db2sql.ParseError:
                statements = None
            except Exception as error:  # noqa: BLE001
                bad.note("split_script raises only ParseError", (s, repr(error)))
                continue
            try:
                info = inspect_sql(s)
            except ValueError:
                info = None
            except Exception as error:  # noqa: BLE001
                bad.note("inspect_sql raises only ValueError", (s, repr(error)))
            if (tokens is None) != (statements is None):
                bad.note("tokenize and split_script accept the same scripts", s)
                continue
            if tokens is not None:
                expected = [t.raw for t in tokens if not (t.kind == "op" and t.value == ";")]
                if [t.raw for st in statements for t in db2sql.tokenize(st.sql)] != expected:
                    bad.note("splitting keeps every token except outer terminators", s)
                if any(st.sql not in s for st in statements):
                    bad.note("statement text is a substring of the script", s)
                lone_cr = "\r" in s.replace("\r\n", "")
                if info is not None and not lone_cr and len(info["semicolon_positions"]) != sum(t.raw == ";" for t in tokens):
                    bad.note("inspect_sql and tokenize find the same code semicolons", s)
            for kind, terminator in (("sql", ";"), ("sql_pl", "@")):
                try:
                    validate_statement(s, kind, terminator)
                except ValueError:
                    continue
                try:
                    back = [st.sql for st in db2sql.split_script(emit_sql([s], terminator=terminator), terminator)]
                except Exception as error:  # noqa: BLE001
                    back = repr(error)
                if back != [without_leading_line_comments(s)]:
                    bad.note(f"emit_sql then split_script returns the statement ({terminator})", (s, back))

    def assertHolds(self, prop):
        self.assertNotIn(prop, self.bad, f"{prop}: counterexamples {self.bad.get(prop)} among {self.count} inputs")

    def test_domain_is_complete(self):
        self.assertEqual(self.count, sum(len(ALPHABET) ** n for n in range(MAX_LENGTH + 1)))
        self.assertEqual(sorted(self.bad), [], self.bad)

    def test_no_crash(self):
        for prop in ("tokenize raises only ParseError", "split_script raises only ParseError", "inspect_sql raises only ValueError"):
            with self.subTest(prop):
                self.assertHolds(prop)

    def test_lexers_agree(self):
        for prop in ("tokenize and split_script accept the same scripts", "splitting keeps every token except outer terminators",
                     "statement text is a substring of the script", "inspect_sql and tokenize find the same code semicolons"):
            with self.subTest(prop):
                self.assertHolds(prop)

    def test_framing_round_trips(self):
        for terminator in (";", "@"):
            with self.subTest(terminator):
                self.assertHolds(f"emit_sql then split_script returns the statement ({terminator})")

    def test_lone_carriage_return_is_where_the_lexers_differ(self):
        # inspect_sql ends a -- comment at CR or LF; split_script and tokenize only at LF.
        # IBM does not name the end-of-line characters, so the framing gate refuses a lone CR.
        self.assertEqual(inspect_sql("--\r;")["semicolon_positions"], [3])
        self.assertEqual(db2sql.split_script("--\r;"), [])
        for sql in ("-- c\rVALUES 1", "VALUES 1\r", "VALUES '\r'"):
            with self.subTest(sql=sql), self.assertRaises(ValueError):
                validate_statement(sql)
        validate_statement("VALUES 1 -- c\r\n")

    def test_leading_comment_asymmetry(self):
        # Pinned so that a change is deliberate: a leading /* */ comment stays in the statement, a leading -- line does not.
        self.assertEqual([s.sql for s in db2sql.split_script("-- a\nVALUES 1;\n/* b */ VALUES 2;")], ["VALUES 1", "/* b */ VALUES 2"])

    def test_every_code_point_alone_and_after_a_digit_or_point(self):
        bad = []
        for code in range(0x110000):
            if 0xD800 <= code <= 0xDFFF:
                continue
            char = chr(code)
            texts = (char, "1" + char, "." + char) if char.isnumeric() or char.isdigit() else (char,)
            for text in texts:
                try:
                    db2sql.tokenize(text)
                except db2sql.ParseError:
                    pass
                except Exception as error:  # noqa: BLE001
                    bad.append((text, repr(error)))
        self.assertEqual(bad[:EXAMPLES], [])
        self.assertEqual([t.kind for t in db2sql.tokenize("1²")], ["number", "op"])


def corpus_mutants():
    """Every token-prefix truncation and every single-token deletion of every statement in
    the varied exemplar and its product-style regeneration, each run as a one-statement script."""
    for path in (paths.VARIED_SCHEMA, paths.REGENERATED_SCHEMA):
        for statement in db2sql.split_script(path.read_bytes().decode("utf-8")):
            tokens = db2sql.tokenize(statement.sql)
            for variant in [tokens[:k] for k in range(1, len(tokens))] + [tokens[:k] + tokens[k + 1:] for k in range(len(tokens))]:
                yield " ".join(t.raw for t in variant) + ";"


class EntryPointSpecs(unittest.TestCase):
    """`ddl.py lint` and `ddl.py diff` report findings for malformed DDL; they never raise."""

    def test_malformed_statements_produce_findings_not_exceptions(self):
        profile = qa.read(paths.EXAMPLE_PROFILE)
        bad, count = [], 0
        for sql in corpus_mutants():
            count += 1
            try:
                report = db2check.analyze(sql, db2check.Options.from_profile(profile))
                db2check.diff(report, report, profile=profile)
            except Exception as error:  # noqa: BLE001
                bad.append((sql[:120], repr(error)))
        self.assertGreater(count, 4000)
        self.assertEqual(bad[:EXAMPLES], [], f"{len(bad)} of {count} mutants raised")

    def test_known_truncations(self):
        for sql in ("CREATE UNIQUE INDEX QAV;", "CREATE INDEX X;", "CREATE TABLE QAV.T (A INT) IN DATABASE;"):
            with self.subTest(sql=sql):
                report = db2check.analyze(sql)
                self.assertIn("script.parse-error", {f.rule for f in report.findings})


# One-axis changes that the diff may treat as the same definition. Each is an omitted
# clause against its documented default; the test fails if this set changes in either direction.
RESOLVED_DEFAULTS = {
    ("table-core", "append", ("no", "omitted")): "APPEND NO is the default (kb/objects/table.md).",
    ("table-core", "audit", ("none", "omitted")): "AUDIT NONE is the default (kb/objects/table.md).",
    ("table-relational", "delete_rule", ("omitted", "restrict")):
        "An omitted delete rule is RESTRICT under CURRENT RULES 'DB2', the example profile (kb/objects/table.md).",
}
NOT_COMPARED_MODELS = {"procedure-native", "trigger-basic"}  # the diff does not read routine or trigger bodies


class CompilerSpecs(unittest.TestCase):
    """Every valid combination of every compiler model, not the pairwise sample a campaign selects."""

    @classmethod
    def setUpClass(cls):
        cls.profile = qa.read(paths.EXAMPLE_PROFILE)
        cls.models = qa.models()

    def scripts(self, model, selection, number=1):
        record, contract = qa.make_case(model, selection, self.profile, "QA", number)
        terminator = model.get("statement_terminator", ";")
        options = lambda: db2check.Options.from_profile(self.profile, terminator=terminator)  # noqa: E731
        source = db2check.analyze(qa.sql_file(record["setup_sql"] + record["action_sql"], "", terminator), options())
        replay = db2check.analyze(qa.sql_file(contract["reference_replay_sql"], "", terminator), options())
        databases = {k: v for k, v in record["ofs_validation"]["name_map"].items() if "." not in k}
        names = db2check.NameMap(schemas={self.profile["source_schema"]: self.profile["replay_schema"]}, databases=databases)
        return record, source, replay, names

    def test_every_valid_combination_builds_lints_and_replays_equivalently(self):
        total = 0
        for name, model in self.models.items():
            _, valid = qa.candidates(model)
            for number, selection in enumerate(valid, 1):
                total += 1
                with self.subTest(model=name, selection=selection):
                    record, source, replay, names = self.scripts(model, selection, number)
                    qa.validate_case(record)
                    self.assertEqual(source.as_dict()["status"], "pass", [f.rule for f in source.findings])
                    result = db2check.diff(source, replay, names, self.profile)
                    self.assertEqual(result["status"], "unresolved" if name in NOT_COMPARED_MODELS else "match",
                                     [d for d in result["differences"] if d["status"] != "equivalent-default"][:3])
        self.assertEqual(total, sum(len(qa.candidates(m)[1]) for m in self.models.values()))

    def test_diff_sees_every_one_axis_change(self):
        blind = set()
        for name, model in self.models.items():
            if name in NOT_COMPARED_MODELS:
                continue
            _, valid = qa.candidates(model)
            built = {}

            def scripts(selection):
                key = tuple(sorted(selection.items()))
                if key not in built:
                    built[key] = self.scripts(model, selection)
                return built[key]

            for a, b in itertools.combinations(valid, 2):
                changed = [axis for axis in a if a[axis] != b[axis]]
                if len(changed) != 1:
                    continue
                _, source, _, names = scripts(a)
                _, _, replay, _ = scripts(b)
                if db2check.diff(source, replay, names, self.profile)["status"] == "match":
                    blind.add((name, changed[0], tuple(sorted((a[changed[0]], b[changed[0]])))))
        self.assertEqual(blind, set(RESOLVED_DEFAULTS))


class SelectionSpecs(unittest.TestCase):
    """select_cases and order_nodes against independent oracles over every small input."""

    SPACES = {"2x2x2": {"a": "01", "b": "01", "c": "01"}, "2x3": {"a": "01", "b": "012"}, "4": {"a": "0123"}}

    def test_select_cases_reports_exactly_what_it_covers(self):
        checked = 0
        for axes in self.SPACES.values():
            names = sorted(axes)
            space = [dict(zip(names, values)) for values in itertools.product(*(axes[n] for n in names))]
            for size in range(1, len(space) + 1):
                for valid in itertools.combinations(space, size):
                    valid = list(valid)
                    for strategy, budget in itertools.product(("each-choice", "pairwise", "three-way", "exhaustive"), (None, 1, 2)):
                        checked += 1
                        selected, report = qa.select_cases(valid, strategy, budget)
                        strength = {"pairwise": 2, "three-way": 3}.get(strategy, 1)
                        # Oracle: every combination of up to `strength` distinct axes.
                        def tuples(s):
                            return {tuple((axis, s[axis]) for axis in group) for n in range(1, strength + 1)
                                    for group in itertools.combinations(sorted(s), n)}
                        universe = set().union(*map(tuples, valid))
                        covered = set().union(*map(tuples, selected)) if selected else set()
                        context = (valid, strategy, budget)
                        self.assertTrue(all(s in valid for s in selected), context)
                        self.assertEqual(len({tuple(sorted(s.items())) for s in selected}), len(selected), context)
                        self.assertLessEqual(len(selected), budget or len(valid), context)
                        self.assertEqual(report["required_interactions"], len(universe), context)
                        self.assertEqual(report["covered_interactions"], len(covered), context)
                        self.assertEqual({tuple(sorted(u.items())) for u in report["uncovered_interactions"]},
                                         {tuple(sorted(u)) for u in universe - covered}, context)
                        complete = covered == universe and (strategy != "exhaustive" or len(selected) == len(valid))
                        self.assertEqual(report["complete"], complete, context)
                        if budget is None:
                            self.assertTrue(complete, context)
        self.assertEqual(checked, 12 * (255 + 63 + 15))

    def test_order_nodes_is_a_topological_sort_or_refuses(self):
        ids = ("p", "q", "r", "s")
        checked = 0
        for choice in itertools.product(range(2 ** len(ids)), repeat=len(ids)):
            nodes = [{"id": node, "depends_on": [d for bit, d in enumerate(ids) if mask >> bit & 1]}
                     for node, mask in zip(ids, choice)]
            checked += 1
            # Oracle: acyclic exactly when some permutation puts every node after its dependencies.
            def respects(order):
                return all(order.index(d) < order.index(n["id"]) for n in nodes for d in n["depends_on"])
            acyclic = any(respects(list(order)) for order in itertools.permutations(ids))
            if acyclic:
                ordered = [n["id"] for n in qa.order_nodes(nodes)]
                self.assertEqual(sorted(ordered), sorted(ids))
                self.assertTrue(respects(ordered), nodes)
            else:
                with self.assertRaises(ValueError):
                    qa.order_nodes(nodes)
        self.assertEqual(checked, 16 ** 4)
        with self.assertRaises(ValueError):
            qa.order_nodes([{"id": "p", "depends_on": ["missing"]}])


PHASES = ("source", "extraction", "replay", "comparison", "probes")
# docs/workflows/product-verification.md: the phases whose latest attempts decide the status.
REQUIRED = {"success": ("source", "extraction", "replay", "comparison"), "ofs_error": ("source", "extraction"),
            "sql_error": ("source",), "operational_error": ("source",)}


class StatusSpecs(unittest.TestCase):
    """derive_status over every outcome, stored status, probe flag and latest result per phase."""

    def test_status_follows_recorded_evidence(self):
        checked = 0
        statuses = ("design", "ready", "in_progress", "pass", "fail", "blocked", "retired")
        for outcome, stored, probes in itertools.product(REQUIRED, statuses, (False, True)):
            required = REQUIRED[outcome] + (("probes",) if probes and outcome == "success" else ())
            for latest in itertools.product((None, "pass", "fail", "blocked"), repeat=len(PHASES)):
                checked += 1
                outcomes = {phase: [{"result": "fail"}, {"result": result}] for phase, result in zip(PHASES, latest) if result}
                record = {"status": stored, "expected": {"outcome": outcome}, "outcomes": outcomes}
                status = qa.derive_status(record, probes)
                results = [dict(zip(PHASES, latest))[phase] for phase in required]
                context = (outcome, stored, probes, latest)
                if stored == "retired":
                    self.assertEqual(status, "retired", context)
                elif not outcomes:
                    self.assertIn(status, ("design", "ready"), context)
                elif "fail" in results:
                    self.assertEqual(status, "fail", context)
                elif "blocked" in results:
                    self.assertEqual(status, "blocked", context)
                elif all(result == "pass" for result in results):
                    self.assertEqual(status, "pass", context)
                else:
                    self.assertEqual(status, "in_progress", context)
                # Missing evidence is never a pass, whatever the stored status says.
                if status == "pass":
                    self.assertTrue(all(result == "pass" for result in results), context)
        self.assertEqual(checked, len(REQUIRED) * len(statuses) * 2 * 4 ** len(PHASES))


if __name__ == "__main__":
    unittest.main()
