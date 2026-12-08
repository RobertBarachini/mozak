#!/usr/bin/env python3
"""TOUR.md is the agent's script for showing what the repo does, area by area, and its header
holds the rule that keeps it whole: every FEATURES.md row appears in at least one prompt's
*Shows* line. These tests keep the two files in step: the tour's areas are FEATURES' sections
in the same order, every row is shown and every name shown is a row, each area has a prompt
and something to look at, and every link resolves. Both files are template-owned and ship
unchanged, so the tests run in an instance too.
"""

import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
TOUR = ROOT / "TOUR.md"
FEATURES = ROOT / "FEATURES.md"
SHOWS = re.compile(r"^\s+- Shows: (.+)$", re.M)
BOLD = re.compile(r"\*\*(.+?)\*\*")


def _load_features_test():
    spec = importlib.util.spec_from_file_location("features_test", Path(__file__).with_name("test_features.py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


tf = _load_features_test()


def _sections(text: str) -> list:
    return re.findall(r"^## (.+)$", text, re.M)


def _areas(text: str) -> dict:
    """Area heading -> its body, for every section after "How to give the tour"."""
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    bodies = dict(zip(parts[1::2], parts[2::2]))
    return {k: v for k, v in bodies.items() if k != "How to give the tour"}


class Tour(unittest.TestCase):
    def setUp(self):
        self.tour = TOUR.read_text(encoding="utf-8")
        self.features = FEATURES.read_text(encoding="utf-8")

    def test_areas_are_features_sections_in_order(self):
        self.assertEqual(_sections(self.tour)[0], "How to give the tour")
        self.assertEqual(_sections(self.tour)[1:], _sections(self.features))

    def test_every_feature_is_shown_and_every_name_shown_is_a_feature(self):
        rows = {BOLD.match(r[2:]).group(1) for r in tf._rows(self.features)}
        shown = {n for line in SHOWS.findall(self.tour) for n in BOLD.findall(line)}
        self.assertEqual(rows - shown, set(), "FEATURES rows with no place in the tour (TOUR.md header)")
        self.assertEqual(shown - rows, set(), "names in a Shows line that are not FEATURES rows")

    def test_each_area_has_a_prompt_and_something_to_see(self):
        for area, body in _areas(self.tour).items():
            self.assertRegex(body, r'(?m)^- \*"', f"{area}: no prompt to try")
            self.assertIn("**See it:**", body, f"{area}: nothing to look at")
            self.assertIn("**In one sentence:**", body, f"{area}: no one-sentence summary")

    def test_every_link_resolves_and_setup_is_named_not_numbered(self):
        for target in tf.LINK.findall(self.tour):
            if re.match(r"[a-z]+:", target):
                continue
            path, _, anchor = target.partition("#")
            dest = (ROOT / path).resolve() if path else TOUR
            self.assertTrue(dest.exists(), f"{target}: no such path")
            if anchor:
                self.assertNotEqual(path, "SETUP.md", f"{target}: an instance may renumber SETUP")
                self.assertIn(anchor, tf._anchors(dest), f"{target}: no such heading")


if __name__ == "__main__":
    unittest.main()
