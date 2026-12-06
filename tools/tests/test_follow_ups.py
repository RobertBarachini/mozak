#!/usr/bin/env python3
"""Stdlib unit tests for the follow-ups `check` reads from the personal-context zone
(AGENTS rule 7): the line format, which dated items are due at a given UTC time, what a
topic item's anchors match, when a topic item arms and what touches it, what `check` prints
and that it never changes check's exit, and that renames carry the file along. Every test
builds its own temp repo and passes an explicit clock, so nothing depends on the live tree
or on today's date; the git tests skip where git is missing.
"""

import contextlib
import importlib.util
import io
import os
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock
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
        self.assertEqual([(it.label, it.line, it.what) for it in items], [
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


# --- topic follow-ups ----------------------------------------------------------------

NOTES = {
    "pages/moc-local-ai.md": "---\ntitle: Local AI — map of content\ntype: moc\ndomain: [local-ai]\n"
                             "aliases: [local LLMs]\n---\n\n# Local AI\n\nThe hub; see [[qwen-trial]].\n",
    "pages/qwen-trial.md": "---\ntitle: Qwen trial\ndomain: [local-ai]\ntags: [benchmark]\n"
                           "aliases: [Qwen4, \"open-weight trial\"]\n---\n\n# Qwen trial\n\n"
                           "Indexed from [[moc-local-ai]].\n",
    "pages/sourdough.md": "---\ntitle: Sourdough\ndomain: [cooking]\n---\n\n# Sourdough\n\n"
                          "Nothing to do with [[moc-local-ai]].\n",
}
HAVE_GIT = shutil.which("git") is not None


class TopicRepo(TempRepo):
    """A temp repo with three notes (two in `local-ai`, one in `cooking`), no git."""

    def setUp(self):
        super().setUp()
        # git must not climb out of the temp repo into whatever repo encloses it
        env = mock.patch.dict(os.environ, {"GIT_CEILING_DIRECTORIES": str(self.root.parent)})
        env.start()
        self.addCleanup(env.stop)
        for rel, text in NOTES.items():
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        (self.root / ".gitignore").write_text("_generated/\n.personal-shared/\n", encoding="utf-8")

    def append(self, rel, text):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as f:
            f.write(text)

    def report(self, about=None, now=NOW):
        return graph.follow_up_report(self.root, now, about)

    def touched(self, about=None, now=NOW):
        return [ln for ln in self.report(about, now) if ln.startswith("  TOUCHED")]


@unittest.skipUnless(HAVE_GIT, "git not installed")
class GitTopicRepo(TopicRepo):
    """TopicRepo under git, its notes committed."""

    def setUp(self):
        super().setUp()
        self.git("init", "-q")
        self.commit("notes")

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.org",
                        "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)

    def commit(self, msg):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", msg)

    def write_armed(self, text):
        """Write the follow-ups, let a run see them, then land a commit: armed."""
        self.write(text)
        self.report()
        self.commit("a later session")


class ParseTopics(unittest.TestCase):
    def test_topic_forms_and_problems(self):
        text = "\n".join([
            '- on "open models", domain:local-ai, tag:benchmark, qwen-trial, [[sourdough]] | do X | keep the bar',
            "- 2026-12-08 on “open-weight” | not before Monday",
            "- on | no anchors",
            "- on two words | a phrase needs quotes",
            "- onward | neither a date nor anchors",
        ])
        items, problems = graph.parse_follow_ups(text)
        self.assertEqual(items[0].anchors, (("phrase", "open models"), ("domain", "local-ai"),
                                            ("tag", "benchmark"), ("stem", "qwen-trial"), ("stem", "sourdough")))
        self.assertEqual((items[0].what, items[0].when, items[0].topic), ("do X | keep the bar", None, True))
        self.assertEqual((items[1].label, items[1].anchors), ("2026-12-08", (("phrase", "open-weight"),)))
        self.assertEqual(items[1].when, datetime(2026, 12, 8, tzinfo=timezone.utc))
        self.assertEqual([ln for ln, _, _ in problems], [3, 4, 5])
        self.assertIn("anchors not understood", problems[0][1])

    def test_key_is_date_and_text_not_anchors(self):
        a = graph.FollowUp(None, "", 1, "do X", (("stem", "old"),))
        b = graph.FollowUp(None, "", 9, "do X", (("stem", "new"),))
        self.assertEqual(a.key, b.key)


class Matching(unittest.TestCase):
    def hits(self, phrase, text):
        return bool(graph.phrase_rx(phrase).search(graph.norm_text(text)))

    def test_whole_words_any_case_hyphen_or_space(self):
        for text in ("Open-Model support", "open models", "OPEN MODELS!", "open\nmodels"):
            self.assertTrue(self.hits("open models", text), text)
        for text in ("reopen models", "open modelsx", "open the models"):
            self.assertFalse(self.hits("open models", text), text)

    def test_simple_plural_both_ways(self):
        self.assertTrue(self.hits("open-weight", "open weights"))
        self.assertTrue(self.hits("models", "a model"))
        self.assertFalse(self.hits("class", "cla"))

    def test_short_phrases_dropped_accents_folded(self):
        self.assertIsNone(graph.phrase_rx("AI"))
        self.assertTrue(self.hits("Možgani", "mozgani"))
        self.assertTrue(self.hits("mozgani", "Možgani"))

    def test_talk_about_follow_ups_is_recognized(self):
        for text in ("list my follow-ups", "a followup", "Follow-up:"):
            self.assertTrue(graph.mentions_follow_ups(text), text)
        self.assertFalse(graph.mentions_follow_ups("I'll follow up on open models"))


class Resolve(TopicRepo):
    def test_domain_gives_its_moc_words_and_every_member(self):
        idx = graph.topic_index(self.root)
        words, stems = graph.resolve_anchor(("domain", "local-ai"), idx)
        self.assertEqual(stems, {"moc-local-ai", "qwen-trial"})
        self.assertIn("local LLMs", words)
        self.assertNotIn("Qwen4", words, "a member's aliases are not the domain's words")

    def test_stem_gives_stem_title_and_aliases(self):
        words, stems = graph.resolve_anchor(("stem", "qwen-trial"), graph.topic_index(self.root))
        self.assertEqual(stems, {"qwen-trial"})
        self.assertTrue({"qwen trial", "Qwen trial", "Qwen4", "open-weight trial"} <= words)

    def test_tag_and_unresolved(self):
        idx = graph.topic_index(self.root)
        self.assertEqual(graph.resolve_anchor(("tag", "benchmark"), idx)[1], {"qwen-trial"})
        for a in (("domain", "nope"), ("tag", "nope"), ("stem", "nope"), ("phrase", "--")):
            self.assertIsNone(graph.resolve_anchor(a, idx), a)

    def test_hits_by_word_link_and_path(self):
        idx = graph.topic_index(self.root)
        item = graph.FollowUp(None, "", 1, "x", (("domain", "local-ai"),))
        watches = graph.build_watches([item], idx)

        def reasons(text):
            return [r for _, rs in graph.watch_hits(watches, text, (), idx["notes"]) for r in rs]
        self.assertEqual(reasons("what about local LLMs?"), ['"local LLMs"'])
        self.assertEqual(reasons("cat pages/qwen-trial.md"), ["[[qwen-trial]]"])
        self.assertEqual(reasons("/home/u/repo/pages/qwen-trial.md"), ["[[qwen-trial]]"])
        self.assertEqual(reasons("see [[qwen-trial|the trial]]"), ["[[qwen-trial]]"])
        self.assertEqual(reasons("sourdough, pages/sourdough.md, mypages/qwen-trial.md"), [])


class TopicCheck(GitTopicRepo):
    def test_the_session_that_writes_an_item_never_trips_it(self):
        self.write("- on domain:local-ai | check X\n")
        self.assertIn("1 on topics (domain:local-ai)", self.report()[0])
        self.append("pages/qwen-trial.md", "\nEdited in the session that set the follow-up.\n")
        self.assertEqual(self.touched(about="we discussed local LLMs"), [])
        self.commit("that session ends")
        self.assertEqual(self.touched(), [], "armed, but nothing uncommitted touches it")
        self.append("pages/qwen-trial.md", "\nA later session edits it.\n")
        lines = self.report()
        self.assertEqual([ln for ln in lines if ln.startswith("  TOUCHED")],
                         ["  TOUCHED on domain:local-ai  check X  (via [[qwen-trial]])"])
        self.assertIn("Follow-ups due", lines[-1])

    def test_new_note_linking_the_topic_touches_it(self):
        self.write_armed("- on qwen-trial | check X\n")
        self.append("journals/2026-12-05.md", "- reworked [[qwen-trial]]\n")
        self.assertEqual(len(self.touched()), 1)

    def test_text_a_change_adds_is_matched_unless_it_is_about_follow_ups(self):
        self.write_armed('- on "open models" | check X\n')
        self.append("pages/sourdough.md", "\nHandled the follow-up on open models.\n")
        self.assertEqual(self.touched(), [])
        self.append("pages/sourdough.md", "\nOpen models need a starter too.\n")
        self.assertIn('(via "open models")', self.touched()[0])

    def test_about_matches_the_session_summary(self):
        self.write_armed("- on domain:local-ai | check X\n")
        self.assertIn('"local LLMs" in --about', self.touched(about="talked about local LLMs")[0])
        self.assertEqual(self.touched(about="reviewed follow-ups on local LLMs"), [])
        self.assertEqual(self.touched(about="baked bread"), [])

    def test_not_before_holds_an_armed_item(self):
        self.write_armed("- 2099-01-01 on domain:local-ai | much later\n")
        self.append("pages/qwen-trial.md", "\nedit\n")
        self.assertEqual(self.touched(), [])
        rc, out = _run(graph.cmd_follow_ups, self.root, NOW)
        self.assertIn("[not before 2099-01-01]", out)
        self.assertNotIn("pending  2099", out, "a topic item is not a dated one")

    def test_match_reports_an_item_not_armed_yet(self):
        self.write("- on domain:local-ai | check X\n")
        rc, out = _run(graph.cmd_follow_up_match, self.root, "local LLMs again", NOW)
        self.assertIn("not armed yet", out)
        self.commit("later")
        rc, out = _run(graph.cmd_follow_up_match, self.root, "local LLMs again", NOW)
        self.assertIn("  MATCH  on domain:local-ai  check X", out)


class TopicReportWithoutGit(TopicRepo):
    def test_unresolved_anchor_is_reported_and_exit_unchanged(self):
        self.write("- on domain:nope, qwen-trial | x\n")
        rc, out = _run(graph.cmd_check, self.root, NOW)
        self.assertEqual(rc, 0)
        self.assertIn(f"UNRESOLVED {graph.FOLLOW_UPS}:1 anchor domain:nope names no note, domain or tag", out)

    def test_without_git_items_are_armed_and_about_still_matches(self):
        self.write("- on domain:local-ai | check X\n")
        self.assertEqual(len(self.touched(about="local LLMs")), 1)
        rc, out = _run(graph.cmd_follow_ups, self.root, NOW)
        self.assertIn("topic    on domain:local-ai  check X  [armed]", out)

    def test_match_skips_text_about_follow_ups(self):
        self.write("- on domain:local-ai | check X\n")
        rc, out = _run(graph.cmd_follow_up_match, self.root, "my follow-ups on local LLMs", NOW)
        self.assertIn("not matched", out)

    def test_explain_previews_anchors_before_they_are_written(self):
        rc, out = _run(graph.cmd_follow_up_explain, self.root, 'on "open models", domain:local-ai, domain:nope')
        self.assertEqual(rc, 0)
        self.assertIn('"open models": words "open models"; notes 0', out)
        self.assertIn("domain:local-ai: words", out)
        self.assertIn("notes 2", out)
        self.assertIn("domain:nope: UNRESOLVED", out)
        rc, out = _run(graph.cmd_follow_up_explain, self.root, "on two words")
        self.assertEqual(rc, 1)


class RenameCarriesFollowUps(TopicRepo):
    LINE = '- on qwen-trial, [[qwen-trial]], "qwen-trial", domain:local-ai | see [[qwen-trial|it]] in pages/qwen-trial.md'
    WANT = '- on qwen4-trial, [[qwen4-trial]], "qwen-trial", domain:local-ai | see [[qwen4-trial|it]] in pages/qwen4-trial.md'
    KEEP = "- 2026-12-08 | unrelated pages/qwen-trial-old.md and pages/xqwen-trial.md"

    def test_rename_repoints_anchors_links_and_paths_not_phrases(self):
        self.write(self.LINE + "\n" + self.KEEP + "\n")
        _run(graph.cmd_rename, self.root, "qwen-trial", "qwen4-trial")
        text = (self.root / graph.FOLLOW_UPS).read_text(encoding="utf-8")
        self.assertEqual(text, self.WANT + "\n" + self.KEEP + "\n")

    def test_migrate_repoints_follow_ups(self):
        self.write(self.LINE + "\n")
        (self.root / "pages/qwen-trial.md").rename(self.root / "pages/qwen4-trial.md")
        ledger = self.root / graph.MIGRATIONS
        ledger.parent.mkdir(parents=True, exist_ok=True)
        ledger.write_text("2026-12-05\tqwen-trial\tqwen4-trial\n", encoding="utf-8")
        rc, out = _run(graph.cmd_migrate, self.root)
        self.assertIn(f"rewrote {graph.FOLLOW_UPS}", out)
        self.assertEqual((self.root / graph.FOLLOW_UPS).read_text(encoding="utf-8"), self.WANT + "\n")


if __name__ == "__main__":
    unittest.main()
