#!/usr/bin/env python3
# recipe: yt-transcript
# input:  YouTube URL; or a .json3/.srv3/.vtt subtitle file via --sub; or a pasted transcript panel via --panel
# output: clean transcript text on stdout (VTT repeats collapsed; a panel becomes stamped paragraphs under chapters)
# needs:  URL mode: yt-dlp + a JS runtime + yt-dlp-ejs (SETUP §6, Ingestion toolchain); --sub, --panel: nothing
# usage:  python3 tools/recipes/yt-transcript.py <url> [--lang en] [--keep-timestamps] | --sub FILE | --panel FILE|- [--title T]

"""Fetch and/or clean a YouTube transcript into capture-ready plain text.

Prefers **json3**, YouTube's native timed-text JSON: one event per caption group,
no rolling duplicates, no inline markup. VTT is the fallback for everything else,
and it is the format that needs the work — auto-caption VTT re-emits the previous
rolling line in every cue and embeds timing tags like <00:00:01.319><c> word</c>,
so this recipe collapses the repeats and strips the markup. That parsing is the
thing nobody should re-derive per session.

Human-authored subtitles beat ASR, so both --write-subs and --write-auto-subs are
requested and yt-dlp prefers the former. Run locally: cloud/datacenter IPs get
blocked. Full YouTube support needs a JavaScript runtime *and* the yt-dlp-ejs
challenge solver; the recipe asks yt-dlp itself whether both are present (its
offline `-v` header), because a runtime on PATH proves neither — see the
mozak-ingestion-toolchain page for why, SETUP §6 (Ingestion toolchain) for the install.

URL mode is web acquisition, so it is gated on `[consent].acknowledged` like every
fetch recipe, and it hands `.personal-shared/cookies.txt` to yt-dlp when the jar is
present and `advanced_acquisition` is set (rung T5 — age-restricted or members-only
content; public captions need no cookies). `--sub` mode is offline and ungated.

**A refusal is not an absence.** When YouTube answers 429 or 403, demands a bot check,
or yt-dlp asks for browser impersonation, the captions still exist; the host has said
no, and the acquisition ladder's rule is to stop (honour Retry-After, never retry from
elsewhere; impersonation, rung T3, is never automatic). The next step is rung T6: the user copies
the video page's transcript panel and `--panel` cleans the paste, offline and ungated.
Whisper is for videos with no captions at all. The failure message says which case
yt-dlp's own output points to, rather than guessing "no captions" for every failure.

A stale yt-dlp is the other quiet failure: its challenge solver can be present, so `-v`
reports nothing missing, and still fail every challenge. yt-dlp's version is its build
date, so the runtime check also warns when that date is more than STALE_DAYS old.

**A success can be fiction.** A caption track can come back corrupt or machine-translated
from a misidentified language, with exit 0 and a plausible size (seen 2026-08-29: an English
video about posture returned unrelated word salad). URL mode reads the video's title in the
same yt-dlp call and warns when the transcript shares almost none of its content words;
--title gives --sub and --panel the same check. It warns and never exits, since a title can
legitimately differ from what is said.
"""

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import policy as _policy  # noqa: E402  (sibling recipe module, stdlib-only)

ROOT = Path(__file__).resolve().parent.parent.parent

INLINE_TAG = re.compile(r"<[^>]+>")
CUE_TIME = re.compile(r"^(\d{2}):(\d{2}):(\d{2})[.,]\d{3}\s+-->")
HEADER_BLOCK = re.compile(r"^(WEBVTT|Kind:|Language:|NOTE|STYLE|REGION)")


def clean_vtt(text: str, keep_timestamps: bool = False) -> str:
    """VTT -> deduplicated plain text (one line per surviving cue line)."""
    out, last = [], None
    stamp = ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line or HEADER_BLOCK.match(line) or line.isdigit():
            continue
        m = CUE_TIME.match(line)
        if m:
            h, mnt, s = int(m.group(1)), int(m.group(2)), int(m.group(3))
            stamp = f"[{h * 60 + mnt:02d}:{s:02d}] " if keep_timestamps else ""
            continue
        line = INLINE_TAG.sub("", line).strip()
        if not line or line == last:
            continue
        out.append(stamp + line)
        last = line
    return "\n".join(out)


def clean_json3(text: str, keep_timestamps: bool = False) -> str:
    """json3 -> plain text. No dedup needed: events do not overlap by construction."""
    data = json.loads(text)
    out = []
    for ev in data.get("events", []):
        segs = ev.get("segs")
        if not segs:                      # window/position events carry no text
            continue
        line = "".join(s.get("utf8", "") for s in segs).strip()
        if not line:                      # bare newline segments
            continue
        if keep_timestamps:
            s = int(ev.get("tStartMs", 0)) // 1000
            line = f"[{s // 60:02d}:{s % 60:02d}] " + line
        out.append(line)
    return "\n".join(out)


def clean_sub(path: Path, keep_timestamps: bool = False) -> str:
    """Dispatch on suffix, falling back to sniffing the first byte."""
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".json3" or text.lstrip()[:1] == "{":
        return clean_json3(text, keep_timestamps)
    return clean_vtt(text, keep_timestamps)


SETUP_FIX = "Fix: SETUP.md §6 (Ingestion toolchain), the yt-dlp block; user-level, no sudo."


def parse_debug_header(text: str):
    """Read yt-dlp's own `-v` debug header: (usable, listed, has_ejs), or None when the
    header carries no "JS runtimes" line (a yt-dlp from before the 2025.11 EJS change).

    The line reads like `[debug] JS runtimes: deno-2.9.8, node-20.19.2 (unsupported)`, or
    `none` / `none (disabled)`. yt-dlp marks a runtime below its minimum "(unsupported)"
    and one it could not probe "(unknown)". The challenge solver is the `yt_dlp_ejs`
    module, which yt-dlp lists under "Optional libraries" whenever it can import it."""
    listed = libs = None
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("[debug] JS runtimes:"):
            val = line.split(":", 1)[1].strip()
            listed = [] if val.startswith("none") else [v.strip() for v in val.split(",") if v.strip()]
        elif line.startswith("[debug] Optional libraries:"):
            libs = line.split(":", 1)[1]
    if listed is None:
        return None
    usable = [v for v in listed if not v.endswith(("(unsupported)", "(unknown)"))]
    return usable, listed, bool(libs) and "yt_dlp_ejs" in libs


def runtime_warnings(report) -> list:
    """parse_debug_header() result -> warning lines; empty when YouTube support is whole."""
    if report is None:
        return ["warning: yt-dlp printed no JavaScript-runtime report, so it predates the "
                "2025.11 change that made a runtime necessary for YouTube. " + SETUP_FIX]
    usable, listed, has_ejs = report
    out = []
    if not usable:
        out.append(f"warning: yt-dlp sees no usable JavaScript runtime (found: "
                   f"{', '.join(listed) or 'none'}), so YouTube's challenges go unsolved and "
                   "formats can go missing. " + SETUP_FIX)
    if not has_ejs:
        out.append("warning: this yt-dlp lacks the yt-dlp-ejs challenge solver (distribution "
                   "packages usually do), so a runtime alone is not enough unless your yt-dlp "
                   "config sets --remote-components. " + SETUP_FIX)
    return out


STALE_DAYS = 30
VERSION_LINE = re.compile(r"^\[debug\] yt-dlp version (?:\S+@)?(\d{4})\.(\d{2})\.(\d{2})", re.M)


def version_date(text: str):
    """The build date in yt-dlp's `-v` header (`nightly@2026.12.06.003813`,
    `stable@2025.10.22`, or a bare `2023.03.04` from older builds), or None."""
    m = VERSION_LINE.search(text)
    if not m:
        return None
    try:
        return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def age_warnings(built, today, limit: int = STALE_DAYS) -> list:
    """A build older than `limit` days -> one warning line. YouTube changes its player
    often, and a stale solver fails while yt-dlp still lists it as present."""
    if built is None or (today - built).days <= limit:
        return []
    return [f"warning: this yt-dlp was built {built.isoformat()}, {(today - built).days} days "
            "ago. YouTube changes its player often, and a stale challenge solver fails while "
            "yt-dlp still lists it as present, so formats and captions can go missing. "
            "Upgrade before blaming the video. " + SETUP_FIX]


def check_runtime() -> None:
    """Ask yt-dlp itself, offline: `-v` with no URL prints its header and exits 2. A
    runtime on PATH proves neither that yt-dlp accepts its version nor that the solver
    is installed, so PATH is not consulted. Degrades loudly, never blocks: captions
    often still arrive on the degraded path."""
    try:
        r = subprocess.run(["yt-dlp", "-v"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return
    header = r.stderr + "\n" + r.stdout
    warnings = runtime_warnings(parse_debug_header(header))
    warnings += age_warnings(version_date(header), dt.date.today())
    for w in warnings:
        print(w, file=sys.stderr)
    if warnings:
        print("Continuing on the degraded path.", file=sys.stderr)


# The host's refusals (yt-dlp words them "HTTP Error 429: Too Many Requests", "HTTP Error
# 403", "Sign in to confirm you're not a bot", "... no impersonate target is available"),
# and yt-dlp's own line when the video has no captions in the requested language.
REFUSAL = re.compile(r"HTTP Error (?:429|403)|Too Many Requests|impersonat|"
                     r"confirm you.re not a bot", re.I)
NO_CAPTIONS = re.compile(r"There are no subtitles for the requested languages", re.I)
PANEL_STEP = ("ask the user to open the video in a browser, show its transcript (under the "
              "description: \"...more\", then \"Show transcript\"), copy the whole panel and "
              "paste it into a file, then run: python3 tools/recipes/yt-transcript.py --panel <file>")


def classify_failure(said: str) -> str:
    """yt-dlp's output after no subtitle file arrived -> "refused", "none" or "unknown".
    A refusal wins over an absence: a refused request never saw the caption list."""
    if REFUSAL.search(said):
        return "refused"
    if NO_CAPTIONS.search(said):
        return "none"
    return "unknown"


def failure_message(kind: str, lang: str, said: str) -> str:
    tail = said.strip()[-500:]
    head = f"error: no subtitles retrieved for lang '{lang}'.\nyt-dlp said: {tail}\n"
    if kind == "refused":
        return head + ("YouTube refused the request, so the captions may well exist: this is not "
                       "the no-captions case. A refusal means stop (the mozak-web-acquisition-ladder "
                       "page: the host's answers are the gate): honour any Retry-After, never retry "
                       "from another machine, and browser impersonation (rung T3) is never automatic. "
                       "No yt-dlp flag helps (client, language and sleep variants were tried); one "
                       "plain retry of the same command after about ten minutes has worked once and "
                       "failed once. The reliable step is rung T6, the human: " + PANEL_STEP + ". "
                       "Whisper is only for videos with no captions at all.")
    if kind == "none":
        return head + ("The video has no captions in that language. Transcribe its audio with "
                       "Whisper: tools/recipes/whisper-transcript.py (its docstring shows the "
                       "yt-dlp and ffmpeg steps).")
    return head + ("The cause is unclear. If the video page offers a transcript, the captions "
                   "exist: " + PANEL_STEP + ". If it offers none, transcribe the audio with "
                   "Whisper: tools/recipes/whisper-transcript.py.")


def fetch_sub(url: str, lang: str):
    """Fetch subtitles into a temp dir, preferring json3, and the video's title in the same
    call. Returns (subtitle path, title or None); the temp dir is left for the OS to clear."""
    cfg, _prov = _policy.load(ROOT)
    refusal = _policy.gate(cfg)
    if refusal:
        print(refusal, file=sys.stderr)
        sys.exit(2)
    if shutil.which("yt-dlp") is None:
        sys.exit("error: yt-dlp not found. " + SETUP_FIX + " Or pass an existing "
                 "subtitle file via --sub. (Tool policy: degrade loudly.)")
    jar_path, jar_status = _policy.cookies_path(cfg, ROOT)
    if jar_path or "present" in jar_status:
        print(f"note: {jar_status}" + (" — passed to yt-dlp." if jar_path else "."), file=sys.stderr)
    check_runtime()
    td = Path(tempfile.mkdtemp(prefix="yt-transcript-"))
    cmd = ["yt-dlp", "--skip-download", "--write-subs", "--write-auto-subs",
           "--sub-langs", lang, "--sub-format", "json3/srv3/vtt",
           "--print-to-file", "%(title)s", str(td / "title.txt"),
           "-o", str(td / "sub")]
    if jar_path:
        cmd += ["--cookies", str(jar_path)]
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    title_file = td / "title.txt"
    title = title_file.read_text(encoding="utf-8").strip() if title_file.exists() else None
    for pat in ("*.json3", "*.srv3", "*.vtt"):
        hits = sorted(td.glob(pat))
        if hits:
            return hits[0], title or None
    said = r.stderr + "\n" + r.stdout
    sys.exit(failure_message(classify_failure(said), lang, said))


# ---------------------------------------------------------------- does it match the video?

STOP = frozenset("the and for you your how why what this that with can does not are was were "
                 "has have had from into about out who will just get all any our its their them "
                 "they one new more most best very".split())
WORD = re.compile(r"[^\W\d_]{3,}")


def _stems(text: str) -> set:
    """Content words cut to five letters, so "posture" meets "postures" and "minute" meets
    "minutes"; letters of any script count, digits and short words do not."""
    return {w[:5] for w in WORD.findall(text.lower()) if w not in STOP}


def overlap_warning(transcript: str, title: str):
    """A warning line when the transcript shares fewer than two of the title's content
    words, else None. A title with fewer than two content words is not checked."""
    words = _stems(title or "")
    if len(words) < 2:
        return None
    shared = words & _stems(transcript)
    if len(shared) >= 2:
        return None
    return (f"warning: the transcript shares {len(shared)} of the title's {len(words)} content "
            f"words (title: {title!r}). A caption track can come back corrupt or "
            "machine-translated from a misidentified language with exit 0, so read its opening "
            "lines before capturing it. If the title and the captions are in different "
            "languages, or the title says little about the content, this is a false alarm.")


# ---------------------------------------------------------------- the transcript panel
#
# Copying YouTube's transcript panel yields one line per caption: the timestamp, then the
# spoken form of the same time (an accessibility label), then the text, run together:
#     1:031 minute, 3 secondsA3B is the active parameter count...
# with "Chapter N: Title" lines between them. Some copies split stamp, label and text over
# separate lines instead; both layouts parse. Hour stamps follow the same pattern, though no
# hour-long paste has been seen yet.

STAMP = r"\d+(?::\d\d){1,2}"
SPOKEN = (r"\d+ hours?(?:, \d+ minutes?)?(?:, \d+ seconds?)?"
          r"|\d+ minutes?(?:, \d+ seconds?)?|\d+ seconds?")
PANEL_LINE = re.compile(rf"^({STAMP})({SPOKEN})?(.*)$")
SPOKEN_ONLY = re.compile(rf"^(?:{SPOKEN})$")
CHAPTER = re.compile(r"^Chapter \d+: (.+)$")
SENTENCE_END = re.compile(r"[.!?\u2026][\"'\u201d\u2019)\]]*$")
INNER_END = re.compile(r"[.!?\u2026][\"'\u201d\u2019)\]]*(?=\s)")
UNIT = {"hour": 3600, "minute": 60, "second": 1}


def _stamp_seconds(stamp: str) -> int:
    total = 0
    for part in stamp.split(":"):
        total = total * 60 + int(part)
    return total


def _spoken_seconds(spoken: str) -> int:
    return sum(int(n) * UNIT[u] for n, u in re.findall(r"(\d+) (hour|minute|second)", spoken))


def fmt_stamp(t: int) -> str:
    h, rest = divmod(int(t), 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def parse_panel(text: str):
    """Pasted panel -> ([{"t": seconds, "text": str, "chapter": title or None}], notes).
    Lines before the first timestamp (panel chrome) are dropped and counted; a spoken label
    that disagrees with its stamp is counted, since it means the split went wrong."""
    segs, chapter = [], None
    notes = {"skipped": 0, "mismatched": 0}
    for raw in text.splitlines():
        line = " ".join(raw.split())
        if not line:
            continue
        m = CHAPTER.match(line)
        if m:
            chapter = m.group(1).strip()
            continue
        m = PANEL_LINE.match(line)
        if m:
            t = _stamp_seconds(m.group(1))
            if m.group(2) and _spoken_seconds(m.group(2)) != t:
                notes["mismatched"] += 1
            segs.append({"t": t, "text": m.group(3).strip(), "chapter": chapter})
            chapter = None
            continue
        if not segs:
            notes["skipped"] += 1
            continue
        if not segs[-1]["text"] and SPOKEN_ONLY.match(line):
            continue                       # the label on its own line, in the split layout
        segs[-1]["text"] = (segs[-1]["text"] + " " + line).strip()
    return segs, notes


def render_panel(segs, target: int = 45, cap: int = 90) -> str:
    """Segments -> Markdown: `### [m:ss] Chapter` headings, and paragraphs that open with
    their `[m:ss]` locator. A paragraph closes at the first sentence end once it spans
    `target` seconds, inside a caption line if need be (captions break mid-sentence, so a
    line rarely ends one), and at `cap` seconds regardless, since auto captions often carry
    no punctuation. A paragraph that starts mid-line takes that line's stamp."""
    blocks, para, start = [], [], 0

    def close():
        if para:
            blocks.append(f"[{fmt_stamp(start)}] " + " ".join(para))
            para.clear()

    for seg in segs:
        if seg["chapter"] is not None:
            close()
            blocks.append(f"### [{fmt_stamp(seg['t'])}] {seg['chapter']}")
        text = seg["text"]
        if not text:
            continue
        if not para:
            start = seg["t"]
        span = seg["t"] - start
        if span >= target:
            m = INNER_END.search(text)
            if m:
                para.append(text[:m.end()])
                close()
                text, start, span = text[m.end():].strip(), seg["t"], 0
                if not text:
                    continue
        para.append(text)
        if (span >= target and SENTENCE_END.search(text)) or span >= cap:
            close()
    close()
    return "\n\n".join(blocks)


def clean_panel(text: str) -> str:
    segs, notes = parse_panel(text)
    if not segs:
        sys.exit("error: no timestamped lines found. Is this a copy of the video's transcript "
                 "panel (lines that start like 1:03)?")
    if notes["skipped"]:
        print(f"note: dropped {notes['skipped']} line(s) before the first timestamp "
              "(panel chrome).", file=sys.stderr)
    if notes["mismatched"]:
        print(f"warning: {notes['mismatched']} line(s) where the spoken time disagrees with the "
              "stamp; check those splits by eye.", file=sys.stderr)
    print("note: captions misspell names and terms; correct them against the video's "
          "description before capturing.", file=sys.stderr)
    return render_panel(segs)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", nargs="?", help="YouTube URL (omit when using --sub or --panel)")
    ap.add_argument("--sub", type=Path,
                    help="clean an existing .json3/.srv3/.vtt file instead of fetching")
    ap.add_argument("--vtt", type=Path, help=argparse.SUPPRESS)   # pre-json3 alias
    ap.add_argument("--panel", metavar="FILE",
                    help="clean a pasted transcript panel (a file, or - for stdin) instead of "
                         "fetching; for when YouTube refused the caption request")
    ap.add_argument("--lang", default="en", help="subtitle language (default: en)")
    ap.add_argument("--keep-timestamps", action="store_true",
                    help="prefix lines with [mm:ss] cue starts")
    ap.add_argument("--title", help="the video's title, to check the transcript against it "
                                    "(URL mode reads it from yt-dlp)")
    args = ap.parse_args()
    sub = args.sub or args.vtt
    if sum(bool(x) for x in (args.url, sub, args.panel)) != 1:
        ap.error("give exactly one of: a URL, --sub FILE, --panel FILE")
    title = args.title
    if args.panel:
        text = (sys.stdin.read() if args.panel == "-"
                else Path(args.panel).read_text(encoding="utf-8"))
        out = clean_panel(text)
    else:
        if sub:
            path = sub
        else:
            path, fetched = fetch_sub(args.url, args.lang)
            title = title or fetched
        out = clean_sub(path, keep_timestamps=args.keep_timestamps)
    warning = overlap_warning(out, title)
    if warning:
        print(warning, file=sys.stderr)
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
