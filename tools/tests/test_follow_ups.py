#!/usr/bin/env python3
"""Stdlib unit tests for the dated follow-ups `check` reads from the personal-context zone
(AGENTS rule 7): the line format, which items are due at a given UTC time, what `check`
prints and that it never changes check's exit. Every test builds its own temp repo and
passes an explicit clock, so nothing depends on the live tree or on today's date.
"""

import contextlib
import importlib.util
import io
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def _load_graph():
    spec = importlib.util.spec_from_file_location("graph_under_test", ROOT / "tools" / "graph.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


graph = _load_graph()
NOW = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)


def _run(fn, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = fn(*args)
    return rc, buf.getvalue()


class TempRepo(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.root = Path(self._td.name)

    def tearDown(self):
        self._td.cleanup()

    def write(self, text: str, raw: bytes = None):
        p = self.root / graph.FOLLOW_UPS
        p.parent.mkdir(parents=True, exist_ok=True)
        if raw is not None:
            p.write_bytes(raw)
        else:
            p.write_text(text, encoding="utf-8")


class ParseWhen(unittest.TestCase):
    def test_forms(self):
        self.assertEqual(graph.parse_when("2026-12-08"), datetime(2026, 12, 8, tzinfo=timezone.utc))
        for s in ("2026-12-08 08:30Z", "2026-12-08T08:30Z", "2026-12-08 08:30 UTC"):
            self.assertEqual(graph.parse_when(s), datetime(2026, 12, 8, 8, 30, tzinfo=timezone.utc), s)

    def test_rejects_local_time_and_impossible_values(self):
        for s in ("2026-12-08 08:30", "2026-02-30", "2026-12-08 25:00Z", "08.12.2026", ""):
            self.assertIsNone(graph.parse_when(s), s)


class ParseFile(unittest.TestCase):
    def test_items_problems_and_what_is_ignored(self):
        text = "\n".join([
            "# Follow-ups",                                   # 1 heading: ignored
            "",                                               # 2
            "Prose about the file - with a dash | and a bar.",  # 3 prose: ignored
            "```",                                            # 4
            "- 2026-01-01 | an example inside a fence",       # 5 fenced: ignored
            "```",                                            # 6
            "- 2026-12-08 08:00Z | re-check the gates | pages/x.md",  # 7 item
            "  - context under the item, not an item",        # 8 indented: ignored
            "* 2026-12-01 | date-only, star bullet",          # 9 item
            "- 2026-12-09 10:00 | local time",                # 10 problem: no Z
            "- 2026-02-30 | no such day",                     # 11 problem
            "- [ ] a checkbox, not a dated item",             # 12 problem
        ])
        items, problems = graph.parse_follow_ups(text)
        self.assertEqual([(lbl, ln, what) for _, lbl, ln, what in items], [
            ("2026-12-08 08:00Z", 7, "re-check the gates | pages/x.md"),
            ("2026-12-01", 9, "date-only, star bullet"),
        ])
        self.assertEqual([ln for ln, _, _ in problems], [10, 11, 12])
        self.assertIn("without `Z`", problems[0][1])


class CheckReport(TempRepo):
    def test_no_file_prints_nothing_and_exit_unchanged(self):
        rc, out = _run(graph.cmd_check, self.root, NOW)
        self.assertEqual(rc, 0)
        self.assertNotIn("follow-ups", out)

    def test_file_without_items_prints_nothing(self):
        self.write("# Follow-ups\n\nNothing yet.\n")
        self.assertEqual(graph.follow_up_report(self.root, NOW), [])

    def test_pending_only_is_one_line_and_no_instruction(self):
        self.write("- 2026-12-08 08:00Z | later\n- 2026-12-20 | much later\n")
        lines = graph.follow_up_report(self.root, NOW)
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("follow-ups: 0 due, 2 pending (next 2026-12-08 08:00Z)"))

    def test_due_items_oldest_first_with_count_line_and_instruction(self):
        self.write("- 2026-12-04 12:00Z | due exactly now\n"
                   "- 2026-12-01 | due days ago\n"
                   "- 2026-12-08 08:00Z | not yet\n")
        lines = graph.follow_up_report(self.root, NOW)
        self.assertTrue(lines[0].startswith("follow-ups: 2 due, 1 pending (next 2026-12-08 08:00Z)"))
        self.assertEqual(lines[1:3], ["  DUE 2026-12-01  due days ago",
                                      "  DUE 2026-12-04 12:00Z  due exactly now"])
        self.assertIn("Follow-ups due", lines[-1])

    def test_one_minute_early_is_still_pending(self):
        self.write("- 2026-12-04 12:01Z | almost\n")
        self.assertIn("0 due, 1 pending", graph.follow_up_report(self.root, NOW)[0])

    def test_unparsed_lines_are_reported_and_exit_unchanged(self):
        self.write("- 2026-12-09 10:00 | local time\n")
        rc, out = _run(graph.cmd_check, self.root, NOW)
        self.assertEqual(rc, 0, "follow-ups are advisory: exit still means links + stems")
        self.assertIn(f"UNPARSED {graph.FOLLOW_UPS}:1 time without `Z`", out)

    def test_unreadable_file_never_wedges_check(self):
        self.write("", raw=b"- 2026-12-01 | \xff\xfe broken bytes\n")
        rc, out = _run(graph.cmd_check, self.root, NOW)
        self.assertEqual(rc, 0)
        self.assertIn("follow-ups: cannot read", out)


class FullList(TempRepo):
    def test_lists_due_then_pending(self):
        self.write("- 2026-12-20 | later\n- 2026-12-01 | earlier\n")
        rc, out = _run(graph.cmd_follow_ups, self.root, NOW)
        self.assertEqual(rc, 0)
        self.assertLess(out.index("DUE      2026-12-01"), out.index("pending  2026-12-20"))

    def test_no_file(self):
        rc, out = _run(graph.cmd_follow_ups, self.root, NOW)
        self.assertEqual(rc, 0)
        self.assertIn("none", out)


if __name__ == "__main__":
    unittest.main()
