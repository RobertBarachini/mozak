#!/usr/bin/env python3
"""Stdlib unit tests for the opt-in Claude Code hook that fires topic follow-ups as the
conversation reaches them (tools/hooks/claude-follow-ups.py, SETUP §2): which events and
fields it reads, per-session arming and once-per-session firing, what waits for the main
agent, and that bad input never breaks a session. Each test drives `run()` against its own
temp repo with an explicit clock.
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent.parent
HOOK_PATH = ROOT / "tools" / "hooks" / "claude-follow-ups.py"


def _load_hook():
    spec = importlib.util.spec_from_file_location("follow_up_hook_under_test", HOOK_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


hook = _load_hook()
T0 = 1_796_000_000.0  # a fixed clock, in December 2026
NOTES = {
    "pages/moc-local-ai.md": "---\ntitle: Local AI — map of content\ndomain: [local-ai]\n"
                             "aliases: [local LLMs]\n---\n\n# Local AI\n\nSee [[qwen-trial]].\n",
    "pages/qwen-trial.md": "---\ntitle: Qwen trial\ndomain: [local-ai]\n---\n\n# Qwen trial\n\n"
                           "From [[moc-local-ai]].\n",
}
ITEM = "- on domain:local-ai | check X\n"


class Hook(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.root = Path(self._td.name)
        env = mock.patch.dict(os.environ, {"GIT_CEILING_DIRECTORIES": str(self.root.parent)})
        env.start()
        self.addCleanup(env.stop)
        for rel, text in NOTES.items():
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        self.write(ITEM)

    def tearDown(self):
        self._td.cleanup()

    def write(self, text):
        p = self.root / ".personal-shared" / "follow-ups.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def ev(self, event, sid="s1", t=T0, **fields):
        return hook.run({"hook_event_name": event, "session_id": sid, **fields}, self.root, t)

    def context(self, out):
        return out["hookSpecificOutput"]["additionalContext"]

    def test_prompt_fires_once_per_session(self):
        out = self.ev("UserPromptSubmit", prompt="what about local LLMs?")
        self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "UserPromptSubmit")
        self.assertIn("on domain:local-ai | check X", self.context(out))
        self.assertIn('"local LLMs"', self.context(out))
        self.assertIsNone(self.ev("UserPromptSubmit", prompt="local LLMs again", t=T0 + 60))
        self.assertIsNotNone(self.ev("UserPromptSubmit", sid="s2", prompt="local LLMs", t=T0 + 120))

    def test_item_written_mid_session_waits_for_a_later_session(self):
        self.write("")
        self.assertIsNone(self.ev("UserPromptSubmit", prompt="hello"))
        self.write(ITEM)
        self.assertIsNone(self.ev("UserPromptSubmit", prompt="local LLMs", t=T0 + 60))
        self.assertIsNone(self.ev("UserPromptSubmit", prompt="local LLMs", t=T0 + 3600))
        out = self.ev("UserPromptSubmit", prompt="local LLMs", t=T0 + 3600 + hook.REARM_GAP + 1)
        self.assertIsNotNone(out, "a session resumed after the idle gap is a later conversation")
        self.assertIsNotNone(self.ev("UserPromptSubmit", sid="s2", prompt="local LLMs", t=T0 + 120))

    def test_tool_input_naming_a_topic_note(self):
        out = self.ev("PostToolUse", tool_name="Read",
                      tool_input={"file_path": str(self.root / "pages" / "qwen-trial.md")})
        self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "PostToolUse")
        self.assertIn("[[qwen-trial]]", self.context(out))

    def test_writing_the_follow_ups_file_is_not_a_hit(self):
        self.assertIsNone(self.ev("PostToolUse", tool_name="Edit", tool_input={
            "file_path": str(self.root / ".personal-shared" / "follow-ups.md"),
            "new_string": "- on domain:local-ai | local LLMs"}))
        self.assertIsNone(self.ev("UserPromptSubmit", prompt="list my follow-ups on local LLMs"))

    def test_stop_blocks_once_and_waits_while_already_continuing(self):
        self.assertIsNone(self.ev("Stop", stop_hook_active=True, last_assistant_message="local LLMs"))
        out = self.ev("Stop", stop_hook_active=False, last_assistant_message="unrelated", t=T0 + 5)
        self.assertEqual(out["decision"], "block")
        self.assertIn("on domain:local-ai | check X", out["reason"])
        self.assertIsNone(self.ev("Stop", last_assistant_message="local LLMs", t=T0 + 10))

    def test_subagent_hits_wait_for_the_main_agent(self):
        self.assertIsNone(self.ev("PostToolUse", agent_id="a1", tool_name="Read",
                                  tool_input={"file_path": "pages/qwen-trial.md"}))
        out = self.ev("UserPromptSubmit", prompt="thanks", t=T0 + 5)
        self.assertIn("[[qwen-trial]]", self.context(out))

    def test_not_before_holds(self):
        self.write("- 2099-01-01 on domain:local-ai | much later\n")
        self.assertIsNone(self.ev("UserPromptSubmit", prompt="local LLMs"))

    def test_other_events_and_no_file_say_nothing(self):
        self.assertIsNone(self.ev("SessionStart"))
        (self.root / ".personal-shared" / "follow-ups.md").unlink()
        self.assertIsNone(self.ev("UserPromptSubmit", prompt="local LLMs"))

    def test_old_session_state_is_pruned(self):
        old = self.root / hook.STATE_DIR / "old.json"
        old.parent.mkdir(parents=True)
        old.write_text("{}", encoding="utf-8")
        os.utime(old, (T0 - hook.KEEP - 10, T0 - hook.KEEP - 10))
        self.ev("UserPromptSubmit", prompt="hello")
        self.assertFalse(old.exists())
        self.assertTrue((self.root / hook.STATE_DIR / "s1.json").exists())

    def test_bad_input_exits_zero_silently(self):
        for stdin in ("not json", "[]", json.dumps({"hook_event_name": "Notification"})):
            r = subprocess.run([sys.executable, str(HOOK_PATH)], input=stdin,
                               capture_output=True, text=True, timeout=30)
            self.assertEqual((r.returncode, r.stdout), (0, ""), stdin)


if __name__ == "__main__":
    unittest.main()
