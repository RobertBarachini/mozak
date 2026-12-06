#!/usr/bin/env python3
"""Link integrity + derived-backlink index for a plain-text knowledge repo.

Backlinks are never stored in notes; they are DERIVED from forward [[wikilinks]]
by this script (or plain grep). Conventions: AGENTS.md. Core tooling: stdlib only (AGENTS `tools/` row).

Usage:
  python3 tools/graph.py check [--about TEXT] # lint links (+ rule 3 syntax, advisory), write _generated/links.json
  python3 tools/graph.py backlinks <stem>     # who links to <stem>, with context lines
  python3 tools/graph.py rename <old> <new>   # rename a note + rewrite all references
  python3 tools/graph.py migrate              # in an instance, after a pull: repoint your links to stems the template renamed
  python3 tools/graph.py tags [tag]           # all frontmatter tags, or notes carrying one
  python3 tools/graph.py domains [domain]     # derived domain index (frontmatter `domain:`), or one domain's notes
  python3 tools/graph.py ownership            # in an instance: flag locally-authored template-owned files, stem collisions, reserved stems
  python3 tools/graph.py ownership --template # in the template: verify the shipping convention (mozak- prefix, rename ledger)
  python3 tools/graph.py follow-ups [--now T] # every follow-up: dated ones due first, then topic ones (check prints only what fired)
  python3 tools/graph.py follow-ups --explain [ANCHORS]  # what a topic item's anchors match, before or after it is written
  python3 tools/graph.py follow-ups --match TEXT         # the topic items TEXT fires ('-' reads stdin)

Notes are the .md files under pages/, journals/, sources/ (README.md excluded).
A wikilink target is a note's filename stem; stems must be unique repo-wide.
Known limitation: wikilinks inside fenced code blocks are counted like any other.
"""

import argparse
import json
import re
import subprocess
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import NamedTuple

WIKILINK = re.compile(r"\[\[([^\]\|#\n]+)(#[^\]\|\n]*)?(\|[^\]\n]*)?\]\]")
TITLE_RE = re.compile(r"^title:\s*(.+?)\s*$", re.M)
TAGS_RE = re.compile(r"^tags:\s*\[([^\]]*)\]", re.M)
DOMAIN_RE = re.compile(r"^domain:\s*\[([^\]]*)\]", re.M)
NOTE_DIRS = ("pages", "journals", "sources")
BIRTH_SEEDS = ("pages/start-here.md",)  # template-shipped pages that are instance-owned (SYNC)
RESERVED_PREFIX = "mozak-"  # every shipped page carries it; a token no research topic coins (AGENTS `pages/` row)
MIGRATIONS = "tools/migrations/renames.tsv"  # shipped stem renames, replayed by `migrate` (AGENTS rule 6)


def md_files(root: Path):
    for d in NOTE_DIRS:
        base = root / d
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*.md")):
            if p.name == "README.md":
                continue
            yield p


def slugify(s: str) -> str:
    return "-".join(t for t in re.split(r"[^a-z0-9]+", s.strip().lower()) if t)


def load(root: Path):
    """Return ({stem: {path, title, text}}, [(stem, kept_path, dupe_path)])."""
    notes, dupes = {}, []
    for p in md_files(root):
        rel = str(p.relative_to(root))
        if p.stem in notes:
            dupes.append((p.stem, notes[p.stem]["path"], rel))
            continue
        text = p.read_text(encoding="utf-8")
        m = TITLE_RE.search(text[:400])
        notes[p.stem] = {"path": rel, "title": m.group(1).strip('"') if m else p.stem, "text": text}
    return notes, dupes


def note_tags(text: str) -> list:
    """Frontmatter tags (flow-style `tags: [a, b]` only — the schema's form)."""
    m = TAGS_RE.search(text[:600])
    return [t.strip() for t in m.group(1).split(",") if t.strip()] if m else []


def cmd_tags(root: Path, tag=None) -> int:
    notes, _ = load(root)
    index = {}
    for stem, n in notes.items():
        for t in note_tags(n["text"]):
            index.setdefault(t, []).append(stem)
    if tag is not None:
        stems = sorted(index.get(tag, []))
        if not stems:
            print(f"no notes tagged '{tag}'")
        for s in stems:
            print(f"{notes[s]['path']}  ({notes[s]['title']})")
        return 0
    if not index:
        print("no tags found")
    for t in sorted(index):
        print(f"{t}: {len(index[t])}  —  {', '.join(sorted(index[t]))}")
    return 0


def note_domains(text: str) -> list:
    """Frontmatter domains (flow-style `domain: [a, b]` only — the schema's form)."""
    m = DOMAIN_RE.search(text[:600])
    return [d.strip() for d in m.group(1).split(",") if d.strip()] if m else []


def cmd_domains(root: Path, domain=None) -> int:
    """Derived domain lookup (AGENTS Domains section): frontmatter `domain:` lists are
    the mechanical index; the MOC is the curated layer. Never a maintained list."""
    notes, _ = load(root)
    index = {}
    for stem, n in notes.items():
        for d in note_domains(n["text"]):
            index.setdefault(d, []).append(stem)
    if domain is not None:
        stems = sorted(index.get(domain, []))
        if not stems:
            print(f"no notes in domain '{domain}'")
        for s in stems:
            print(f"{notes[s]['path']}  ({notes[s]['title']})")
        return 0
    if not index:
        print("no domains found")
    for d in sorted(index):
        moc = f"moc-{d}"
        hub = notes[moc]["path"] if moc in notes else "NO MOC (create moc-%s + link from start-here)" % d
        print(f"{d}: {len(index[d])} notes  —  hub: {hub}")
    return 0


SYNTAX_DIRS = ("pages/", "journals/")  # authored layers; sources/ are verbatim captures, immutable (rule 8)
FENCE_RE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE_RE = re.compile(r"(`+)(?:(?!\1).)+?\1")
LINK_DEST_RE = re.compile(r"\]\([^)\s]*(?:\s+\"[^\"]*\")?\)")  # markdown link targets, e.g. ](#anchor)
URL_RE = re.compile(r"<?https?://[^\s>]+>?")
BRACKETED_RE = re.compile(r"\[\[[^\]\n]*\]\]")  # any [[…]] span, incl. [[#heading]] that WIKILINK skips
BANNED = (  # AGENTS rule 3, in the order a line is scanned
    ("transclusion", re.compile(r"!\[\[[^\]\n]*\]\]")),
    ("hash-tag", re.compile(r"(?:^|(?<=[\s(\[{|,;:\"'*_~>]))#\[\[[^\]\n]*\]\]")),
    ("block ref", re.compile(r"\(\([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\)\)")),
    ("embed", re.compile(r"\{\{[^{}\n]+\}\}")),
    ("property", re.compile(r"^\s*(?:[-*]\s+)?[A-Za-z][\w-]*::(?=\s|$)")),
)
BARE_TAG_RE = re.compile(r"(?:^|(?<=[\s(\[{|,;:\"'*_~>]))#\w(?:[\w-]|/(?=\w))*")


def syntax_violations(text: str) -> list:
    """Rule 3's banned viewer-specific syntax in a note body: [(line, kind, token)].
    Frontmatter, fenced code, inline code, URLs and markdown link targets are skipped,
    so `# heading`, `page#anchor`, `[x](#anchor)`, `&#8212;` and `C#` never match; a
    bare `#826` does, since Logseq reads it as a page."""
    lines = text.split("\n")
    start = 0
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        start = end + 1 if end is not None else 0
    found, fence = [], None
    for i in range(start, len(lines)):
        line = lines[i]
        m = FENCE_RE.match(line)
        if m:
            fence = None if fence == m.group(1) else (fence or m.group(1))
            continue
        if fence:
            continue
        line = INLINE_CODE_RE.sub(" ", line)
        line = URL_RE.sub(" ", LINK_DEST_RE.sub("] ", line))
        for kind, rx in BANNED:
            for t in rx.findall(line):
                found.append((i + 1, kind, t.strip()))
            line = rx.sub(" ", line)
        line = BRACKETED_RE.sub(" ", line)    # [[note#heading]] and [[#heading]] are links, not tags
        for t in BARE_TAG_RE.findall(line):
            found.append((i + 1, "hash-tag", t))
    return found


FOLLOW_UPS = ".personal-shared/follow-ups.md"  # follow-ups, local-only (AGENTS rule 7)
FOLLOW_UPS_SEEN = "_generated/follow-ups-seen.json"  # the HEAD each topic item was first seen at
FOLLOW_UP_RE = re.compile(
    r"^[-*]\s+(?:(\d{4}-\d{2}-\d{2})(?:[ T](\d{2}:\d{2})(\s*(?:Z|UTC))?)?\s*)?"
    r"(?:\bon\s+([^|]*?)\s*)?\|\s*(\S.*?)\s*$")
WHEN_RE = re.compile(r"^\s*(\d{4}-\d{2}-\d{2})(?:[ T](\d{2}:\d{2})\s*(?:Z|UTC))?\s*$")
ANCHOR_RE = re.compile(  # one anchor of a topic item, then a comma or the end
    r'\s*(?:"([^"]+)"|“([^”]+)”|\[\[([^\]|#\n]+)\]\]|(domain|tag):([^\s,"]+)'
    r"|([a-z0-9][a-z0-9-]*))\s*(?:,|$)")
ANCHOR_FORMS = 'a note stem, domain:<d>, tag:<t> or a "quoted phrase", comma-separated'
ALIASES_RE = re.compile(r"^aliases:\s*\[([^\]]*)\]", re.M)
NOTE_REF_RE = re.compile(  # a note named in text: [[stem…, or a path ending in <dir>/…/<stem>.md
    r"\[\[([^\]\|#\n]+)|(?<![\w-])(?:pages|journals|sources)/(?:[\w.-]+/)*([\w-]+)\.md")
ABOUT_FOLLOW_UPS_RE = re.compile(r"\bfollow-?ups?\b", re.I)


class FollowUp(NamedTuple):
    """One item of the follow-ups file. A dated item has `when` and no anchors; a topic item
    has anchors, and a `when` only as its "not before"."""
    when: object       # aware UTC datetime, or None
    label: str         # the date as written, normalized; "" when there is none
    line: int
    what: str
    anchors: tuple = ()  # ((kind, value), …), kind one of phrase / stem / domain / tag

    @property
    def topic(self) -> bool:
        return bool(self.anchors)

    @property
    def key(self) -> str:
        """Identity across runs: the date and the text, not the anchors, so a rename that
        rewrites an anchor does not make the item new again."""
        return f"{self.label}|{self.what}"

    def armed_by_date(self, now) -> bool:
        return self.when is None or self.when <= now


def parse_when(s: str):
    """`YYYY-MM-DD`, or that plus `HH:MMZ` (space or `T`; `UTC` also accepted) -> aware
    UTC datetime; None when malformed. A bare date means 00:00Z. Times are UTC by
    contract, so a time without its `Z` is malformed rather than guessed at."""
    m = WHEN_RE.match(s)
    if not m:
        return None
    try:
        return datetime.strptime(f"{m.group(1)} {m.group(2) or '00:00'}", "%Y-%m-%d %H:%M") \
            .replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def parse_anchors(s: str):
    """A topic item's `on …` part -> ((kind, value), …), or None when any of it does not
    parse. Kinds: `phrase` ("quoted", straight or curly quotes), `stem` (bare, or written
    as [[stem]]), `domain` and `tag`."""
    s, out, pos = s.strip(), [], 0
    if not s:
        return None
    while pos < len(s):
        m = ANCHOR_RE.match(s, pos)
        if not m or m.end() == pos:
            return None
        phrase = m.group(1) or m.group(2)
        if phrase is not None:
            out.append(("phrase", phrase.strip()))
        elif m.group(3):
            out.append(("stem", m.group(3).strip()))
        elif m.group(4):
            out.append((m.group(4), m.group(5)))
        else:
            out.append(("stem", m.group(6)))
        pos = m.end()
    return tuple(out)


def anchor_label(a) -> str:
    kind, v = a
    return f'"{v}"' if kind == "phrase" else v if kind == "stem" else f"{kind}:{v}"


def anchors_label(anchors) -> str:
    return ", ".join(anchor_label(a) for a in anchors)


def parse_follow_ups(text: str):
    """Follow-up items from the file's text: ([FollowUp], [(line_no, reason, line)]). An
    item is a top-level bullet `- <when> | <what>`, `- on <anchors> | <what>`, or both
    (`- <when> on <anchors> | <what>`); indented lines are the item's own notes and headings
    or prose are the file's, so neither is read. Fenced blocks are skipped, so a format
    example can sit in the file. A top-level bullet that does not parse is reported, never
    silently dropped."""
    items, problems, fence = [], [], None
    for i, line in enumerate(text.split("\n"), 1):
        m = FENCE_RE.match(line)
        if m:
            fence = None if fence == m.group(1) else (fence or m.group(1))
            continue
        if fence or not re.match(r"^[-*]\s+\S", line):
            continue
        m = FOLLOW_UP_RE.match(line)
        if not m or not (m.group(1) or m.group(4) is not None):
            problems.append((i, "not `- YYYY-MM-DD[ HH:MMZ] | what` or `- on <anchors> | what`",
                             line.strip()))
            continue
        date, hm, z, anchor_text, what = m.groups()
        if hm and not z:
            problems.append((i, "time without `Z` (times are UTC)", line.strip()))
            continue
        when, label = None, ""
        if date:
            label = f"{date} {hm}Z" if hm else date
            when = parse_when(f"{date} {hm}Z" if hm else date)
            if when is None:
                problems.append((i, "no such date or time", line.strip()))
                continue
        anchors = ()
        if anchor_text is not None:
            anchors = parse_anchors(anchor_text)
            if not anchors:
                problems.append((i, f"anchors not understood (want {ANCHOR_FORMS})", line.strip()))
                continue
        items.append(FollowUp(when, label, i, what, anchors))
    return items, problems


def front_matter(text: str) -> str:
    if not text.startswith("---"):
        return ""
    end = text.find("\n---", 3)
    return text[:end] if end != -1 else ""


def note_aliases(text: str) -> list:
    """Frontmatter aliases (flow-style `aliases: [a, b]` only — the schema's form)."""
    m = ALIASES_RE.search(front_matter(text))
    return [a.strip().strip("\"'") for a in m.group(1).split(",") if a.strip()] if m else []


def topic_index(root: Path) -> dict:
    """What topic anchors resolve against: the notes, and the derived domain and tag
    membership (frontmatter, as `domains` and `tags` read it)."""
    notes, _ = load(root)
    idx = {"notes": notes, "domain": {}, "tag": {}}
    for stem, n in notes.items():
        for d in note_domains(n["text"]):
            idx["domain"].setdefault(d, set()).add(stem)
        for t in note_tags(n["text"]):
            idx["tag"].setdefault(t, set()).add(stem)
    return idx


def resolve_anchor(a, idx):
    """(words, stems) an anchor stands for, or None when it names nothing. Words are what
    text matching looks for; stems are the notes whose touch fires it. A stem gives its
    stem, title and aliases. A domain gives its name and its MOC's words as words (every
    member's title would be noise in prose) and all its notes, MOC included, as stems. A
    tag gives its name and the notes carrying it."""
    kind, v = a
    notes = idx["notes"]
    if kind == "phrase":
        return ({v}, set()) if norm_text(v) else None

    def words_of(stem):
        n = notes[stem]
        return {stem.replace("-", " "), n["title"], *note_aliases(n["text"])}

    if kind == "stem":
        return (words_of(v), {v}) if v in notes else None
    members = set(idx[kind].get(v, ()))
    if kind == "domain" and f"moc-{v}" in notes:
        members.add(f"moc-{v}")
        return {v.replace("-", " ")} | words_of(f"moc-{v}"), members
    return ({v.replace("-", " ").replace("/", " ")}, members) if members else None


def norm_text(s: str) -> str:
    """Lower case, accents dropped, every run of other than letters and digits one space:
    `Open-Weight`, `open weight` and `open_weight` read alike."""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[\W_]+", " ", s).strip()


def phrase_rx(phrase: str):
    """A whole-word matcher for one phrase over norm_text output, its last word taking a
    simple plural either way (`model` and `models` match each other); None for a phrase
    under three letters, which would match noise."""
    ws = norm_text(phrase).split()
    if len("".join(ws)) < 3:
        return None
    last = ws[-1]
    if len(last) > 3 and last.endswith("s") and not last.endswith(("ss", "us", "is")):
        last = last[:-1]
    body = r"\s+".join(re.escape(w) for w in ws[:-1] + [last])
    return re.compile(r"(?<![^\W_])" + body + r"(?:s|es)?(?![^\W_])")


class Watch(NamedTuple):
    item: FollowUp
    words: tuple        # ((shown, compiled matcher), …)
    stems: frozenset
    unresolved: tuple   # labels of the anchors that name nothing


def build_watches(items, idx) -> list:
    out = []
    for it in items:
        if not it.topic:
            continue
        words, stems, bad = [], set(), []
        for a in it.anchors:
            r = resolve_anchor(a, idx)
            if r is None:
                bad.append(anchor_label(a))
                continue
            words += sorted(r[0], key=str.lower)
            stems |= r[1]
        seen, rxs = set(), []
        for w in words:
            rx = phrase_rx(w)
            if rx is not None and rx.pattern not in seen:
                seen.add(rx.pattern)
                rxs.append((w, rx))
        out.append(Watch(it, tuple(rxs), frozenset(stems), tuple(bad)))
    return out


def mentions_follow_ups(text: str) -> bool:
    """Text about the follow-ups themselves (listing them, writing one) is not matched:
    otherwise reading the list out would fire every item on it."""
    return bool(ABOUT_FOLLOW_UPS_RE.search(text))


def referenced_stems(text: str, notes) -> set:
    found = ((m.group(1) or m.group(2) or "").strip() for m in NOTE_REF_RE.finditer(text))
    return {s for s in found if s in notes}


def watch_hits(watches, text="", stems=(), notes=None) -> list:
    """[(watch, reasons)] for each watch that `text` fires (its words, or a note it names by
    [[link]] or path) or the touched `stems` fire. Reasons: the matched words in quotes and
    the notes as [[stem]]."""
    norm = norm_text(text) if text else ""
    touched = set(stems) | (referenced_stems(text, notes) if text and notes else set())
    out = []
    for w in watches:
        reasons = [f'"{shown}"' for shown, rx in w.words if norm and rx.search(norm)]
        reasons += [f"[[{s}]]" for s in sorted(w.stems & touched)]
        if reasons:
            out.append((w, reasons))
    return out


def follow_up_arming(root: Path, items) -> dict:
    """{key: armed} for the topic items, recording in FOLLOW_UPS_SEEN (gitignored,
    disposable) the HEAD each was first seen at. An item arms once HEAD moves past that
    commit: the session that wrote it ends in a commit (rule 7), so its own edits and its
    closing summary never trip it. Without git every item counts as armed; a lost state
    file is re-recorded, which only delays arming to the next commit."""
    keys = sorted({it.key for it in items if it.topic})
    if not keys:
        return {}
    head = (_git(root, "rev-parse", "--verify", "-q", "HEAD") or "").strip() or None
    p = root / FOLLOW_UPS_SEEN
    try:
        seen = json.loads(p.read_text(encoding="utf-8"))
        seen = seen if isinstance(seen, dict) else {}
    except (OSError, ValueError):
        seen = {}
    state = {k: (seen[k] if k in seen else head) for k in keys}
    if state != seen:
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        except OSError:
            pass
    return {k: head is None or state[k] != head for k in keys}


def session_changes(root: Path):
    """(stems, text) of the note changes not yet committed: the changed and new notes, and
    the lines they add (a line about follow-ups dropped, per mentions_follow_ups). None
    without git or a first commit."""
    diff = _git(root, "diff", "HEAD", "--unified=0", "--no-color", "--no-ext-diff", "--", *NOTE_DIRS)
    if diff is None:
        return None
    names = _git(root, "diff", "HEAD", "--name-only", "--", *NOTE_DIRS) or ""
    new = [p for p in (_git(root, "ls-files", "--others", "--exclude-standard", "--", *NOTE_DIRS)
                       or "").split("\n") if p.endswith(".md")]
    stems = {Path(p).stem for p in names.split("\n") + new if p.endswith(".md")}
    added = [ln[1:] for ln in diff.split("\n") if ln.startswith("+") and not ln.startswith("+++")]
    for p in new:
        try:
            added += (root / p).read_text(encoding="utf-8").split("\n")
        except (OSError, UnicodeDecodeError):
            pass
    return stems, "\n".join(ln for ln in added if not mentions_follow_ups(ln))


def _watched(topics) -> str:
    labels = list(dict.fromkeys(anchor_label(a) for it in topics for a in it.anchors))
    return ", ".join(labels[:4]) + (f", +{len(labels) - 4} more" if len(labels) > 4 else "")


def _via(reasons) -> str:
    return ", ".join(reasons[:3]) + (f", +{len(reasons) - 3} more" if len(reasons) > 3 else "")


def read_follow_ups(root: Path):
    """(items, problems), or None when the file does not exist. Raises OSError or
    UnicodeDecodeError on an unreadable file."""
    p = root / FOLLOW_UPS
    if not p.is_file():
        return None
    return parse_follow_ups(p.read_text(encoding="utf-8"))


def follow_up_report(root: Path, now=None, about=None) -> list:
    """The lines `check` prints for the follow-ups file: [] when there is no file or it
    holds nothing, else one summary line, each DUE item (oldest first), each topic item
    TOUCHED, each UNRESOLVED anchor and UNPARSED line, and the reminder of what a reported
    item asks of the agent. A topic item is touched when it is armed (follow_up_arming), past
    its "not before", and matched by the note changes not yet committed (the notes, and the
    text they add) or by `about`, the closing check's summary of the session. The script
    decides, so the agent never compares dates or judges topics itself (AGENTS rule 7)."""
    try:
        parsed = read_follow_ups(root)
    except (OSError, UnicodeDecodeError) as e:
        return [f"follow-ups: cannot read {FOLLOW_UPS} ({e.__class__.__name__})"]
    if parsed is None or parsed == ([], []):
        return []
    items, problems = parsed
    now = now or datetime.now(timezone.utc)
    dated = sorted((it for it in items if not it.topic), key=lambda it: (it.when, it.line))
    due = [it for it in dated if it.when <= now]
    pending = [it for it in dated if it.when > now]
    topics = [it for it in items if it.topic]
    head = f"follow-ups: {len(due)} due, {len(pending)} pending"
    head += f" (next {pending[0].label})" if pending else ""
    head += f", {len(topics)} on topics ({_watched(topics)})" if topics else ""
    lines = [head + f" — {FOLLOW_UPS}"]
    lines += [f"  DUE {it.label}  {it.what}" for it in due]
    hits, unresolved = {}, []
    if topics:
        idx = topic_index(root)
        watches = build_watches(topics, idx)
        armed = follow_up_arming(root, items)
        live = [w for w in watches if armed.get(w.item.key) and w.item.armed_by_date(now)]
        changes = session_changes(root)
        if changes:
            for w, rs in watch_hits(live, changes[1], changes[0], idx["notes"]):
                hits.setdefault(w.item.line, (w, []))[1].extend(rs)
        if about and not mentions_follow_ups(about):
            for w, rs in watch_hits(live, about, (), idx["notes"]):
                hits.setdefault(w.item.line, (w, []))[1].extend(f"{r} in --about" for r in rs)
        unresolved = [(w.item.line, a) for w in watches for a in w.unresolved]
    for _, (w, rs) in sorted(hits.items()):
        lines.append(f"  TOUCHED on {anchors_label(w.item.anchors)}  {w.item.what}  (via {_via(rs)})")
    lines += [f"  UNRESOLVED {FOLLOW_UPS}:{ln} anchor {a} names no note, domain or tag"
              for ln, a in unresolved]
    lines += [f"  UNPARSED {FOLLOW_UPS}:{ln} {why}: {raw}" for ln, why, raw in problems]
    if due or hits:
        lines.append("  → end the next reply with a \"Follow-ups due\" section: the DUE and TOUCHED "
                     "items, then the count line (AGENTS rule 7)")
    return lines


def cmd_follow_ups(root: Path, now=None) -> int:
    """Every follow-up: dated ones due first, then pending by time, then topic items with
    whether each is armed — the full view `check` keeps short. `now` previews a later
    session (`--now 2026-12-08T09:00Z`)."""
    try:
        parsed = read_follow_ups(root)
    except (OSError, UnicodeDecodeError) as e:
        print(f"follow-ups: cannot read {FOLLOW_UPS} ({e})")
        return 1
    if parsed is None:
        print(f"follow-ups: none — no {FOLLOW_UPS} (AGENTS rule 7 defines it)")
        return 0
    items, problems = parsed
    now = now or datetime.now(timezone.utc)
    dated = sorted((it for it in items if not it.topic), key=lambda it: (it.when, it.line))
    due = [it for it in dated if it.when <= now]
    pending = [it for it in dated if it.when > now]
    topics = [it for it in items if it.topic]
    print(f"follow-ups at {now:%Y-%m-%d %H:%MZ}: {len(due)} due, {len(pending)} pending, "
          f"{len(topics)} on topics — {FOLLOW_UPS}")
    for it in due:
        print(f"  DUE      {it.label:<17}  {it.what}")
    for it in pending:
        print(f"  pending  {it.label:<17}  {it.what}")
    if topics:
        idx = topic_index(root)
        armed = follow_up_arming(root, items)
        for w in build_watches(topics, idx):
            it = w.item
            state = (f"not before {it.label}" if not it.armed_by_date(now)
                     else "armed" if armed.get(it.key) else "arms at the next commit")
            print(f"  topic    on {anchors_label(it.anchors)}  {it.what}  [{state}]")
            for a in w.unresolved:
                print(f"  UNRESOLVED {FOLLOW_UPS}:{it.line} anchor {a} names no note, domain or tag")
    for ln, why, raw in problems:
        print(f"  UNPARSED {FOLLOW_UPS}:{ln} {why}: {raw}")
    return 0


def cmd_follow_up_explain(root: Path, anchor_text=None) -> int:
    """What each anchor stands for: the words text matching looks for and how many notes
    count as touching it. For every topic item in the file, or for `anchor_text` (a line's
    `on …` part) before it is written, so an anchor is checked when it is chosen rather than
    discovered wrong when it fails to fire."""
    if anchor_text:
        anchors = parse_anchors(re.sub(r"^\s*on\s+", "", anchor_text))
        if not anchors:
            print(f"explain: anchors not understood (want {ANCHOR_FORMS})")
            return 1
        items = [FollowUp(None, "", 0, "(not written yet)", anchors)]
    else:
        try:
            parsed = read_follow_ups(root)
        except (OSError, UnicodeDecodeError) as e:
            print(f"follow-ups: cannot read {FOLLOW_UPS} ({e})")
            return 1
        items = [it for it in (parsed[0] if parsed else []) if it.topic]
        if not items:
            print("explain: no topic follow-ups")
            return 0
    idx = topic_index(root)
    for it in items:
        print(f"on {anchors_label(it.anchors)}  {it.what}")
        for a in it.anchors:
            r = resolve_anchor(a, idx)
            if r is None:
                print(f"  {anchor_label(a)}: UNRESOLVED: names no note, domain or tag")
                continue
            words = [w for w in sorted(r[0], key=str.lower) if phrase_rx(w)]
            shown = ", ".join(f'"{w}"' for w in words[:8]) + (f", +{len(words) - 8} more" if len(words) > 8 else "")
            print(f"  {anchor_label(a)}: words {shown or '(none)'}; notes {len(r[1])}")
    return 0


def cmd_follow_up_match(root: Path, text: str, now=None) -> int:
    """The topic items `text` fires: what any agent runs on a message or a summary, and the
    matching the Claude Code hook calls. An armed hit prints as MATCH; a hit on an item not
    armed yet, or before its "not before", prints in lower case with the reason."""
    try:
        parsed = read_follow_ups(root)
    except (OSError, UnicodeDecodeError) as e:
        print(f"follow-ups: cannot read {FOLLOW_UPS} ({e})")
        return 1
    topics = [it for it in (parsed[0] if parsed else []) if it.topic]
    if not topics:
        print("match: no topic follow-ups")
        return 0
    if mentions_follow_ups(text):
        print("match: the text is about follow-ups themselves, so it is not matched")
        return 0
    now = now or datetime.now(timezone.utc)
    idx = topic_index(root)
    armed = follow_up_arming(root, parsed[0])
    hits = watch_hits(build_watches(topics, idx), text, (), idx["notes"])
    print(f"match: {len(hits)} of {len(topics)} topic follow-up(s) fire")
    for w, rs in hits:
        it = w.item
        why = (f"not before {it.label}" if not it.armed_by_date(now)
               else None if armed.get(it.key) else "not armed yet: set since the last commit")
        tag = "MATCH" if why is None else "match"
        print(f"  {tag}  on {anchors_label(it.anchors)}  {it.what}  (via {_via(rs)})"
              + (f"  [{why}]" if why else ""))
    return 0


def rewrite_follow_up_stems(root: Path, mapping: dict) -> int:
    """Repoint the follow-ups file at renamed stems ({old: new}): stem anchors, bare or
    [[…]], and wikilinks and note paths anywhere in it, so a rename never strands an item
    on a stem that no longer exists. Returns the number of rewrites; the file is untouched
    when there are none."""
    p = root / FOLLOW_UPS
    if not mapping or not p.is_file():
        return 0
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return 0
    count = 0

    def anchor_sub(m):
        nonlocal count
        v = (m.group(3) or m.group(6) or "").strip()
        if v in mapping and not (m.group(1) or m.group(2)):
            count += 1
            return m.group(0).replace(v, mapping[v], 1)
        return m.group(0)

    lines = text.split("\n")
    for i, line in enumerate(lines):
        m = FOLLOW_UP_RE.match(line)
        if m and m.group(4) and parse_anchors(m.group(4)):
            seg = ANCHOR_RE.sub(anchor_sub, m.group(4))
            lines[i] = line[:m.start(4)] + seg + line[m.end(4):]
    text2 = "\n".join(lines)
    for old, new in mapping.items():
        text2, k = re.subn(r"\[\[" + re.escape(old) + r"(?=[\]#\|])", "[[" + new, text2)
        text2, j = re.subn(r"((?<![\w-])(?:pages|journals|sources)/(?:[\w.-]+/)*)" + re.escape(old)
                           + r"\.md", lambda m: m.group(1) + new + ".md", text2)
        count += k + j
    if text2 != text:
        p.write_text(text2, encoding="utf-8")
        print(f"rewrote {FOLLOW_UPS}")
    return count


def cmd_check(root: Path, now=None, about=None) -> int:
    notes, dupes = load(root)
    by_slug = {slugify(s): s for s in notes}
    out = {s: [] for s in notes}
    back = {s: [] for s in notes}
    broken, sloppy = [], []
    for stem, n in notes.items():
        for m in WIKILINK.finditer(n["text"]):
            target = m.group(1).strip()
            r = target if target in notes else by_slug.get(slugify(target))
            if r is None:
                broken.append({"in": n["path"], "target": target})
                continue
            if r != target:
                sloppy.append({"in": n["path"], "wrote": target, "actual": r})
            if r not in out[stem]:
                out[stem].append(r)
            if stem not in back[r]:
                back[r].append(stem)
    orphans = sorted(
        s for s, n in notes.items()
        if not out[s] and not back[s] and not n["path"].startswith("journals/")
    )

    gen = root / "_generated"
    gen.mkdir(exist_ok=True)
    index = {
        "note_count": len(notes),
        "notes": {
            s: {"path": n["path"], "title": n["title"],
                "outlinks": sorted(out[s]), "backlinks": sorted(back[s])}
            for s, n in notes.items()
        },
        "broken": broken,
        "orphans": orphans,
    }
    (gen / "links.json").write_text(
        json.dumps(index, indent=1, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"notes: {len(notes)}  links: {sum(len(v) for v in out.values())}  "
          f"broken: {len(broken)}  duplicate stems: {len(dupes)}  orphans: {len(orphans)}")
    for stem, kept, dupe in dupes:
        print(f"  DUPLICATE stem '{stem}': {kept} vs {dupe}")
    for b in broken:
        print(f"  BROKEN {b['in']} -> [[{b['target']}]]")
    if broken:                 # stale links to a stem the template renamed have a one-command fix
        try:
            chain = resolve_chain(load_migrations(root))
            stale = sorted({b["target"] for b in broken
                            if b["target"] not in notes and chain.get(b["target"]) in notes})
        except ValueError:
            stale = []
        if stale:
            print(f"  hint: {len(stale)} broken target(s) are stems the template renamed "
                  f"({', '.join(stale)}) — run `python3 tools/graph.py migrate`, then check again "
                  "(AGENTS rule 6, SYNC pull ritual)")
    for s in sloppy:
        print(f"  note: {s['in']} writes [[{s['wrote']}]] (resolves to [[{s['actual']}]] — normalize)")
    for o in orphans:
        print(f"  orphan (no links in or out): {notes[o]['path']}")
    syntax = [(n["path"], ln, kind, tok)    # advisory: rule 3 is a MUST, but exit stays links + stems
              for n in notes.values() if n["path"].startswith(SYNTAX_DIRS)
              for ln, kind, tok in syntax_violations(n["text"])]
    for path, ln, kind, tok in sorted(syntax):
        print(f"  SYNTAX {path}:{ln} {kind} {tok}")
    if syntax:
        print(f"  → {len(syntax)} use(s) of syntax AGENTS rule 3 bans in note bodies; the rule says "
              "what to write instead. Captures in sources/ are not scanned (verbatim, immutable).")
    print("index: _generated/links.json")
    try:                       # follow-ups (rule 7): advisory, never changes the exit
        for line in follow_up_report(root, now, about):
            print(line)
    except Exception as e:
        print(f"follow-ups: skipped ({e.__class__.__name__})")
    rc = 1 if (broken or dupes) else 0
    try:                       # advisory ownership guard (rule 7 bracket); never wedges check
        cmd_ownership(root, strict=False, verbose=False)
    except Exception:
        pass
    return rc


def cmd_backlinks(root: Path, stem: str) -> int:
    notes, _ = load(root)
    pat = re.compile(r"\[\[" + re.escape(stem) + r"(?=[\]#\|])")
    hits = 0
    for n in notes.values():
        for i, line in enumerate(n["text"].splitlines(), 1):
            if pat.search(line):
                print(f"{n['path']}:{i}: {line.strip()}")
                hits += 1
    if not hits:
        print(f"no notes link to [[{stem}]]")
    return 0


def cmd_rename(root: Path, old: str, new: str) -> int:
    notes, _ = load(root)
    if old not in notes:
        sys.exit(f"error: no note with stem '{old}'")
    if new in notes:
        sys.exit(f"error: '{new}' already exists")
    if new != slugify(new):
        sys.exit(f"error: '{new}' is not kebab-case (want '{slugify(new)}')")
    pat = re.compile(r"\[\[" + re.escape(old) + r"(?=[\]#\|])")
    touched = 0
    for p in md_files(root):
        text = p.read_text(encoding="utf-8")
        text2 = pat.sub("[[" + new, text)
        if text2 != text:
            p.write_text(text2, encoding="utf-8")
            touched += 1
            print(f"rewrote {p.relative_to(root)}")
    if rewrite_follow_up_stems(root, {old: new}):
        touched += 1
    src = root / notes[old]["path"]
    dst = src.with_name(new + ".md")
    src.rename(dst)
    print(f"renamed {notes[old]['path']} -> {dst.relative_to(root)}")
    print(f"{touched} file(s) rewritten. Now run: python3 tools/graph.py check")
    return 0


def load_migrations(root: Path):
    """Shipped stem renames, oldest first, as [(date, old, new)] from the ledger
    (tab-separated; blank lines and `#` comments skipped). No ledger ⇒ []. A malformed
    row raises ValueError — callers decide whether that wedges them."""
    p = root / MIGRATIONS
    if not p.is_file():
        return []
    rows = []
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = [t.strip() for t in s.split("\t")]
        if len(parts) != 3 or not all(parts):
            raise ValueError(f"{MIGRATIONS}:{i}: expected date<TAB>old-stem<TAB>new-stem, got {line!r}")
        rows.append(tuple(parts))
    return rows


def resolve_chain(rows):
    """{old: final} — follow a→b, b→c to c, so a link written before two renames still
    lands on the stem that exists today. Cycles stop at the first repeat."""
    nxt = {o: n for _, o, n in rows}
    out = {}
    for o in nxt:
        cur, seen = o, set()
        while cur in nxt and cur not in seen:
            seen.add(cur)
            cur = nxt[cur]
        out[o] = cur
    return out


def reserved_violations(local_paths, roster):
    """Local `pages/mozak-*.md` outside the template roster: a stem an instance coined
    inside the reserved prefix (AGENTS `pages/` row). Pure, for the ownership guard."""
    return sorted(p for p in local_paths
                  if Path(p).stem.startswith(RESERVED_PREFIX)
                  and p not in roster and p not in BIRTH_SEEDS)


def template_convention(root: Path):
    """Problems with the template's shipping convention, [] when clean: every pages/*.md
    except birth seeds and `moc-*` hubs carries RESERVED_PREFIX; the ledger parses; each
    ledger row's final stem exists and its old stem does not. Run in the template only —
    an instance's own pages legitimately lack the prefix."""
    problems = []
    notes, _ = load(root)
    pages = root / "pages"
    for p in sorted(pages.glob("*.md")) if pages.is_dir() else []:
        rel = f"pages/{p.name}"
        if rel in BIRTH_SEEDS or p.stem.startswith("moc-") or p.stem.startswith(RESERVED_PREFIX):
            continue
        problems.append(f"{rel}: shipped page without the `{RESERVED_PREFIX}` prefix")
    try:
        rows = load_migrations(root)
    except ValueError as e:
        return problems + [str(e)]
    chain = resolve_chain(rows)
    for _, o, n in rows:
        if n != slugify(n):
            problems.append(f"{MIGRATIONS}: '{n}' is not kebab-case")
        if chain[o] not in notes:
            problems.append(f"{MIGRATIONS}: {o} -> {n}: no note '{chain[o]}' exists")
        if o in notes:
            problems.append(f"{MIGRATIONS}: {o} -> {n}: old stem '{o}' still exists")
    return problems


def cmd_migrate(root: Path) -> int:
    """Instance side of a shipped stem rename (AGENTS rule 6, SYNC pull ritual). The pull
    already moved the template's file; what is left stale is the instance's own `[[old]]`
    links, which `rename` cannot fix because the old note is gone. For every ledger row
    whose final stem exists here while the old stem does not, rewrite `[[old]]`,
    `[[old|…]]` and `[[old#…]]` across the note directories. A row whose old stem still
    exists is left alone — that note is the instance's own, and so are links to it.
    Idempotent: a second run rewrites nothing."""
    try:
        rows = load_migrations(root)
    except ValueError as e:
        sys.exit(f"error: {e}")
    if not rows:
        print(f"migrate: no ledger at {MIGRATIONS} — nothing to replay")
        return 0
    notes, _ = load(root)
    chain = resolve_chain(rows)
    todo = [(o, n) for o, n in chain.items() if n in notes and o not in notes and o != n]
    for o, n in sorted(chain.items()):
        if o in notes and n in notes and o != n:
            print(f"migrate: [[{o}]] left alone — a local note with that stem exists, so links "
                  f"to it are yours (the template's page is [[{n}]])")
    if not todo:
        print(f"migrate: nothing pending — {len(rows)} ledger row(s), all applied or not yet pulled")
        return 0
    pats = [(o, n, re.compile(r"\[\[" + re.escape(o) + r"(?=[\]#\|])")) for o, n in todo]
    hits = {o: 0 for o, _ in todo}
    touched = 0
    for p in md_files(root):
        text = p.read_text(encoding="utf-8")
        text2 = text
        for o, n, pat in pats:
            text2, k = pat.subn("[[" + n, text2)
            hits[o] += k
        if text2 != text:
            p.write_text(text2, encoding="utf-8")
            touched += 1
            print(f"rewrote {p.relative_to(root)}")
    if rewrite_follow_up_stems(root, dict(todo)):   # follow-ups anchored on a renamed stem
        touched += 1
    for o, n in todo:
        if hits[o]:
            print(f"migrate: [[{o}]] -> [[{n}]]  ({hits[o]} link(s))")
    if not touched:
        print("migrate: nothing pending — no stale links to renamed stems")
        return 0
    print(f"{touched} file(s) rewritten. Now run: python3 tools/graph.py check")
    return 0


def _git(root: Path, *args):
    """Run git in `root`; return stdout str, or None on any failure (git missing, not a
    repo, non-zero exit). Ownership degrades to a no-op rather than erroring."""
    try:
        r = subprocess.run(["git", "-C", str(root), *args],
                           capture_output=True, text=True)
    except (OSError, ValueError):
        return None
    return r.stdout if r.returncode == 0 else None


def _cell_globs(cell: str):
    """(owned, excluded) path globs from one Ownership-table cell: every `backticked`
    token, trailing slash stripped; a token inside an `except ( … )` span is excluded."""
    spans = []
    for m in re.finditer(r"except", cell):
        close = cell.find(")", m.end())
        spans.append((m.end(), close if close != -1 else len(cell)))
    owned, excl = [], []
    for m in re.finditer(r"`([^`]+)`", cell):
        tok = m.group(1).strip().rstrip("/")
        (excl if any(a <= m.start() < b for a, b in spans) else owned).append(tok)
    return owned, excl


def parse_ownership(root: Path):
    """Template-owned + shared-evolving path sets, parsed from SYNC.md's Ownership table
    — the ONE normative home (AGENTS rule 9); never hardcode the list here."""
    owned, excludes, shared = [], [], []
    for line in (root / "SYNC.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("| **Template-owned**"):
            owned, excludes = _cell_globs(line.split("|")[2])
        elif line.startswith("| **Shared-evolving**"):
            shared = [t for t in _cell_globs(line.split("|")[2])[0]
                      if t.endswith(".md") and "*" not in t]
    return owned, excludes, shared


def cmd_ownership(root: Path, strict=False, template_ref="template/main",
                  verbose=True, upstream_reminders=False, template_mode=False) -> int:
    """In an INSTANCE (a repo with a `template` remote), flag template-owned files the
    instance authored locally — a boundary violation (SYNC Ownership table). The
    template-shipped meta pages are covered via a dynamic roster (ls-tree of the
    template ref, minus birth seeds). Detection diffs from the merge-base with the
    template, so being un-pulled never false-positives; content byte-identical to the
    template ref is a sync receipt, never flagged (a pull-in-progress stays clean).
    A flagged roster page absent at the merge-base is reported as STEM-COLLISION
    (rename the local note before merging) rather than OWNED-EDIT.
    A local `pages/mozak-*.md` outside the roster is RESERVED-STEM: the prefix belongs to
    template-shipped pages (AGENTS `pages/` row).
    No-op (exit 0) in the template repo, or when no template baseline is available —
    except with `template_mode`, the template's own check of its shipping convention
    (`template_convention`), which is never inferred: an instance's CI checkout also has
    no `template` remote, so the caller says which repo this is."""
    if template_mode:
        problems = template_convention(root)
        print(f"ownership --template: {len(problems)} convention problem(s)"
              + ("" if problems else f" — every shipped page carries `{RESERVED_PREFIX}`, ledger consistent"))
        for pr in problems:
            print(f"  {pr}")
        return 1 if problems else 0
    remotes = _git(root, "remote")
    if remotes is None:
        if verbose:
            print("ownership: git unavailable — skipping")
        return 0
    if "template" not in remotes.split():
        if verbose:
            print("ownership: not an instance (no `template` remote) — skipping")
        return 0

    owned, excludes, shared = parse_ownership(root)
    if not owned:                       # fail loud: a reworded table must not pass silently
        print("ownership: parsed 0 template-owned paths from SYNC.md — Ownership table "
              "format changed?")
        return 1 if strict else 0

    mb = _git(root, "merge-base", "HEAD", template_ref)
    if mb is None and template_ref == "template/main":
        template_ref = "template/HEAD"          # propagate: roster + receipt diffs below
        mb = _git(root, "merge-base", "HEAD", template_ref)
    if mb is None:
        if verbose:
            print(f"ownership: no merge-base with {template_ref} — run "
                  "`git fetch template`. Skipping.")
        return 0
    mb = mb.strip()

    def changed(spec, *diffargs):
        """File set from `git diff --name-only`; None on git failure (≠ empty diff)."""
        out = _git(root, "diff", "--name-only", *diffargs, "--", *spec)
        return None if out is None else set(out.split())

    # The meta-page roster is dynamic — the template's own pages/ listing (SYNC
    # Ownership: that listing IS the roster; birth seeds are instance-owned).
    ls = _git(root, "ls-tree", "--name-only", template_ref, "pages/")
    meta_pages = [p for p in (ls.split("\n") if ls else []) if p and p not in BIRTH_SEEDS]

    pathspec = owned + meta_pages + [f":(exclude){e}" for e in excludes]
    candidates = (changed(pathspec, mb, "HEAD") or set()) | (changed(pathspec, "HEAD") or set())
    # Sync receipts are not authorship: drop anything byte-identical to the template's
    # content (this keeps a pull-in-progress clean even with the pre-commit hook on).
    # A FAILED receipt diff must skip the filter, never blank the candidate set.
    receipt_diff = changed(pathspec, template_ref)
    if receipt_diff is not None:
        candidates &= receipt_diff
    elif verbose:
        print(f"ownership: cannot diff against {template_ref} — receipt filter skipped")

    def in_tree(ref, path):
        return _git(root, "cat-file", "-e", f"{ref}:{path}") is not None

    # A flagged meta page the merge-base never had is a STEM COLLISION (the instance
    # coined the stem before the template shipped it), not an edit of a template page.
    collisions = sorted(c for c in candidates
                        if c in meta_pages and not in_tree(mb, c) and (root / c).exists())
    # A local pages/mozak-*.md the template does not ship coins a reserved stem — listed
    # from disk, so an uncommitted file is caught too.
    pages_dir = root / "pages"
    local_pages = sorted(f"pages/{p.name}" for p in pages_dir.glob("*.md")) if pages_dir.is_dir() else []
    reserved = reserved_violations(local_pages, meta_pages)
    violations = sorted(candidates - set(collisions) - set(reserved))

    if violations or collisions or reserved or verbose:
        print(f"ownership: {len(violations)} template-owned file(s) authored locally"
              + (f", {len(collisions)} stem collision(s)" if collisions else "")
              + (f", {len(reserved)} reserved stem(s)" if reserved else ""))
    for v in violations:
        print(f"  OWNED-EDIT {v}")
    for r in reserved:
        print(f"  RESERVED-STEM {r} — the `{RESERVED_PREFIX}` prefix is reserved for template-shipped "
              f"pages (AGENTS `pages/` row); rename the local note "
              f"(`python3 tools/graph.py rename {Path(r).stem} <new-stem>`).")
    for c in collisions:
        print(f"  STEM-COLLISION {c} — the template ships this stem; rename the local "
              f"note first (`python3 tools/graph.py rename {Path(c).stem} <new-stem>`), "
              "then merge. The template owns its stems.")
    if violations:
        url = (_git(root, "remote", "get-url", "template") or "template").strip()
        print(f"  → route upstream (do NOT edit here): make the change in the template "
              f"checkout ({url}), generalized; the human commits + pushes; then "
              "`git merge template/main` here. See SYNC 'Instance upstreams an improvement'.")
    if upstream_reminders and shared:
        for s in sorted((changed(shared, mb, "HEAD") or set()) | (changed(shared, "HEAD") or set())):
            print(f"  shared-evolving changed (upstream any generic improvement): {s}")

    return 1 if ((violations or reserved) and strict) else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent,
                    help="repo root (default: parent of tools/)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_check = sub.add_parser("check")
    p_check.add_argument("--about", default=None, metavar="TEXT",
                         help="at the closing check: one line on what the session discussed, "
                              "matched against topic follow-ups (AGENTS rule 7)")
    p_back = sub.add_parser("backlinks")
    p_back.add_argument("stem")
    p_ren = sub.add_parser("rename")
    p_ren.add_argument("old")
    p_ren.add_argument("new")
    sub.add_parser("migrate")
    p_tags = sub.add_parser("tags")
    p_tags.add_argument("tag", nargs="?", default=None)
    p_dom = sub.add_parser("domains")
    p_dom.add_argument("domain", nargs="?", default=None)
    p_own = sub.add_parser("ownership")
    p_own.add_argument("--strict", action="store_true")
    p_own.add_argument("--template-ref", default="template/main")
    p_own.add_argument("--upstream-reminders", action="store_true")
    p_own.add_argument("--template", action="store_true",
                       help="this checkout IS the template: verify the shipping convention instead")
    p_fu = sub.add_parser("follow-ups")
    p_fu.add_argument("--now", default=None, metavar="T",
                      help="evaluate at this UTC time (YYYY-MM-DD[THH:MMZ]) instead of now")
    fu_mode = p_fu.add_mutually_exclusive_group()
    fu_mode.add_argument("--explain", nargs="?", const="", default=None, metavar="ANCHORS",
                         help="what each topic item's anchors match; with ANCHORS (a line's "
                              "`on …` part), what they would match before the line is written")
    fu_mode.add_argument("--match", default=None, metavar="TEXT",
                         help="the topic follow-ups TEXT fires ('-' reads stdin)")
    args = ap.parse_args()
    if args.cmd == "check":
        return cmd_check(args.root, about=args.about)
    if args.cmd == "follow-ups":
        now = None
        if args.now is not None:
            now = parse_when(args.now)
            if now is None:
                sys.exit(f"error: --now {args.now!r} is not YYYY-MM-DD or YYYY-MM-DD HH:MMZ")
        if args.explain is not None:
            return cmd_follow_up_explain(args.root, args.explain)
        if args.match is not None:
            text = sys.stdin.read() if args.match == "-" else args.match
            return cmd_follow_up_match(args.root, text, now)
        return cmd_follow_ups(args.root, now)
    if args.cmd == "migrate":
        return cmd_migrate(args.root)
    if args.cmd == "backlinks":
        return cmd_backlinks(args.root, args.stem)
    if args.cmd == "tags":
        return cmd_tags(args.root, args.tag)
    if args.cmd == "domains":
        return cmd_domains(args.root, args.domain)
    if args.cmd == "ownership":
        return cmd_ownership(args.root, strict=args.strict,
                             template_ref=args.template_ref,
                             upstream_reminders=args.upstream_reminders,
                             template_mode=args.template)
    return cmd_rename(args.root, args.old, args.new)


if __name__ == "__main__":
    sys.exit(main())
