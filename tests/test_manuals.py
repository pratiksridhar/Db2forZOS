from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import kb  # noqa: E402
import paths  # noqa: E402


def query(*args: str):
    completed = subprocess.run(
        [sys.executable, str(paths.TOOLS / "kb.py"), *args, "--json"],
        capture_output=True, text=True, check=True,
    )
    return json.loads(completed.stdout)


class ManualTests(unittest.TestCase):
    def test_source_editions_and_bookmark_ranges(self):
        sources = kb.load_data(paths.CREATE_DDL)["sources"]
        for path, edition, count, chapters, appendixes in (
            (paths.UTILITY_GUIDE, "2026-12-17", 560, 47, "ABCDEFG"),
            (paths.SQL_REFERENCE, "2022-05-18", 1201, 8, "A"),
        ):
            with self.subTest(book=path):
                book = kb.read_index(path)
                self.assertIn(book["source_ref"], sources)
                self.assertEqual(edition, book["edition"])
                self.assertRegex(book["sha256"], r"^[0-9a-f]{64}$")
                entries = book["entries"]
                self.assertEqual(count, len(entries))
                sections = [f"Chapter {i}" for i in range(1, chapters + 1)]
                sections.extend(f"Appendix {letter}" for letter in appendixes)
                self.assertEqual(sections, list(dict.fromkeys(e["section"] for e in entries)))
                pages = [e["page"] for e in entries]
                self.assertEqual(sorted(pages), pages)
                self.assertGreaterEqual(min(pages), 1)
                self.assertLessEqual(max(pages) + book["pdf_page_offset"], book["pdf_pages"])

    def test_utility_chapters_and_packaging(self):
        guide = kb.read_index(paths.UTILITY_GUIDE)
        inventory = kb.read_index(paths.UTILITIES)
        self.assertEqual([guide["source_ref"]], inventory["source_refs"])
        rows = query("utilities")
        self.assertEqual([f"Chapter {i}" for i in (*range(9, 36), *range(37, 48))],
                         [row["section"] for row in rows])
        self.assertCountEqual(list(inventory["utilities"]), [row["name"] for row in rows])
        self.assertTrue(all(r["summary"] and r["source_ref"] == guide["source_ref"] for r in rows))
        self.assertEqual(Counter({("online", "core"): 8, ("online", "suite"): 19,
                                  ("stand-alone", "core"): 11}),
                         Counter((r["type"], r["package"]) for r in rows))
        core = query("utilities", "--type", "online", "--package", "core")
        self.assertEqual("CATMAINT DIAGNOSE LISTDEF OPTIONS QUIESCE REPAIR REPORT TEMPLATE".split(),
                         [row["name"] for row in core])
        self.assertEqual([], query("utilities", "--type", "stand-alone", "--package", "suite"))

    def test_exact_utility_and_topic_links(self):
        row, = query("utilities", "reorg tablespace")
        self.assertEqual((543, 565), (row["page"], row["pdf_page"]))
        topic, = [t for t in row["topics"] if "pending definition changes" in t["title"]]
        self.assertEqual(634, topic["page"])
        self.assertTrue(topic["url"].endswith("db2z_13_ugrefbook.pdf#page=656"))
        log_map, = query("utilities", "DSNJU004")
        self.assertEqual(903, log_map["page"])
        self.assertIn("DSNJU004 (print log map) output", [t["title"] for t in log_map["topics"]])
        self.assertEqual([], query("utilities", "DSNJCNVU")[0]["topics"])

    def test_all_explicit_create_inventory_forms_have_headings(self):
        rows = query("statements")
        self.assertEqual(158, len(rows))
        self.assertEqual(("ALLOCATE CURSOR", "WHENEVER"), (rows[0]["title"], rows[-1]["title"]))
        self.assertEqual(len(rows), len({r["title"] for r in rows}))
        objects = kb.load_data(paths.CREATE_DDL)["objects"]
        expected = {key: sum(s.startswith("CREATE ") for s in obj["statements"])
                    for key, obj in objects.items()}
        self.assertEqual(expected, Counter(r["create_object"] for r in rows if r["create_object"]))
        view, = query("statements", "create view")
        self.assertIsNone(view["create_object"])
        self.assertTrue(view["url"].endswith("c2827730.pdf#page=1823"))

    def test_search_preserves_sql_and_utility_context(self):
        self.assertEqual({"utility"}, {r["kind"] for r in query("search", "preformat new")})
        entries = query("search", "pending definition changes")
        self.assertTrue({"rule", "utility", "topic"}.issubset({r["kind"] for r in entries}))
        self.assertTrue(any(r["object"] == "sql" and r.get("title") == "CREATE AUXILIARY TABLE"
                            for r in query("search", "create auxiliary table")))
        repeated = [r["page"] for r in query("search", "unit of work")
                    if r.get("title") == "Unit of work"]
        self.assertEqual([44, 56], repeated)


if __name__ == "__main__":
    unittest.main()
