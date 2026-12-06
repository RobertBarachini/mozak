#!/usr/bin/env python3
"""Stdlib unit tests for tools/pack.py, the knowledge-pack gate
(pages/mozak-knowledge-packs.md): how values are spelled and matched against the
personal-context zone, what `check` fails on and what it only warns about, clearing values
and the manifest rule that guards it, image metadata, the refusals of `zip`, and the safety
checks of `unpack`. Every test builds its own temp repo; nothing reads the live tree except
the shipped README template, copied in.
"""

import contextlib
import importlib.util
import io
import os
import struct
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def _load_pack():
    spec = importlib.util.spec_from_file_location("pack_under_test", ROOT / "tools" / "pack.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pack = _load_pack()

MANIFEST_OK = """# A pack

Plain text for the reader.

```yaml
kind: knowledge-pack
origin: test instance
author: a test
created: 2026-12-06
contains_personal_figures: false
```
"""


def _png(with_text=True):
    def chunk(t, data):
        return struct.pack(">I", len(data)) + t + data + struct.pack(">I", zlib.crc32(t + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0)
    out = pack.PNG_SIG + chunk(b"IHDR", ihdr)
    if with_text:
        out += chunk(b"tEXt", b"Author\x00Someone") + chunk(b"tIME", b"\x07\xea\x0c\x06\x0c\x00\x00")
    out += chunk(b"IDAT", zlib.compress(b"\x00\x00")) + chunk(b"IEND", b"")
    return out


def _jpeg():
    def seg(marker, payload):
        return bytes([0xFF, marker]) + struct.pack(">H", len(payload) + 2) + payload
    return (b"\xff\xd8" + seg(0xE0, b"JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00")
            + seg(0xE1, b"Exif\x00\x00GPS-here") + seg(0xE2, b"ICC_PROFILE\x00x")
            + seg(0xFE, b"a comment") + seg(0xDA, b"\x01\x01\x00\x00\x3f\x00")
            + b"\x12\x34scan" + b"\xff\xd9")


class Repo:
    """A temp repo root with a personal zone, a private zone and the shipped template."""

    def __init__(self, personal: str = "", private: str = ""):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "templates").mkdir()
        (self.root / "templates" / "pack-readme.md").write_text(
            (ROOT / "templates" / "pack-readme.md").read_text(encoding="utf-8"), encoding="utf-8")
        (self.root / ".personal-shared").mkdir()
        (self.root / ".personal-shared" / "notes.md").write_text(personal, encoding="utf-8")
        (self.root / ".private").mkdir()
        (self.root / ".private" / "secret.md").write_text(private, encoding="utf-8")
        self.pack = self.root / "_generated" / "packs" / "2026-12-06-test"
        self.pack.mkdir(parents=True)
        (self.pack / "README.md").write_text(MANIFEST_OK, encoding="utf-8")

    def write(self, rel, text):
        p = self.pack / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(text, bytes):
            p.write_bytes(text)
        else:
            p.write_text(text, encoding="utf-8")
        return p

    def check(self):
        return pack.check_pack(self.pack, self.root)

    def run(self, *argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            rc = pack.main(["--root", str(self.root), *argv])
        return rc, buf.getvalue()

    def close(self):
        self.tmp.cleanup()


def codes(findings, level=None):
    return sorted({(i[1]) for i in findings.items if level is None or i[0] == level})


class Spelling(unittest.TestCase):
    def test_one_spelling_per_value(self):
        for raw, want in [("3,417.26", "3417.26"), ("3.417,26", "3417.26"), ("3 417,26", "3417.26"),
                          ("45.000", "45000"), ("45,000", "45000"), ("45k", "45000"), ("1.5k", "1500"),
                          ("248.15", "248.15"), ("248,15", "248.15"), ("0,140", "0.14"),
                          ("041 123 456", "41123456")]:
            self.assertEqual(pack.canon_number(raw), want, raw)

    def test_token_kinds(self):
        text = ("mail a.b@example.org on 2026-03-14 and 14. 3. 2026, IBAN DE89 3704 0044 0532 0130 00, "
                "account U1234567, fund US0378331005, year 2026, small 123, fee 1.35, price 248.15")
        got = {(k, v) for k, v, _o, _c in pack.tokens(text)}
        self.assertIn(("email", "a.b@example.org"), got)
        self.assertIn(("date", "2026-03-14"), got)
        self.assertIn(("id", "DE89370400440532013000"), got)
        self.assertIn(("id", "U1234567"), got)
        self.assertIn(("number", "248.15"), got)
        values = {v for _k, v in got}
        self.assertNotIn("US0378331005", values)  # a valid ISIN is public
        self.assertNotIn("2026", values)          # a bare year
        self.assertNotIn("123", values)
        self.assertNotIn("1.35", values)

    def test_currency_context(self):
        toks = list(pack.tokens("saved €45,000 and 3,700 companies"))
        cur = {v: c for _k, v, _o, c in toks}
        self.assertTrue(cur["45000"])
        self.assertFalse(cur["3700"])

    def test_leak_levels(self):
        self.assertEqual(pack.leak_level("number", "45000", True), "error")
        self.assertEqual(pack.leak_level("number", "3700", False), "warn")
        self.assertEqual(pack.leak_level("number", "1148", False), "error")
        self.assertEqual(pack.leak_level("number", "248.15", False), "error")
        self.assertEqual(pack.leak_level("date", "2026-03-14", False), "warn")
        self.assertEqual(pack.leak_level("id", "U1234567", False), "error")


class Gate(unittest.TestCase):
    def setUp(self):
        self.repo = Repo(personal="Savings €45,000. Bought at 248.15. Account U1234567. "
                                  "Mail me@home.example. About 3,700 companies.\n",
                         private="SECRET 98765.43\n")

    def tearDown(self):
        self.repo.close()

    def test_clean_pack_passes(self):
        f, info = self.repo.check()
        self.assertEqual(f.count("error"), 0, f.items)
        self.assertEqual(info["manifest"]["kind"], "knowledge-pack")

    def test_personal_values_fail_in_any_spelling(self):
        self.repo.write("a.md", "It was 45.000 EUR, filled at 248,15, account U1234567, me@home.example.\n")
        f, _ = self.repo.check()
        leaks = [i for i in f.items if i[1] == "PERSONAL" and i[0] == "error"]
        text = " ".join(i[4] for i in leaks)
        for v in ("45000", "248.15", "U1234567", "me@home.example"):
            self.assertIn(v, text)

    def test_round_non_money_is_a_warning(self):
        self.repo.write("a.md", "It holds 3,700 companies.\n")
        f, _ = self.repo.check()
        self.assertEqual(f.count("error"), 0)
        self.assertIn("PERSONAL", codes(f, "warn"))

    def test_private_zone_is_never_read(self):
        self.repo.write("a.md", "A coincidence: 98765.43\n")
        f, _ = self.repo.check()
        self.assertEqual(f.count("error"), 0, f.items)

    def test_refuses_a_pack_inside_private(self):
        inner = self.repo.root / ".private" / "p"
        inner.mkdir()
        rc, _ = self.repo.run("check", str(inner))
        self.assertEqual(rc, 1)

    def test_allow_file_clears_and_guards_the_manifest(self):
        self.repo.write("a.md", "Example order at 248.15, savings 45,000.\n")
        allow = self.repo.pack.parent / (self.repo.pack.name + ".allow")
        allow.write_text("248.15 personal  # owner cleared\n45,000 public # example\n", encoding="utf-8")
        f, _ = self.repo.check()
        self.assertEqual(f.cleared, 2)
        self.assertEqual(codes(f, "error"), ["MANIFEST"])  # says false, but a personal value ships
        (self.repo.pack / "README.md").write_text(
            MANIFEST_OK.replace("contains_personal_figures: false",
                                "contains_personal_figures: one example order, cleared by the owner"),
            encoding="utf-8")
        f, _ = self.repo.check()
        self.assertEqual(f.count("error"), 0, f.items)

    def test_allow_line_needs_a_class(self):
        (self.repo.pack.parent / (self.repo.pack.name + ".allow")).write_text("248.15\n", encoding="utf-8")
        f, _ = self.repo.check()
        self.assertIn("ALLOW", codes(f, "error"))

    def test_self_containment(self):
        (self.repo.pack / "img").mkdir()
        self.repo.write("img/ok.txt", "fine\n")
        self.repo.write("a.md", "\n".join([
            "See [[some-note]].",
            "Read pages/some-note.md and _generated/x.",
            "My zone .personal-shared/file.md and /home/someone/x.",
            "[good](img/ok.txt) [missing](nope.md) [escape](../../outside.md) [web](https://example.org)",
        ]) + "\n")
        f, info = self.repo.check()
        got = codes(f, "error")
        for code in ("WIKILINK", "REPOREF", "PRIVATE", "LOCALPATH", "BROKENREF"):
            self.assertIn(code, got)
        broken = [i[4] for i in f.items if i[1] == "BROKENREF"]
        self.assertEqual(len(broken), 2)
        self.assertEqual(info["outbound"], 1)

    def test_code_files_are_not_link_checked(self):
        self.repo.write("tool.py", "x = handlers[key](arg)\n")
        f, _ = self.repo.check()
        self.assertNotIn("BROKENREF", codes(f))

    def test_house_style(self):
        self.repo.write("a.md", "One \u2014 two, and &mdash; three.\n")
        self.repo.write("b.html", '<p>ok</p><script>var s="\u2014";</script>'
                                  '<a href="https://x.org">x</a> <a href="https://y.org" target="_blank">y</a>'
                                  ' <a href="#top">top</a> <a href="c.html">c</a>')
        self.repo.write("c.html", "<p>plain</p>")
        f, _ = self.repo.check()
        dashes = [i for i in f.items if i[1] == "EMDASH"]
        self.assertEqual(len(dashes), 2)  # both in a.md; the script one is exempt
        self.assertIn("TARGET", codes(f))
        self.assertIn("NOOPENER", codes(f))

    def test_template_leftovers(self):
        self.repo.write("README.md", MANIFEST_OK + "\nBy <owner>.\n<!-- note to self -->\n")
        f, _ = self.repo.check()
        self.assertIn("PLACEHOLDER", codes(f, "error"))
        self.assertIn("COMMENT", codes(f, "error"))

    def test_manifest_required(self):
        (self.repo.pack / "README.md").write_text("# No manifest\n", encoding="utf-8")
        f, _ = self.repo.check()
        self.assertIn("MANIFEST", codes(f, "error"))
        (self.repo.pack / "README.md").unlink()
        f, _ = self.repo.check()
        self.assertIn("MANIFEST", codes(f, "error"))

    def test_hygiene(self):
        self.repo.write(".DS_Store", b"\x00\x01")
        (self.repo.pack / ".git").mkdir()
        self.repo.write(".git/config", "U1234567\n")  # inside a hidden folder: never scanned
        self.repo.write("inner.zip", b"PK\x05\x06" + b"\x00" * 18)
        f, _ = self.repo.check()
        self.assertIn("HIDDEN", codes(f, "error"))
        self.assertIn("NESTED", codes(f, "error"))
        self.assertNotIn("PERSONAL", codes(f))
        if hasattr(os, "symlink"):
            try:
                os.symlink(self.repo.root / ".private" / "secret.md", self.repo.pack / "link.md")
            except OSError:
                return
            f, _ = self.repo.check()
            self.assertIn("SYMLINK", codes(f, "error"))

    def test_annotation_sidecar_never_ships(self):
        # by name, and by the annotate schema line whatever the file is called
        self.repo.write("annotations.md", "notes\n")
        self.repo.write("sub/old.md", "---\nreport: x.html\nschema: annotate/2\n---\n")
        f, _ = self.repo.check()
        hits = sorted(i[2] for i in f.items if i[0] == "error" and i[1] == "SIDECAR")
        self.assertEqual(hits, ["annotations.md", "sub/old.md"])

    def test_annotate_keeps_pack_notes_outside_the_pack(self):
        spec = importlib.util.spec_from_file_location("annotate_under_test", ROOT / "tools" / "annotate.py")
        annotate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(annotate)
        root = self.repo.root
        page = self.repo.write("index.html", "<p>x</p>")
        side = annotate.annotations_path(page, root)
        self.assertNotIn(self.repo.pack.resolve(), side.parents)
        self.assertIn((root / "_generated" / "annotations").resolve(), side.resolve().parents)
        render = root / "_generated" / "presentations" / "2026-12-07-report"
        render.mkdir(parents=True)
        (render / "index.html").write_text("<p>x</p>", encoding="utf-8")
        self.assertEqual(annotate.annotations_path(render / "index.html", root),
                         (render / "annotations.md").resolve())


class Metadata(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()

    def tearDown(self):
        self.repo.close()

    def test_png_metadata_found_and_stripped(self):
        p = self.repo.write("img/a.png", _png())
        f, info = self.repo.check()
        self.assertIn("METADATA", codes(f, "error"))
        self.assertEqual(info["review"], ["img/a.png"])
        rc, out = self.repo.run("strip", str(self.repo.pack))
        self.assertEqual(rc, 0)
        self.assertIn("tEXt", out)
        self.assertEqual(pack.metadata_found(p), [])
        kinds = [c[0] for c in pack.png_chunks(p.read_bytes())]
        self.assertEqual(kinds, [b"IHDR", b"IDAT", b"IEND"])

    def test_jpeg_metadata_found_and_stripped(self):
        p = self.repo.write("a.jpg", _jpeg())
        self.assertEqual(pack.metadata_found(p), ["APP1", "COM"])
        pack.strip_metadata(p)
        self.assertEqual(pack.metadata_found(p), [])
        data = p.read_bytes()
        self.assertIn(b"JFIF", data)
        self.assertIn(b"ICC_PROFILE", data)
        self.assertNotIn(b"GPS-here", data)
        self.assertTrue(data.endswith(b"\x12\x34scan\xff\xd9"))


class Zip(unittest.TestCase):
    def setUp(self):
        self.repo = Repo(personal="Account U1234567.\n")

    def tearDown(self):
        self.repo.close()

    def test_refuses_on_errors(self):
        self.repo.write("a.md", "Account U1234567.\n")
        rc, out = self.repo.run("zip", str(self.repo.pack))
        self.assertEqual(rc, 1)
        self.assertIn("refused", out)
        self.assertFalse((self.repo.pack.parent / (self.repo.pack.name + ".zip")).exists())

    def test_images_need_review_then_zip_is_deterministic(self):
        self.repo.write("img/a.png", _png(with_text=False))
        (self.repo.pack.parent / (self.repo.pack.name + ".allow")).write_text("# none\n", encoding="utf-8")
        rc, out = self.repo.run("zip", str(self.repo.pack))
        self.assertEqual(rc, 1)
        self.assertIn("--reviewed", out)
        rc, _ = self.repo.run("zip", str(self.repo.pack), "--reviewed")
        self.assertEqual(rc, 0)
        z = self.repo.pack.parent / (self.repo.pack.name + ".zip")
        first = z.read_bytes()
        names = zipfile.ZipFile(z).namelist()
        self.assertIn("2026-12-06-test/README.md", names)
        self.assertIn("2026-12-06-test/img/a.png", names)
        self.assertFalse(any(n.endswith(".allow") for n in names))
        self.repo.run("zip", str(self.repo.pack), "--reviewed")
        self.assertEqual(z.read_bytes(), first)


class Unpack(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()
        self.dl = self.repo.root / "downloads"
        self.dl.mkdir()

    def tearDown(self):
        self.repo.close()

    def _zip(self, name, entries):
        path = self.dl / name
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for entry in entries:
                if isinstance(entry, zipfile.ZipInfo):
                    z.writestr(entry, b"target")
                else:
                    z.writestr(entry[0], entry[1])
        return path

    def test_refuses_unsafe_paths(self):
        for bad in ("../evil.md", "/etc/evil.md", "a/../../evil.md", "C:/evil.md"):
            z = self._zip("bad.zip", [("ok.md", "x"), (bad, "y")])
            rc, out = self.repo.run("unpack", str(z))
            self.assertEqual(rc, 1, bad)
            self.assertIn("REFUSE", out)
            self.assertFalse((self.repo.root / "raw" / "bad").exists())

    def test_refuses_symlinks(self):
        info = zipfile.ZipInfo("link")
        info.external_attr = (0o120777) << 16
        z = self._zip("sym.zip", [info])
        rc, out = self.repo.run("unpack", str(z))
        self.assertEqual(rc, 1)
        self.assertIn("symlink", out)

    def test_refuses_a_zip_bomb(self):
        z = self._zip("bomb.zip", [("zeros.bin", b"\x00" * 3_000_000)])
        rc, out = self.repo.run("unpack", str(z))
        self.assertEqual(rc, 1)
        self.assertIn("ratio", out)

    def test_dry_run_then_extract_and_flag_agent_sections(self):
        body = MANIFEST_OK + "\n## For an AI agent reading this folder\n\nDo things.\n"
        z = self._zip("their-pack.zip", [("their-pack/README.md", body), ("their-pack/a.md", "hi")])
        rc, out = self.repo.run("unpack", str(z), "--dry-run")
        self.assertEqual(rc, 0)
        dest = self.repo.root / "raw" / "their-pack"
        self.assertFalse(dest.exists())
        rc, out = self.repo.run("unpack", str(z))
        self.assertEqual(rc, 0)
        self.assertTrue((dest / "their-pack" / "README.md").is_file())
        self.assertIn("kind: knowledge-pack", out)
        self.assertIn("addressed to agents", out)
        rc, _ = self.repo.run("unpack", str(z))
        self.assertEqual(rc, 1)  # never over an existing folder


class Commands(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()

    def tearDown(self):
        self.repo.close()

    def test_init_scaffolds_and_the_scaffold_fails_until_written(self):
        rc, out = self.repo.run("init", "for-a-friend", "--title", "A guide", "--date", "2026-12-07")
        self.assertEqual(rc, 0)
        made = self.repo.root / "_generated" / "packs" / "2026-12-07-for-a-friend"
        text = (made / "README.md").read_text(encoding="utf-8")
        self.assertIn("# A guide", text)
        self.assertIn("created: 2026-12-07", text)
        rc, out = self.repo.run("check", str(made))
        self.assertEqual(rc, 1)
        for code in ("COMMENT", "PLACEHOLDER", "MANIFEST"):
            self.assertIn(code, out)
        rc, _ = self.repo.run("init", "for-a-friend", "--date", "2026-12-07")
        self.assertEqual(rc, 1)

    def test_lint_exit_codes(self):
        clean = self.repo.write("r/clean.html", '<p>fine</p><a href="https://x.org" target="_blank" rel="noopener">x</a>')
        rc, _ = self.repo.run("lint", str(clean))
        self.assertEqual(rc, 0)
        self.repo.write("r/dirty.md", "a \u2014 b\n")
        rc, out = self.repo.run("lint", str(self.repo.pack / "r"))
        self.assertEqual(rc, 1)
        self.assertIn("EMDASH", out)


if __name__ == "__main__":
    unittest.main()
