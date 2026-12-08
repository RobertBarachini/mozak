---
title: Ingestion toolchain — tool policy and raw/ drain recipes
aliases: [ingestion-toolchain]
type: note
domain: [meta]
tags: [workflow, tooling]
created: 2026-07-07
updated: 2026-12-07
status: growing
---

# Ingestion toolchain — tool policy and raw/ drain recipes

Operational knowledge for the gather/capture steps of [[mozak-research-flow]]: what to
reach for when draining `raw/`, and how to behave when a tool is missing. Agents
already know these tools — this note encodes the house policy and the nudge, so
sessions behave consistently instead of each rediscovering an approach.

## Tool policy (MUST)

1. **Probe before use** — `command -v <tool>` (or `<tool> --version`). Never assume. A probe
   describes the shell the session runs in, which may not be the user's machine — environment
   facts come from `.personal-shared/` (its AGENTS layout row), not from probing.
2. **Missing tool: user-level first, sudo only for system plumbing, degrade loudly — never
   silently.** Prefer an install that needs no sudo when a clean one exists: `uv tool` for
   Python-distributed tools (`yt-dlp` with its runtime), a vendor's release binary into
   `~/.local/bin` (`pandoc`), `uv run` for recipe dependencies. It behaves the same on every
   distribution, touches nothing system-wide, is easy for an inexperienced user to undo, and
   keeps fast-moving tools current where a stable distribution freezes them for years (exact
   lines: SETUP §6, Ingestion toolchain). Sudo is right for the plumbing distributions maintain well — codecs and
   native libraries (`ffmpeg`, `poppler`, `tesseract`). Then give the exact command **for the
   user's distribution**, read from `.personal-shared/` per rule 1 or asked, never inferred from
   the shell (repology.org has every distribution's package names), and wait for the human to
   run it: the agent never holds the password. If nothing gets installed, tell the human what is
   missing and what it was needed for, and take a degraded path only if one exists — stating so
   in the capture and journal. Never fake or skip a result quietly.
3. **Run fetches locally** — YouTube and friends block cloud/datacenter IPs.
4. **Never modify raw originals in place** — conversions produce new files; the
   raw item is removed only after its capture is complete (per [[mozak-research-flow]]).
5. **Fetch politely, escalate deliberately.** Getting bytes off a host you don't control
   is its own discipline with its own budget — start at the cheapest rung, escalate only
   on a recorded failure, treat the host's answers as answers, and record which rung produced
   the capture.
   The rungs, the budget and the legal line live in [[mozak-web-acquisition-ladder]]; this page
   picks up once a file exists.

## Roster — when to reach for what

| Tool | Use for |
|---|---|
| `yt-dlp` | Transcripts without the video (`--skip-download --write-subs --write-auto-subs --sub-format json3`; **prefer `json3` — YouTube's native timed-text JSON has none of VTT's rolling duplicates**); audio for Whisper (`-x --audio-format wav`); metadata (`--dump-json`); a search before any fetch (`yt-dlp "ytsearch6:<query>" --flat-playlist --print "%(id)s | %(channel)s | %(title)s | %(duration_string)s"` lists each hit's id, channel, title and length, so shorts, two-hour podcasts and re-upload channels drop out before a transcript is spent). **Install it with `uv`, never from the distribution** (SETUP §6, Ingestion toolchain): YouTube also needs a JavaScript runtime and the `yt-dlp-ejs` solver, and missing either degrades quietly; the reasoning is in *`yt-dlp` and its JavaScript runtime* below. `yt-transcript.py` checks both from yt-dlp's own `-v` header, and passes `.personal-shared/cookies.txt` through when present and `advanced_acquisition` is set — for age-restricted or members-only content; public captions need no cookies, and a daily-profile export risks the Google account |
| `ffmpeg` / `ffprobe` | Inspect (`ffprobe -v error -show_format -show_streams`) and convert media — e.g. downmix to 16 kHz mono WAV before Whisper |
| `whisper` | ASR when **no captions exist**: `uv run tools/recipes/whisper-transcript.py` on a 16 kHz mono WAV from ffmpeg (faster-whisper, `small.en`, int8 on the CPU, silence skipped). Captions the host *refused* are not this case: see *Video/audio* under the drain recipes |
| `pdftotext` (poppler) | PDF → text (`-layout` preserves columns); scanned PDFs need OCR (`tesseract`) instead |
| `pandoc` | docx / epub / html → clean Markdown for captures. Use `-t gfm --wrap=none --extract-media=assets/<slug>`: the default hard-wrap turns every later one-word edit into a whole-paragraph diff, and plain `-t markdown` emits fenced-div syntax that renders as literal noise in Obsidian. **Distro packages lag 1–3 years — install the release tarball's binary into `~/.local/bin`** (SETUP §6, Ingestion toolchain; no sudo) |
| `file`, `iconv` | Identify unknown raw items; fix text encodings (Windows-125x exports and similar) |
| `jq`, `unzip` / `tar` | Explore JSON dumps; unpack archives (then recurse the drain over the contents) |
| `curl` / `wget` | One-off fetches and probing. For anything that should leave provenance, prefer the recipe below |
| `tools/recipes/web-fetch.py` | URL → extracted markdown + a provenance record, recording robots and honouring the fetch budget; `--probe` reports a host's official access paths instead of fetching. Rungs T0–T2, stdlib, no installs ([[mozak-web-acquisition-ladder]]) |
| `tools/recipes/scholar-lookup.py` | DOI / arXiv id / PubMed id / title → capture-ready frontmatter + the open-access copy, from Crossref, OpenAlex, arXiv, Europe PMC (and Unpaywall if you set a contact). `--search` takes Europe PMC's fielded queries when no search engine is at hand, and `--fulltext` adds an open-access article as Markdown. Rung T0 for papers: registries, never the publisher's page |
| `tools/recipes/web-worklist.py` | Multi-page work without a crawler: `add <url> --why`, `show`, `run --yes` — the agent's chosen references become targeted pulls, capped by the budget, each row carrying its reason |
| `tools/recipes/web-har-harvest.py` | A HAR you exported (`raw/`) → document responses into the store, credentials discarded by construction. Rung T6; consent only |
| `tools/recipes/web-impersonate.py` | `uv run`; rung T3 — a browser's TLS handshake for a fingerprinting WAF. `advanced_acquisition` only |
| `tools/recipes/web-render.py` | `uv run`; rung T4/T5 — a disposable, repo-scoped Chromium: fresh profile per run, seeded only from your cookie jar, third parties blocked, redacted HAR. `--install` once. `advanced_acquisition` only |
| `tools/recipes/policy.py` | Prints the effective acquisition policy (shipped defaults + `.personal-shared/` overrides) and the provenance string stamped into every fetch |

### `yt-dlp` and its JavaScript runtime (verified 2026-11-07)

Since `yt-dlp` 2025.11, YouTube support takes three pieces: `yt-dlp` itself, a JavaScript
runtime to run YouTube's player challenges, and the `yt-dlp-ejs` scripts that solve them
([[2026-11-07-yt-dlp-javascript-runtime-research]]). Missing either of the last two does not
fail: `yt-dlp` falls back to YouTube clients that pose no challenge and says so in a single
warning line, so formats go missing quietly, for as long as YouTube keeps those clients alive.
That is why SETUP §6 (Ingestion toolchain) installs it the way it does:

- **Not from the distribution.** As of 2026-11 only Arch packages the solver; Debian, Ubuntu,
  Fedora and openSUSE do not. Distribution `yt-dlp` trails YouTube by months, and distribution
  Node is often below `yt-dlp`'s minimum of 22 (Ubuntu 24.04 ships 18, Debian 13 ships 20).
  `pip` cannot install system-wide on current Debian-family systems at all (PEP 668). Stable
  distributions freeze versions at release by design; that suits system libraries and fails a
  tool chasing a site that changes weekly.
- **One `uv` line brings all three, without sudo.** `uv tool install --pre
  "yt-dlp[default,deno]"`: the `default` group carries `yt-dlp-ejs`, the `deno` extra carries
  Deno as a Python wheel, and `--pre` takes the nightly build, which `yt-dlp` names "the
  recommended channel for regular users". `--with-executables-from deno` also puts `deno` on
  PATH; `yt-dlp` finds it inside its own environment either way.
- **Deno, not Bun.** Deno is `yt-dlp`'s recommended runtime and the only one on by default, and
  `yt-dlp` runs the solver in it with network imports, prompts, config files and npm all
  disabled. Node 22+ works once enabled (`--js-runtimes node`); QuickJS works but can take
  minutes. Bun is deprecated in `yt-dlp` and unsupported after 1.3.14, the last release before
  Bun's rewrite from Zig to Rust; `yt-dlp` cites that rewrite and Bun's lack of sandboxing
  options.
- **Check it by asking `yt-dlp`, not PATH.** `yt-dlp -v` with no URL prints, offline, the
  runtimes it accepts (marking any below its minimum "unsupported") and whether `yt_dlp_ejs`
  imports. A runtime on PATH proves neither: a distribution `yt-dlp` with Deno on PATH still has
  no solver. `yt-transcript.py` reads that header and warns.
- **Present is not current (observed 2026-12-06).** A stale solver fails rather than going
  missing, so that check passes: with the 2026.11.04 nightly and `yt-dlp-ejs` 0.8.0, every
  n-challenge failed under Deno (`a.addOnDisposeCallback is not a function`) while the header
  listed both runtime and solver, and `uv tool upgrade yt-dlp` (the 2026.12.06 nightly,
  `yt-dlp-ejs` 0.9.0) cured it. `yt-dlp`'s version is its build date, so `yt-transcript.py`
  also warns when the build is more than 30 days old.

## Executable recipes (`tools/recipes/`)

Known-good typed transformations ("input A of type Y → output B of type X") live
as runnable scripts with contract headers — catalog via
`grep -rA4 "^# recipe:" tools/recipes/`. **Check there before hand-rolling; on the
second hand-roll of the same transformation, promote it to a recipe** (rule of
two) and upstream it so every instance pulls it. Instance-private ones go in
`tools/recipes/local/`. Seed recipe: `yt-transcript.py`; what it takes and returns is its
contract header (`head -6 tools/recipes/yt-transcript.py`), not restated here.

## raw/ drain recipes

- **Unknown item** → `file <item>` first, then the matching recipe below.
- **Video/audio** → with a source URL, captions first: `yt-transcript.py <url>`.
  **A refusal is not an absence.** When the host answers 429 or 403, asks for a bot check, or
  `yt-dlp` wants browser impersonation, the captions still exist and the host has said no, so
  the stop rule of [[mozak-web-acquisition-ladder]] applies (no retry from elsewhere, no T3).
  No `yt-dlp` flag helps, and one plain retry after about ten minutes has worked once and failed
  once, so the reliable next step is the ladder's lightest T6: ask the user to copy the video page's transcript panel into
  a file in `raw/`, and clean it with `yt-transcript.py --panel <file>`. Whisper comes after
  that, for media with no captions at all or no URL: ffmpeg → 16 kHz mono WAV →
  `whisper-transcript.py`. The recipe's failure message says which case `yt-dlp`'s output
  points to. VTT auto-caption repeats are collapsed by the recipe. A transcript that arrives
  can still be fiction (a corrupt or mistranslated track, exit 0), so the recipe warns when it
  shares almost no content words with the video's title: read its opening lines before
  capturing it.
- **PDF** → `pdftotext -layout`; scans → tesseract. Text goes into the `sources/`
  capture; keep the PDF itself in `assets/` only if its fidelity matters.
- **A live URL** → don't hand-roll it: `python3 tools/recipes/web-fetch.py <url>` (rung
  T0–T2 — checks official access paths first, records robots, caches, records provenance).
  Escalate rungs only per [[mozak-web-acquisition-ladder]].
- **Saved HTML / office docs** → pandoc to Markdown with the flags in the roster; strip
  navigation boilerplate. A saved page keeps its own chrome, so extraction still applies.
- **Archives** → unpack inside `raw/`, recurse per extracted item.
- **Images / screenshots** → move to `assets/`; describe the content in the
  capture (agents can read images directly while capturing).
- **Structured data (JSON/CSV/db)** → summarize the shape (`jq`, `head`), capture
  the relevant extract rather than the whole dump; the original goes to `assets/`
  only when full fidelity matters.

## Sources

- [[2026-07-06-founding-research]] — verified the yt-dlp subtitle behaviors, the
  Whisper fallback pattern, and the cloud-IP blocking behind the run-locally
  rule. Recipes and the missing-tool policy come from operational practice.
- [[2026-09-09-web-acquisition-research]] — the `json3` subtitle finding, the 2026
  JavaScript-runtime requirement in `yt-dlp`, the pandoc flag set, and the two gaps this
  page's roster had drifted into (a named tool that was not installed, and a silent
  degradation nobody had probed for).
- Practice in an instance, 2026-08-29: a 429 on one video's captions, reported as "no captions"
  though seven caption formats existed; client, language and sleep flags did not help, and a
  plain retry ten minutes later did. Then 2026-12-06: the caption endpoint answered 429 four
  times from an agent VM (`yt-dlp` and `yt-transcript.py`, before and after an upgrade, the
  last retry five minutes on) while the video had captions; the owner's paste of the transcript panel produced the capture; the stale-solver
  failure and its cure; and a Whisper fallback hand-rolled for the second time, which the rule
  of two turned into `whisper-transcript.py`.
- [[2026-11-07-yt-dlp-javascript-runtime-research]] — the three pieces `yt-dlp` needs and
  why `uv` is the install path, the runtime choice (Deno; Node 22+; Bun deprecated), the
  offline `-v` check the recipe now uses, distribution package versions, and the user-level
  first install policy in rule 2.
