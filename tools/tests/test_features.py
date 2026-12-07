#!/usr/bin/env python3
"""FEATURES.md describes and points (AGENTS rule 9): every row names the rule, tool, or
document that is the feature's one home. These tests keep that from rotting: every table row
carries at least one link, and every relative link resolves, anchor included. The file is
template-owned and ships unchanged, so the tests run in an instance too. It never links
README.md, which an instance replaces. It links SETUP.md, which an instance may renumber or
trim (SYNC.md, Known birth divergences), so a SETUP link names its section and carries no
anchor; whether the name matches the numbered heading is checked in the template only.
"""

import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
FEATURES = ROOT / "FEATURES.md"
LINK = re.compile(r"\]\(([^)\s]+)\)")
SETUP_LINK = re.compile(r"\[([^\]]+)\]\((SETUP\.md[^)\s]*)\)")
SETUP_TEXT = re.compile(r"SETUP §(\d+) \((.+)\)")


def _load_bootstrap():
    spec = importlib.util.spec_from_file_location("bs", ROOT / "tools" / "bootstrap.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


bs = _load_bootstrap()
IS_TEMPLATE = bs.template_checkout(bs.remotes(ROOT))


def _slug(heading: str) -> str:
    """GitHub's heading anchor: lower-case, drop everything but word characters, spaces and
    hyphens, then each space becomes a hyphen (so an em-dash between spaces leaves "--")."""
    text = heading.lstrip("#").strip().lower()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def _anchors(md: Path) -> set:
    text = re.sub(r"^```.*?^```", "", md.read_text(encoding="utf-8"), flags=re.S | re.M)
    return {_slug(h) for h in re.findall(r"^#{1,6} .+$", text, re.M)}


def _rows(text: str):
    for line in text.splitlines():
        if line.startswith("| **"):
            yield line


class Features(unittest.TestCase):
    def setUp(self):
        self.text = FEATURES.read_text(encoding="utf-8")

    def test_every_row_points_to_its_home(self):
        rows = list(_rows(self.text))
        self.assertGreater(len(rows), 20, "the table is the file's whole content")
        for row in rows:
            where = row.rstrip("|").rsplit("|", 1)[1]
            self.assertRegex(where, LINK, f"row without a pointer: {row[:60]}")

    def test_every_link_resolves(self):
        for target in LINK.findall(self.text):
            if re.match(r"[a-z]+:", target):
                continue  # external
            path, _, anchor = target.partition("#")
            dest = (ROOT / path).resolve() if path else FEATURES
            self.assertTrue(dest.exists(), f"{target}: no such path")
            if anchor:
                self.assertIn(anchor, _anchors(dest), f"{target}: no such heading")

    def test_setup_links_name_their_section(self):
        links = SETUP_LINK.findall(self.text)
        self.assertTrue(links, "no SETUP.md link left to check")
        for text, target in links:
            self.assertEqual(target, "SETUP.md", f"{target}: an instance may renumber SETUP, "
                             "so link the file and name the section (SYNC, Known birth divergences)")
            self.assertRegex(text, SETUP_TEXT, f"[{text}]: write it as SETUP §N (Section name)")

    @unittest.skipUnless(IS_TEMPLATE, "an instance may renumber SETUP (SYNC, Known birth divergences)")
    def test_setup_section_names_match_the_template(self):
        headings = re.findall(r"^## (\d+)\. (.+)$", (ROOT / "SETUP.md").read_text(encoding="utf-8"), re.M)
        for text, _ in SETUP_LINK.findall(self.text):
            if not SETUP_TEXT.match(text):
                continue  # malformed; test_setup_links_name_their_section reports it
            number, name = SETUP_TEXT.match(text).groups()
            self.assertTrue(any(n == number and h.startswith(name) for n, h in headings),
                            f"[{text}]: SETUP has no section {number} headed '{name}'")

    def test_slug_matches_github(self):
        self.assertEqual(_slug("## Ingestion workflow (two-pass — never skip the raw layer)"),
                         "ingestion-workflow-two-pass--never-skip-the-raw-layer")
        self.assertEqual(_slug("## 2. Smoke test"), "2-smoke-test")
        self.assertEqual(_slug("## 🤝 Hand it to your agent"), "-hand-it-to-your-agent")


if __name__ == "__main__":
    unittest.main()
