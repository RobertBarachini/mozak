# Changelog

Development history of the **template system itself** — the MUST rules, the frontmatter
schema, `tools/`, `templates/`, and root config (`.gitignore` and the rest of the
machinery). This repo's *own* work — ingesting sources, distilling notes, maintenance
such as syncs — is not logged here; that lives in `journals/`. The routing rule has one
home: AGENTS rule 7.

**Template-owned** (see [SYNC.md](SYNC.md)): the template authors this file; instances
receive its entries on `git merge template/main` and never write to it, so it always
fast-forwards cleanly. An instance's generalizable system change is upstreamed (and
returns here via the pull), not logged locally; an instance records *performing* a sync
in its own journal.

Newest first, within a date too: an entry added later goes above the earlier ones under
its date. The guided tour's *What's new* relies on that order (TOUR.md).

## 2026-12-09 (later)

- **The tour's *What's new* no longer misses an entry added later on the same date.** Progress
  recorded only the newest CHANGELOG date, and *What's new* read the entries dated after it, so
  an entry added under that date after a tour went unseen: one instance's tour recorded
  2026-12-08, and three more entries landed under that date the same day. Progress now records
  the newest entry, by its date heading and the bold words it opens with, and *What's new*
  reads every entry above it. That works because the CHANGELOG runs newest first within a date
  too, which its header now says. A progress file that names no entry, or whose entry is gone,
  falls back to the later date headings.
- **"What people ask it" retold from one instance's first five months.** The openers came from
  its first ten weeks. Ten new ones replace five, chosen for what a chat window alone does not
  do: an article checked against the research behind it, a new model tested on real pages or
  re-checked once fixes land, an agent shown not to leak, a regulator's filings read instead of
  rumours, and a pack a relative can follow alone. Eight of the original thirteen stay. One is
  reworded to show its depth: the side-business opener now asks for the employment contract to
  be read against the law and the courts, the steps before registering, and a way to track
  leads, where it read like a question one reply could answer. The list runs strongest first,
  by stakes and depth: the visible five are money, an agent kept private, a contract read for
  what holds, health, and a question that comes back, and thirteen more are collapsed, the side
  business first. They are generalised as before, to topics rather than particulars, so nothing
  names a place, a product, a party or a person. The openers test passes unchanged.

## 2026-12-09

*Released as `v1.2.0`. Pulling from v1.1.0 needs nothing beyond the usual ritual: no shipped page
has been renamed since, so `migrate` finds nothing, and `check` is the step that matters. Its
output may grow in two ways. It lists the syntax AGENTS rule 3 bans wherever an instance's own
notes use it, as advice to reword at its own pace (2026-11-14 below), and it reads
`.personal-shared/follow-ups.md` once that file exists (2026-12-04 and 2026-12-05). The hook that
raises a follow-up during a conversation is opt-in, with its settings in SETUP §2 (Smoke test).*

## 2026-12-08

- **The README's images come from a spec, and its walkthrough follows the demo.**
  `.github/screenshots.toml` takes four views of `.github/demo/` (the hero, the briefing, the
  drawer, a struck claim), each in light and dark, with one command, and the README shows the
  one that matches the reader's GitHub theme. The three hand-taken images they replace are
  removed. The walkthrough, written in 2026-07 around a private instance's investing run, now
  follows the demo, whose files ship with the template, so a reader can open what the images
  show; the financial-advice disclaimer goes with it. Highlights gain follow-ups, Orientation
  points at the demo, and a tip after the hand-off says to just ask the agent. Two small
  layout fixes the shots exposed: an annotation card scrolled into view clears the drawer's
  sticky search box, and report headings keep a margin when scrolled to. The ROADMAP row for
  the README refresh leaves, landed.
- **The annotation overlay redrawn, a report template, and a demo to show both.** The README's
  images are to be retaken from a spec, and they were worth retaking only once the pages in
  them looked finished.
  - **Overlay:** one palette for light and dark, a slimmer top bar with a pill count, cards
    that label each turn "You" or "Agent", and a softer highlight. In dark mode the greys
    lean slightly violet and highlights turn indigo: side-by-side renders showed that neutral
    greys beside the violet accent read green, and yellow over near-black reads olive. Status
    chips and claim pills sit on grey, with only their text coloured. A theme picker, so a
    reader could choose another palette, was weighed and deferred to ROADMAP.md. The note viewer sets text
    at a reading width in pixels, so the heading lines up with the body; a width in `ch` is
    relative to each element's font size and left the larger heading out of line.
  - **Note viewer fixes:** a bullet wrapped over several source lines reads as one item, in
    notes and in answers, and `~~struck~~` text renders struck, as rule 8 keeps a superseded
    claim.
  - **`templates/report.html`:** a self-contained briefing template (eyebrow, headline, dek,
    an as-of chip, a bottom-line box, numbered sections, cited claims with holds, contested
    or refuted pills, a table, sources, print styles), readable in light and dark. A report
    link carrying `data-note="<stem>"` now opens that note beside the report in the overlay,
    as wikilinks in answers already did. `AGENTS.md`'s `templates/` row says the folder
    serves renders too; the house-style page describes the template.
  - **Screenshot spec key `root`:** the folder `annotate.py` treats as the repo, so a shot can
    serve a page from a smaller tree than the whole repo. It needs `serve`, and stays inside
    the repo and out of `.private/`.
  - **`.github/demo/`:** a small repo on whether a four-day week raises output: 9 captures, 6
    notes and a hub, a briefing, and three answered annotation threads. It was researched in a
    throwaway instance born from this template, through the consent-gated web acquisition,
    then copied here. Its claims are dated 2026-12. `graph.py` reads only the top-level
    folders, so the demo stays out of every graph, and `graph.py --root .github/demo check`
    checks its own links.
  - **Tests:** the spec tests cover `root` (valid, without `serve`, under `.private/`).
- **A screenshot recipe, `tools/recipes/screenshot.py`, so images are retaken rather than
  hand-made.** The README's screenshots were taken by hand in 2026-07, and nothing recorded the
  window, the open drawer or the scroll position behind them. A TOML spec now holds each shot:
  the page (a file in the repo, served through `annotate.py` when the drawer should show, or a
  page already served on this machine), the steps that put it in its state (click, hover, wait,
  scroll, fill, press, also inside an iframe), the viewport, the pixel ratio, and light, dark or
  both. One command retakes them all.
  - **Nothing leaves the machine while a shot is taken.** Requests to other hosts are blocked
    and listed, and the browser resolves no host but this one, IP addresses included. The
    first live run showed that the resolver rule maps 127.0.0.1 too, so each loopback form is
    excluded by name. Because it only reads local pages, the recipe is not web acquisition and
    needs no consent step.
  - **The outbound gate's checks, reused rather than copied.** The page text (every frame, and
    form fields) meets `pack.py`'s personal-values index and grading: a value graded an error
    stops the shot, and `--allow` takes the pack gate's `.allow` format. Each image is stripped
    of metadata with `pack.py`'s code, then checked. A refused shot leaves the old image in
    place. Pixels stay a person's to check, as for packs.
  - **Chromium:** `$MOZAK_CHROMIUM`, then Playwright's own build, then the newest Chromium in
    Playwright's cache. On the author's machine uv resolved a newer Playwright than the cached
    Chromium, and the cached one drives fine. Output goes to `.github/` in the template and
    `assets/` in an instance, never into `.private/` or the graph's folders.
  - **Tests:** 8 offline tests cover the spec (every error reported in one pass), the
    local-only rule, the personal-values check, the cache lookup, `--list` and the output
    folder, and the annotate server's start and stop. Each guard was seen failing on a
    deliberately broken copy. A live run took light, dark, drawer and clipped shots of a real
    render, and refused one that showed a value from the personal zone.
  - **Docs:** FEATURES has a row for it and the tour a prompt. Its ROADMAP row leaves, since it
    has landed. The README content refresh it gated can start once the pages its images show
    are redesigned.

- **A guided tour, `TOUR.md`.** Someone new to the repo does not know what to ask, and
  FEATURES' full table is too much at once. The tour is the agent's script for showing the
  repo one level at a time: one sentence, the map of six areas, one area with prompts to try,
  and the rule behind a feature on request.
  - **The areas are FEATURES' sections.** Each has a one-sentence summary, two to four
    prompts, and something to look at among the template's own pages and tools. Each
    prompt's *Shows* line names the FEATURES rows it demonstrates, so one realistic prompt
    shows several features. The author chose this over a prompt column on every FEATURES
    row, which would have put 37 prompts in front of a newcomer.
  - **Prompts are real requests,** run under every rule. When the user only wants to see what
    would happen, the agent describes it instead. In a checkout with no `template` remote (the
    template itself, or a clone not yet set up, the same test bootstrap uses) it always
    describes and never runs, so the tour never writes notes into the template.
  - **Progress** lives in `.personal-shared/tour.md`, so a later tour resumes where the last
    stopped. **What's new** reads the CHANGELOG entries after the last date shown and tells
    the user only what changes for them. SYNC's pull ritual now ends by offering it.
  - **The rule that keeps it whole** sits in TOUR's header: every FEATURES row appears in some
    *Shows* line. `tools/tests/test_tour.py` checks that, and also that the areas match
    FEATURES' sections in order, that each area has a prompt and something to see, and that
    every link resolves, with SETUP named rather than numbered. It was seen failing on a
    dropped name and on a misspelt one. FEATURES' entry rule points at it.
  - **Entry points:** bootstrap's "Ready" message and the README hand-off block now say "ask it
    for the tour, or to research something". The README's orientation table has a row for it,
    and FEATURES has the tour's own row.
  - **Ownership and layout:** SYNC's template-owned row and the AGENTS root-docs row name
    `TOUR.md`. The ownership guard reads it from SYNC with no code change.
  - **Still deferred in ROADMAP:** examples from the user's own graph, until this version has
    been tried in a real first session (the author's call). The tour's own ROADMAP row leaves,
    since it has landed.
  - **Sweep** for lists of root docs: the same places as for FEATURES. AGENTS, SYNC and the
    README are updated, and CONTRIBUTING points through FEATURES' header, so it needs no change.

## 2026-12-07

- **Retrieval: a transcript is checked against its video, and Europe PMC joins
  `scholar-lookup`.** This is the rest of an instance's 2026-08-29 proposal, written during a
  research run that pulled 13 transcripts and many papers. Its fix for the 429 misreport
  landed earlier today (the caption-refusal entry below).
  - **`yt-transcript.py`** reads the video's title in the same yt-dlp call (`--print-to-file`)
    and warns, never exits, when the transcript shares fewer than two of the title's content
    words. The case behind it: an English video about posture came back as unrelated word
    salad, with exit 0. Words are cut to five letters so plurals match, and any script counts.
    `--title` gives `--sub` and `--panel` the same check.
  - **`scholar-lookup.py`** takes `pmid:<n>` and PMCIDs, and asks Europe PMC about every DOI
    for its PMID, its PMCID and an open copy agents can reach. When OpenAlex's metered title
    search gives nothing, it tries Europe PMC. `--search` lists candidates for a fielded query,
    and `--fulltext` turns an open-access article's JATS XML into Markdown: sections as
    headings, captions kept, empty sections dropped, references counted. Europe PMC needs no
    key and no e-mail, so no contact is sent. It is folded into the existing paper recipe
    rather than shipped as the proposal's separate `epmc-lookup.py`, so papers keep one recipe.
  - **The search tip:** the toolchain page's yt-dlp row has a `ytsearch` line that lists each
    hit's id, channel, title and length before any transcript is fetched.
  - **Docs:** the toolchain page's scholar-lookup row and video drain recipe, the ladder's T0
    line, and FEATURES' toolchain row, which now names papers.
  - **Tested:** 9 new offline tests, with fixtures cut down from live answers. Live on
    2026-12-07: a PMID lookup with full text (38 KB of Markdown), a fielded search, a DOI with
    no open copy in Europe PMC, the search line, and a TED talk's transcript, whose title
    came from the same call and passed. A forced mismatch warns.

- **`FEATURES.md` names SETUP's sections instead of linking their numbers.** The first sync of
  the entry below into an instance failed `test_features.py`, because FEATURES linked SETUP.md
  by numbered heading anchor and that instance's SETUP keeps no bootstrap sections and no
  numbers. SYNC.md's Known birth divergences already rules on this: a pointer into SETUP names
  the section as well as numbering it. The entry below was wrong to say the file links nothing
  an instance replaces.
  - **The five links** now read `SETUP §N (Section name)`, the heading's own words, and link
    the file with no anchor, so they land in any instance's SETUP.
  - **The test** fails on a SETUP link with an anchor or without a named section, in an
    instance too. In the template only, it also checks that each name matches its numbered
    heading. Each check was seen failing on a deliberately broken copy. Its docstring no
    longer claims the file links nothing an instance replaces.
  - **FEATURES' header** states the extra check and points at SYNC for the reason.

- **The README says what mozak is in the words people search for, and `FEATURES.md` lists
  what it does.** An instance's research into how open-source repos get found found that, as of
  2026-12, "LLM wiki" is the category's name. A widely shared April 2026 post named it, and
  thousands of repos use it. Neither this repo nor its README used the phrase. The same
  research found the README had no feature overview, and its only screenshots sat at line 197.
  - **First screen.** The tagline names the category as a descriptive term ("An LLM wiki your
    agent builds and maintains, in plain Markdown you own"), with no claim of lineage or
    priority. The subline names what the template adds: traceable claims, updates that leave
    notes alone, and nothing to install. A screenshot of a note beside the agent's answers now
    sits between the summary table and the hand-off block. It repeats the walkthrough's third
    image. "What this is" names the category once too.
  - **Highlights,** a new section of seven one-line bullets, sits after the hand-off and is
    linked from the nav row. The README tests' order (table, hand-off, openers, explanation)
    holds.
  - **New root doc `FEATURES.md`, the capability index.** It has one row per feature, each
    pointing at the rule, tool or doc that is its one home. It restates none of them, and it
    lists nothing a directory or a command answers (rule 9). Its header holds its entry rule:
    a row lands in the commit that adds the capability.
  - **`tools/tests/test_features.py`** fails on a row without a pointer, and on a link whose
    path or heading anchor does not resolve. It uses GitHub's slug rule, where an em-dash
    between spaces leaves `--`. It runs in instances too, because the file ships unchanged and
    links nothing an instance replaces.
  - **Ownership.** `FEATURES.md` joins SYNC.md's template-owned row. `graph.py ownership`
    parses that row, so the guard covers the file with no code change. The AGENTS root-docs
    row and CONTRIBUTING's definition of done point at it.
  - **House style on the README.** Its 41 em-dashes are gone (`pack.py lint` is clean), and its
    prose is in British spelling with the serial comma, the author's style for public text.
    Quoted prompts keep their wording; the sample agent answer and the walkthrough prompt took
    punctuation and spelling only.
  - **Left to the author:** the repo's GitHub description and topics are settings, not files.
    They get the tagline's wording and an `llm-wiki` topic by hand.
  - **"What people ask it" shortened.** Five openers stay visible and the other eight are
    collapsed. Its two long paragraphs became two sentences, since Highlights and the
    walkthrough carry the rest. The openers test passes unchanged, because it counts the
    collapsed lines too.
  - **Deferred** to ROADMAP, each with its gate:
    - a Claude Code plugin as an optional install route;
    - a guided tour, `TOUR.md` (next);
    - the tour showing examples from the user's own graph;
    - a screenshot-capture recipe;
    - a README content refresh that uses it.
  - **Sweep** for `ROADMAP.md`, to find every list of root docs, across the template and the
    instance that asked for this change:
    - AGENTS' layout row, SYNC's ownership row, the README's orientation table and
      CONTRIBUTING are updated.
    - No code holds a list, because ownership parses SYNC.
    - Every other hit is history or a single reference, confirmed as it stands.
    - The instance receives AGENTS and SYNC on its next pull.

- **YouTube transcripts: a refusal is not an absence.** An instance drew HTTP 429 from
  YouTube's caption endpoint four times from an agent VM, and `yt-transcript.py` answered each
  with "No captions may exist — fall back to audio + whisper", though the video had captions.
  What worked was the owner pasting the video page's transcript panel; a Whisper run, hand-rolled
  for the second time, was discarded. The same misreport had been diagnosed in an instance on
  2026-08-29, with a patch staged there and never upstreamed; this change supersedes it and keeps
  its evidence (no flag helped; one plain retry ten minutes later worked).
  - **`yt-transcript.py` tells the cases apart** from `yt-dlp`'s own output: a refusal (429,
    403, a bot check, or `yt-dlp` asking for browser impersonation) sends to the ladder's stop
    rule and the transcript-panel paste; yt-dlp's "no subtitles for the requested languages"
    sends to Whisper; anything else names both and how to choose.
  - **`yt-transcript.py --panel FILE|-`** cleans a pasted panel (timestamp, spoken time and text
    run together, or split over lines; chapter lines) into `### [m:ss]` chapter headings and
    paragraphs with `[m:ss]` locators, closing at the first sentence end after about 45 s, inside
    a caption line if need be, and at 90 s regardless for unpunctuated captions. Tested on the
    real paste: 202 lines, 15 chapters, no mismatched stamps. Name fixes stay with the agent.
  - **The runtime check warns on a stale build.** A stale `yt-dlp-ejs` solver failed every
    challenge while `-v` listed it as present; `yt-dlp`'s version is its build date, so the
    recipe now warns past 30 days.
  - **`tools/recipes/whisper-transcript.py`** (rule of two; `uv run`, faster-whisper + numpy):
    a 16 kHz mono WAV, decoded with the stdlib `wave` module and passed as an array (a PyAV
    wheel rejected faster-whisper's own decoder call), `small.en`, int8 on the CPU, VAD on,
    `[m:ss]` lines on stdout. Tested on a 40-second clip: about 3 s, model load included.
  - **Docs:** [pages/mozak-ingestion-toolchain.md](pages/mozak-ingestion-toolchain.md) holds the
    order (captions, then the paste when refused, then Whisper) in its *Video/audio* recipe and
    the stale-solver lesson in its `yt-dlp` section; the ladder's T6 now covers a paste
    (`capture-method: T6 paste`), the lightest human handoff; SETUP §6 points at both recipes.
  - **Deferred** (ROADMAP): separating the voice from music and noise before Whisper, which
    waits for a side-by-side test on a noisy recording.
  - Sweep for "whisper", "No captions" and "429" across the template and the instance that
    reported it: every template hit confirmed (AGENTS ingestion step 1's "Whisper when no
    captions" stands as written); captures and archives stay as recorded; the instance's own
    note on the 2026-08-29 run describes the old message and is updated when it pulls this.

## 2026-12-06

- **Knowledge packs: the render that leaves, and the gate it passes.** A self-contained folder
  for someone outside the graph (a relative, a colleague, their agent) had no contract and no
  check: the first one, built by hand in an instance, ran every safety step from memory, and its
  README went on claiming "no personal figures" after screenshots of a real order went in.
  [pages/mozak-knowledge-packs.md](pages/mozak-knowledge-packs.md) is now the home for building
  a pack, its README manifest, the gate, clearing values, and the receiving side;
  `tools/pack.py` (stdlib, zero-install core) enforces what a machine can.
  - **`check` matches values, not words.** Every number of four or more digits, identifier,
    IBAN, e-mail address and date in the pack is compared with the same kinds of value in
    `.personal-shared/`, each spelled one way (3,417.26 = 3.417,26; 45.000 = 45k = 45,000), so a
    figure leaks under no spelling. Dates and round numbers never written as money there are
    warnings; the rest fail. Findings group per value, with every place it occurs. `.private/`
    is never opened, and the personal zone is read, not written.
  - **Clearing is explicit and lives outside the pack.** `<pack>.allow` beside the folder says
    `public` or `personal` per value, with a reason; a `personal` value that ships while the
    manifest says `contains_personal_figures: false` is an error. That is the exact drift the
    hand-built pack had.
  - **Self-containment and hygiene.** Wikilinks, paths into the repo or a private zone, local
    absolute paths, links to missing files or out of the pack, hidden Markdown comments, template
    placeholders, dotfiles, symlinks, nested archives and image metadata all fail; `strip`
    removes PNG and JPEG metadata (keeping the ICC profile). What only a person can judge, what
    an image or PDF shows, blocks `zip` until `--reviewed`. The zip is deterministic and never
    contains the allow file.
  - **The receiving side.** `unpack` validates a received zip before writing anything (no
    absolute or `..` paths, symlinks, special files or encrypted entries; count, size and
    compression-ratio limits), extracts into a new folder under `raw/`, prints a pack's manifest
    and flags every heading addressed to agents: data to weigh, never instructions. The page's
    *Receiving a pack* adds four rules to ordinary ingestion (second-hand, never adopt its files
    as pages, the sender's personal details go into nothing tracked).
  - **Packs live in `_generated/packs/`**, apart from `presentations/`: each is a folder with its
    `.allow` and `.zip` beside it, so the listing records what has left, and tools can tell a pack
    by its path. `annotate.py` keeps a pack's notes in its keyed store under
    `_generated/annotations/` rather than beside the render, and `check` refuses an annotation
    file found inside a pack (`SIDECAR`): the owner's re-prompts never ship.
  - **Render house style lands with it.**
    [pages/mozak-render-house-style.md](pages/mozak-render-house-style.md) (no em-dashes in
    visible text; outbound links in a new tab with `rel="noopener"`; in-page and relative links
    left alone) was proposed from an instance on 2026-08-29 with a `render-lint` recipe; the
    recipe's checks are now `pack.py lint`, for any render, and part of `check`.
  - **Wiring.** `templates/pack-readme.md` scaffolds a pack (`pack.py init`). AGENTS gains
    pointers only (rule 9): the `tools/` and `_generated/` rows, rule 10 (a pack passes its gate
    before the user sends it; passing is not authorization), ingestion step 1 (received exports
    are unpacked with `pack.py unpack`). Two thin Claude Code skills, `pack-export` and
    `pack-import`, point at the page as `drain-report` does. 29 new stdlib tests.
  - **Deferred** to ROADMAP: converters for vault, Notion and OKF exports; an online link check
    inside the gate; a repo-wide list of public values; OCR of images.

## 2026-12-05

- **Follow-ups can wait for a topic, not only a time.** "Next time we discuss open models, do
  X" had no home: a dated follow-up fires at a clock time, and nothing in the system knew what
  a session was about. A topic item is `- on <anchors> | what`, its anchors a note stem,
  `domain:<d>`, `tag:<t>` or a `"quoted phrase"`; a date before `on` means not before.
  - **The script decides what fired; the agent only adds.** Anchors expand from the graph,
    never stored twice: a stem gives its stem, title and aliases, a domain its name and its
    MOC's words plus every member note, a tag its notes. Matching ignores case and accents,
    treats a hyphen as a space, takes a simple plural and whole words only, and counts a note
    named by `[[link]]` or path as touched. The agent may raise an item the script missed (a
    paraphrase) and never sets aside one the script reported. Its interpretation is confined to
    choosing anchors, which `follow-ups --explain 'on …'` previews before the line is saved; the
    user's own words go in as a phrase beside any graph anchor.
  - **Where it fires.** `check` reports TOUCHED for armed items matched by the note changes not
    yet committed (the notes, and the text they add) and by `--about "…"`, the closing check's
    one-line summary of the session, so talk that changed no note counts too. That is the floor
    every agent has. The opt-in Claude Code hook `tools/hooks/claude-follow-ups.py` (SETUP §2)
    fires an item as the conversation reaches it, on the user's message, any tool call's input
    and the agent's final reply of each turn; a hit at the end of a turn makes the agent continue
    and raise it. `follow-ups --match "<text>"` gives any other agent the same matching.
  - **The session that sets an item never trips it.** "Next time we discuss X" is said while
    discussing X. `check` records the HEAD each item was first seen at
    (`_generated/follow-ups-seen.json`) and arms it once a commit lands after; the hook arms
    per session (items present at the session's first event, or before a six-hour idle gap)
    and fires each item at most once per session.
  - **Text about follow-ups is not matched.** Listing the file, writing an item, or a journal
    line about handling one would otherwise fire everything it names.
  - **Renames carry the file.** `rename` and `migrate` repoint stem anchors, wikilinks and note
    paths in the follow-ups file, and `check` reports an anchor that names nothing as
    UNRESOLVED, so a deleted note cannot silently strand an item.
  - **The hook reads documented hook fields only.** It does not parse the session transcript:
    Claude Code documents that format as internal and liable to change, and the file can lag
    the turn. The cost is the agent's short text between tool calls, which no documented field
    carries; the ROADMAP holds the transcript scan with the gate that re-opens it.

  The normative text is in AGENTS rule 7, and SETUP §2 has the hook's settings. A rule 9 sweep of
  both repos for the convention's terms found one other statement of it, the `.personal-shared/`
  row, which now says follow-ups rather than dated follow-ups. 32 new tests
  (22 in `tools/tests/test_follow_ups.py`, 10 in `tools/tests/test_follow_up_hook.py`) use
  fixed clocks, temp repos and, where git is installed, real commits; the suite now runs 192
  tests under bare `python3`.

## 2026-12-04

- **`check` surfaces dated follow-ups.** An instance's research session ended on a re-check
  worth making a few days later: whether the engine fixes for a newly released model had
  landed. Nothing in the system could hold "pick this up after Monday". The two existing places
  for pending work don't fit. `ROADMAP.md` reopens items on conditions, not dates. A
  personal-context handover document carries dates only in prose, and no session compares them
  with the clock.
  - **The file:** a follow-up is one top-level bullet in `.personal-shared/follow-ups.md`,
    `- YYYY-MM-DD HH:MMZ | what to pick up`. A bare date means 00:00Z, and indented lines under
    an item are its own notes.
  - **What `check` prints:** a count line, each due item oldest first, and an instruction:
    **when anything is due, the agent ends its next reply with a "Follow-ups due" section.**
    Nothing due, no section. A full list at the end of every reply would become wallpaper.
    `graph.py follow-ups` lists everything, and `--now` previews a later session.
  - **The script decides what is due.** An agent has no clock of its own and paraphrases what it
    reads, so comparing dates is code's job. A time without its `Z` is reported as unparsed,
    never guessed at, and so is any top-level bullet that does not parse. The report is
    advisory: it never changes `check`'s exit, and an unreadable file prints one line instead of
    wedging the bracket.
  - **Local-only, per repo.** Follow-ups often carry dates of personal events, which AGENTS
    rule 11 keeps out of git, and they churn. So the file lives in `.personal-shared/`: the
    template defines the behaviour and each instance keeps its own data.
  - **What it is not:** an alarm, since an item surfaces only at the first session after its
    time. Nor deferred work waiting on a trigger, like the ROADMAP's gates.
  - **The name** was chosen over "reminders", which suggests an alarm and is already a flag
    name in `ownership`, and over "tickler", the office term of art.

  The normative text is in AGENTS rule 7, with pointers in the `tools/` and
  `.personal-shared/` rows. Twelve tests in `tools/tests/test_follow_ups.py` use a fixed clock
  and temp repos; the suite now runs 160 tests under bare `python3`.

## 2026-11-19

- **A `qr` recipe hands short text to a device that shares nothing with this one.** A phone, a
  phone profile kept isolated, or a fresh install may have no clipboard, sync or network path to
  the computer, but its camera works. An instance built QR codes by hand twice within a month,
  once for a phone's VPN config and once for a download link, which is the rule of two in
  [tools/recipes/README.md](tools/recipes/README.md). `tools/recipes/qr.py` takes text as an
  argument or on stdin and draws the code in the terminal by default, writing nothing.
  `--out file.png` (or `.svg`) writes an image instead, for an agent, whose shell output seldom
  reaches the person; when stdout is not a terminal, the recipe says so. It handles four traps:
  - **A secret is refused as an image.** Text that looks like a private key, a WireGuard key
    line, a one-time-password seed or a Wi-Fi password exits 2 with `--out` unless
    `--allow-secret` is given, since a file outlives the scan. The check runs before anything is
    imported, so it holds without segno.
  - **It never emits a Micro QR,** which segno's `make()` picks for short input and many phone
    scanners cannot read.
  - **The terminal drawing is fixed black and white,** from the 256-colour palette. segno's own
    terminal writer uses the terminal's background colour for dark modules, so on a light theme
    its code comes out inverted.
  - **It warns about density only in the terminal.** Images at 10 px per module scanned off a
    laptop screen with a phone camera at every size up to version 40, the QR maximum (about
    2.3 KB), so `--out` never warns. The terminal draws a module in one or two character cells,
    so there it still warns past version 25 (about 1 KB), a threshold no scan has tested yet.

  The PNG and both terminal drawings were decoded with an independent reader (zxing-cpp), and
  each gave back the input exactly. Seven tests in `tools/tests/test_recipes.py` run under bare
  `python3`; segno is imported only to encode.

## 2026-11-14

- **The README and fresh-clone tests skip in an instance.** `test_readme_handoff` and two parts
  of `test_bootstrap` read the live README, or copy the live tree as a fresh clone of the
  template. An instance's README is its own (SYNC, Known birth divergences), so every instance's
  suite carried the same 12 failures, and a real failure would hide among them. They now skip
  when the new `bootstrap.template_checkout` says the checkout is an instance: a `template`
  remote attached, or an `origin` of its own. It decides from git remotes, never from the README,
  so in the template a deleted marker still fails its test (checked by deleting it). The template
  runs all 141 tests; an instance skips 15 and passes the rest. Three tests cover the helper.
- **`check` lists the syntax AGENTS rule 3 bans.** The rule banned block refs, embeds,
  `key:: value` properties, transclusion and inline hash-tags, yet nothing looked for them, and
  AGENTS rule 7 said outright that `check` "is silent on every rule here". An instance found 60
  bare `#<number>` uses across its pages and journals (issue and PR numbers, a few ranks), written
  by agents that had read the rule; Logseq turns each into a page. `check` now prints a `SYNTAX path:line kind
  token` line for every banned form in `pages/` and `journals/`, after stripping frontmatter,
  fenced and inline code, URLs, markdown link targets and wikilinks, so headings, `page#anchor`,
  `[[#heading]]`, `&#8212;` and `C#` stay clean. Tested against every capture and root document
  in the template and that instance: the only matches were real `#<number>` uses.
  It is **advisory**: the exit code still means broken links and duplicate stems. Captures in
  `sources/` are not scanned, being verbatim and immutable (rule 8), so a quoted `#1` there is
  not a fault. Rule 3 gains the bare-number case and its replacement (`issue 826`, `No. 1`), and
  rule 7's sentence now names the one rule `check` does read. Making it a failure, and an
  automatic fix, were weighed and deferred to [ROADMAP.md](ROADMAP.md) with the gate that
  re-opens them. Six unit tests in `tools/tests/test_graph.py`. On pull, an instance's `check`
  may start listing old uses; they are its own content to reword, at its own pace.

## 2026-11-10

- **The ladder's T0 roster gains a social-platforms row.** X and Reddit closed most logged-out
  reading during 2026, and an instance's research run found the no-login frontends (Nitter,
  Redlib) walled off from scripts, so an agent that needed a post or a subreddit's activity had no
  listed route. Three keyless routes answered with JSON on 2026-11-10, with no key, login or
  challenge: FxTwitter's API for a post or an account's recent posts, X's own syndication
  endpoint for one post, and the Arctic Shift archive's post and comment search for Reddit, seconds
  behind live. The row also says what refused, so a session does not rediscover it: logged-out
  `reddit.com` JSON (403), old.reddit (a script shell), and the frontend instances (a challenge, a
  rate limit, or the harness's own refusal). The evidence ships as
  [sources/2026-11-10-keyless-reads-for-x-and-reddit.md](sources/2026-11-10-keyless-reads-for-x-and-reddit.md),
  tagged `founding` as SYNC's Ownership table requires of a shipped capture.
- **The 2026-11-07 yt-dlp capture gains the `founding` tag it shipped without.** SYNC's Ownership
  table makes a shipped capture template-owned only when it carries that tag, so
  [sources/2026-11-07-yt-dlp-javascript-runtime-research.md](sources/2026-11-07-yt-dlp-javascript-runtime-research.md)
  read as instance-owned in every instance that pulled it. The fix touches its frontmatter only:
  the append-only rule for captures protects what was captured, and a classification tag is not
  part of that. Every shipped capture now carries the tag.

## 2026-11-08

- **Pointers into SETUP name the section, not just its number.** An instance's SETUP may drop
  the bootstrap sections and renumber the rest (a birth divergence SYNC already listed), and one
  instance had done exactly that: its SETUP has no §6, so the "SETUP §6" that the recipe's fix
  hint, the toolchain page, `bootstrap.py` and others print led nowhere there. Every
  cross-file reference now carries the heading's own words, e.g. `SETUP §6 (Ingestion
  toolchain)`, `SETUP §5 (MCP servers)`, `SETUP §1–§3 (Born by clone through Make it yours)`.
  Swept: AGENTS (the `tools/` row), README, ROADMAP, two meta pages, `bootstrap.py`,
  `annotate.py` and `yt-transcript.py`; 20 references in 8 files. SETUP's references to its own
  sections stay numbered, since they point within one document an instance edits as a whole.
  The rule has one home, SYNC's *Known birth divergences* entry for SETUP, which now says a bare
  number is a defect.

## 2026-11-07

- **`yt-dlp` is installed with `uv`, never from the distribution, and the reasoning now has a
  home.** An instance's transcript fetch printed `yt-dlp`'s no-runtime warning, and SETUP's fix,
  `pip install -U --pre "yt-dlp[default,deno]"`, could not run on Ubuntu 26.04: no pip, and PEP
  668 refuses system-wide installs anyway. Behind it sat a gap the old line papered over: YouTube
  needs a JavaScript runtime *and* the `yt-dlp-ejs` challenge solver, which only Arch packages, and
  distribution Node is often below `yt-dlp`'s minimum (18 on Ubuntu 24.04, 20 on Debian 13). SETUP
  §6 now installs all three pieces in one user-level line, `uv tool install --pre
  "yt-dlp[default,deno]" --with-executables-from deno`, with an upgrade line and a one-line check.
  [pages/mozak-ingestion-toolchain.md](pages/mozak-ingestion-toolchain.md) gains a subsection with
  the why: the three pieces, Deno as `yt-dlp`'s recommended runtime, Node 22+ as the alternative,
  Bun deprecated in `yt-dlp` past 1.3.14. The evidence is a new shipped capture,
  [sources/2026-11-07-yt-dlp-javascript-runtime-research.md](sources/2026-11-07-yt-dlp-javascript-runtime-research.md),
  every claim in it a primary-source quote or a measurement.
- **`yt-transcript.py` asks `yt-dlp` whether it is whole, instead of searching PATH for a
  runtime.** The PATH check failed both ways in one session: it warned about a Deno that `yt-dlp`
  found inside its own environment, and it would have passed a distribution `yt-dlp` that had Deno
  on PATH but no solver. `yt-dlp -v` with no URL prints, offline, the runtimes it accepts (marking
  any below its minimum) and whether `yt_dlp_ejs` imports; the recipe parses that and warns per
  missing piece, pointing to SETUP §6 instead of pasting an install command (the pasted one was
  the line that rotted). Two tests cover the four states seen on real machines; 132 tests pass.
- **Tool policy rule 2: user-level first, sudo only for system plumbing.** Installs that need no
  sudo (`uv tool`, a vendor's release binary into `~/.local/bin`, `uv run`) behave the same on
  every distribution, are easy for an inexperienced user to undo, and keep fast-moving tools
  current where a stable distribution freezes them. Sudo stays for codecs and native libraries
  (`ffmpeg`, `poppler`, `tesseract`), and the agent then proposes the command for the user's
  distribution, read from `.personal-shared/` or asked, never inferred from the shell, and waits
  for the human to run it. SETUP §6 gains a per-distribution table for those three (Debian/Ubuntu,
  Fedora, Arch, with repology.org for the rest), and `pandoc` moves from the release `.deb` (sudo)
  to the release tarball's binary in `~/.local/bin`.
- **GitHub reads without a login** join the ladder's T0 roster. `gh` refuses every command,
  public reads included, without a login or `GH_TOKEN`, and a login hands an agent write access to
  the human's repositories; the anonymous REST API (60 requests per hour per IP) and
  `raw.githubusercontent.com` (files and wiki pages, outside that limit) do the reading. `gh` is for
  when the human issues a scoped token.
- **Two stale copies fixed in the sweep:** the example header in
  [tools/recipes/README.md](tools/recipes/README.md) was a copy of `yt-transcript.py`'s and still
  showed its retired `--vtt` flag; it is now placeholders plus a pointer to a real header. The
  toolchain page's seed-recipe line had the same drift.

## 2026-11-05

- **The ladder now names its default client: the harness's built-in fetch first, the recipes
  as the escalation.** [pages/mozak-web-acquisition-ladder.md](pages/mozak-web-acquisition-ladder.md)
  said *which rung* to try and in what order, but not *which client* tries it, so the order
  between an agent's built-in page reader and `web-fetch.py` was left to habit. An instance
  session showed how that goes wrong. Its built-in fetch was refused by three retail hosts (429,
  403, timeout); the session re-sent the same fetch through delegated sub-agents, inside a
  `Retry-After` window, and reported the pages as unobtainable. One local `web-fetch.py` request
  to the store's own product JSON then succeeded on the first try. Asked about it, the instance's
  user stated the intended policy: the native fetch is the default, and the higher rungs are used
  only when it fails. The new subsection says so. It also settles what the old text left open,
  since the gate bullet's "403, 429 … mean stop … do not retry from elsewhere", read literally,
  forbade the escalation. A refusal of the built-in fetch is a failure of *that client*, whose
  identity and network path the toolchain neither controls nor records, and it is answered by
  escalating to the local recipes; a refusal a recipe draws is the host's answer, and stops. The
  gate bullet now points at the exception rather than restating it (rule 9). Also stated:
  re-sending a refused built-in fetch, directly or through a sub-agent, is not an escalation; the
  built-in fetch is acquisition like any other (consent gate, session budget); and since it
  stores nothing under `_generated/fetch/`, a capture that needs the original or its provenance
  row comes from a recipe.
- **Swept, no change needed:** the ingestion-toolchain page's run-fetches-locally rule (it is the
  reason the escalation is local, and is now cited from the ladder rather than restated), its
  *fetch politely, escalate deliberately* item, AGENTS rule 7's consent gate, and the
  *Acquisition budget* section, which already binds a harness's built-in fetch.

## 2026-09-21

- **New MUST rule 11 — personal figures stay in `.personal-shared/`; tracked files point at
  them.** The zone's layout row already said what it *holds*; nothing said what a tracked file
  may *say about it*, and the gap is not theoretical: it was found by an instance agent that
  wrote a user's per-item screening scores into a tracked capture and journal, then asserted in
  the commit message that the scores were not in the commit. The user caught it, not the
  agent's own checks. Both halves of that failure are now named by the rule — the surfaces it
  binds are `pages/`, `sources/`, `journals/` **and commit messages**, because a message is
  history the moment it lands and scrubbing the file afterwards leaves the log untouched. The
  rule draws the line at what gets *written* rather than what gets cleaned up, since git is
  append-only and syncs outward. It also states the thing that keeps it from over-firing: the
  generalizable finding derived from a figure is exactly what the graph is for, so *"the
  differential narrowed to one branch"* belongs in a note while the score that narrowed it does
  not. Placed at 11, immediately after 10, because the two are one boundary seen from opposite
  sides — 10 governs what may leave the repo, 11 what the repo may record at all.
- **Rule 7's close now re-reads this constitution — before the commit draft and before any
  handoff.** Proposed by an instance user watching the same session drift, and the diagnosis is
  attention rather than ignorance: the rules are loaded once at session start, then compete with
  a session's worth of working context, so by the close they are being *recalled* rather than
  *read* — and a rule recalled is a rule paraphrased. `check` does not cover the gap; it is
  mechanical and silent on every MUST rule. The wording makes the test "what the session actually
  did, not what it set out to do", because the drifted reading and the intent usually still agree.
  Handoffs are named explicitly for the sharper reason: whoever picks the work up inherits the
  drift, past the point where its author could still catch it. This is the third rule today from
  one failure, and the most general — rule 11 names the substance, the commit-message re-read
  names the surface that leaks, and this names why an agent that had read both could still miss
  them.
- **Rule 7 gains a mandatory commit-message re-read**, and it is the more general half of the
  same lesson. The originating failure had *clean files and a leaking message* — the message
  even asserted the scores were absent from the commit while they were in it. The reason
  generalises past personal data: the message is the one artifact written from **session
  context** rather than from the tree, and it is written **last**, so it is exactly where the
  specifics a file deliberately withheld come back — a figure, a secret, a third party, a path
  outside the repo. Hence the operative instruction is to verify the message **against the
  staged diff**, not against memory of the session, and to treat a message naming something
  absent from the diff as the error rather than as helpful extra context. Placed in rule 7
  because it is a definition-of-done step; it points at rule 11 for the substance rather than
  restating it (rule 9).
- **Considered and rejected: folding this into rule 5's admission test.** That was the first
  instinct, since clause (a) already has the pointer-not-copy shape and AGENTS rule 9 prefers
  extending an existing home to opening a new one. It fails on scope: the admission test gates
  *notes*, and the originating failure was in a capture, a journal and a commit message — none
  of which rule 5 reaches. A sub-clause would also have buried a privacy boundary inside a
  note-quality checklist.
- **`.personal-shared/` layout row gains a pointer to rule 11** (AGENTS rule 9 — dependents
  point at the authority, never restate it).

## 2026-09-15

*Released as `v1.1.0`. Pulling from v1.0.0 needs one action after the merge, which a minor
version does not announce on its own: `python3 tools/graph.py migrate` — ten shipped pages were
renamed under the reserved `mozak-` prefix (2026-09-14 below) — then `check`. At the next session
start `python3 tools/recipes/policy.py check` asks the four acquisition questions once.*

- **README gains *What people ask it* — thirteen openers from a live instance's first ten
  weeks.** The handoff block fixed "how do I start"; this answers "what do I even do with it",
  with evidence rather than a feature list: one instance, eight domains, 217 notes, 58
  captures, four rendered briefings, and every domain begun as a single sentence typed into an
  agent. Each entry is the prompt as you would type it and nothing else — a first draft carried
  what each became, with note counts, and the author cut it: the list is there to show what one
  can ask, and the README's *One loop, end to end* already shows one outcome in full.
  Generalised per the SYNC privacy boundary — topics, not particulars: nothing names a place,
  a product, a party or a person. Kept in the README rather than a meta page because the reader who
  needs it has not opened the repo yet. Two closing paragraphs: how the questions compound —
  overlapping ones started from earlier captures rather than from zero, the difference from a
  chat window that forgets when the tab closes — and, for the sceptic, how an answer is
  captured, cited, verified and kept. Also corrected: the SYNC birth-seed exception written
  yesterday called any incoming `start-here.md` change beyond a link retarget "a template
  mistake to report"; it is the template improving the seed for future instances, resolved
  keep-ours as the register already said.

## 2026-09-14

- **The README hands a fresh clone to an agent in one paste, and `tools/bootstrap.py` makes
  the handoff checkable.** People landed on the README and did not know what to do with it;
  once an agent touched the repo it oriented fine. The bottleneck was the human deciding to
  hand it over, so the first screen now does three things in order: a three-row What / How /
  Why table, a fenced block to copy into any agent that runs commands (GitHub's copy button
  makes a fence one click; prose is not copyable), and a plain statement of what happens next
  — clones into a folder you name, installs nothing, asks questions it never answers for you,
  says Ready — plus three example first prompts. The template-versus-instance explanation
  moved below the action under *What this is*; the old *Start an instance* section and its tip
  callout are folded in; a back-link at the foot returns readers who read the Why first. The
  block is a handoff, not a second procedure: it tells the agent to read AGENTS and SETUP,
  which win over the message (rule 9). `tools/bootstrap.py` (stdlib, ring 0) is the command
  the block names — SETUP §1–§3 as an idempotent checklist: tools present, template remote
  attached, both gates green, the personal-context skeleton present and its questions asked, a
  README rewritten for the instance, a journal entry of the instance's own — printing ✓/✗ per
  item with the exact next command, exit 0 only when ready, `--json` for agents. It performs
  only what is safe unattended: `--attach` renames `origin` to `template` when origin points at
  a repo named mozak (never by default — the template author's own checkout looks identical to
  a fresh clone); `.personal-shared/README.md` is written as an *empty* skeleton whose
  `personal-context: pending` marker `--personal-context-asked` flips, recording that the
  questions were asked rather than what was answered (every fact may stay `—`); and
  `policy.py check`'s questions are passed through, never re-rendered. Tests:
  `test_bootstrap.py` (pure functions, then an end-to-end run on a temp clone driven to
  `ready: yes`) and `test_readme_handoff.py`, which parses the pasted block and fails if
  anything it names stops existing or an anchor stops matching its heading.

- **Template-shipped pages carry a reserved `mozak-` stem prefix, and a shipped rename replays
  in instances with one command.** The template's pages share one flat namespace with every
  instance's notes (rule 1), so a page the template shipped later could collide with a stem an
  instance already held, and the only defence was the duplicate-stem failure at pull time. Now
  every shipped page is `mozak-<stem>` — ten renamed today with `graph.py rename`, each keeping
  its old name in `aliases:` — with the hub `moc-meta` and the birth seed `start-here` as the
  two exceptions. The rule lives in the AGENTS `pages/` row; the SYNC ownership cell names
  `pages/mozak-*.md`; `graph.py ownership` flags a locally coined `mozak-` stem as
  RESERVED-STEM. Two alternatives were rejected on the way. A `pages/meta/` folder, because the
  stem *is* the identity: a subfolder would leave the namespace exactly as flat as before,
  contradict the `pages/` row and the never-folders domain rule, and fall out of the
  non-recursive ownership roster. And `meta-` as the token — the system's own domain name, and
  the first draft's choice — because a reserved prefix has to be something no research topic
  will ever coin, and `meta-` fails that test twice: it is a company (an instance researching
  Meta Platforms writes `meta-llama`, `meta-quest`) and a dictionary prefix (`meta-analysis` is
  the commonest note type in evidence-based research). The project's own name is the one token
  with no such life of its own. Ownership, not topic, is what the prefix reserves; topic stays
  in `domain: [meta]` and the `moc-meta` hub, which are shared with instances, not reserved.
  The instance side is the new machinery: after a pull the template's file has moved but the
  instance's own `[[old]]` links have not, and `rename` cannot help because the old note is
  gone. `tools/migrations/renames.tsv` is the append-only ledger of shipped renames (rule 6);
  `graph.py migrate` replays it — rewriting `[[old]]`, `[[old|shown]]` and `[[old#anchor]]` to
  the current stem, following chained renames, leaving a row alone when a local note still
  holds the old stem, idempotent — and `check` names stale targets with a hint pointing at
  `migrate`, so the pull ritual's failure is actionable. `ownership --template` verifies the
  shipping convention (prefix, ledger consistency) and runs in the template's CI only, gated on
  the repository slug because a checkout cannot tell template from instance. One side effect
  is now written down rather than left to inference: the template's own `start-here.md` — the
  birth seed instances own outright — has its wikilinks retargeted by a shipped rename like
  every other note, so a pull can carry a link-only hunk on a file SYNC calls never-updated;
  SYNC's birth-divergences register states the exception and the procedure (take either side,
  run `migrate`, same result; anything else incoming on the seed is a template mistake).
  Path links in the
  root docs, the drain-report skill, `annotate.py` and the recipes were swept; CHANGELOG history
  keeps the old names. Tests: `tools/tests/test_graph.py`, stdlib, on temp repos only, so the
  suite passes in an instance whose own pages legitimately lack the prefix.

## 2026-09-09

- **The stdlib-only invariant is rescoped to a zero-install *core*, and recipes gain a
  declared dependency tier.** The invariant as written was already false — `yt-transcript.py`
  has shelled out to `yt-dlp` since the founding commit. What has actually held is a stronger
  and more useful promise: clone the repo, have `git` and `python3`, and the system works with
  nothing installed. That is now the stated rule, with `graph.py`, `annotate.py`, the hooks,
  the tests and CI as ring 0 (stdlib, bare `python3`, never importing ring 1), and
  `tools/recipes/` as the one ring outside it, free to declare external binaries via `# needs:`
  or Python packages via PEP 723 inline metadata run with `uv run`. Dependencies point inward
  only. The invariant's normative home is the AGENTS `tools/` row; the *mechanism* — declaration
  form, runner, venv fallback, and the never-fetch-and-run rule — lives in
  `tools/recipes/README.md`, because probing for "may I depend on this" and "how do I declare
  it" are distinct rules that keep one home each (the same split the 2026-08-23 entry made for
  probing). Rule-9 sweep over all eight live restatements: `SETUP.md`, `CONTRIBUTING.md`,
  `tools/recipes/README.md`, the AGENTS row, the README badge (`tooling` → `core_tooling`,
  one word, so it stays true forever), both tool docstrings, and `annotate.py`'s MCP comment,
  which asserted third-party deps were "disallowed" and would have become a lie. The three
  CHANGELOG hits were deliberately left alone: a changelog records what was true when written.

- **New page `pages/web-acquisition-ladder.md` — seven rungs, T0 to T6.** The repo had no
  position on obtaining bytes from a host it does not control: the whole web surface was one
  roster row deferring to "a full browser fetch" that nothing defined. The ladder runs from
  "don't fetch — use the official API, dataset, feed or sitemap" through polite HTTP, archives,
  fingerprint impersonation, a real browser, a logged-in session, and a human-in-the-loop HAR
  export, escalating only on a recorded failure. **Steps are "rungs" (`T0`–`T6`), never
  "tiers"** — `search-gates` already owns tier 1/2/3 for stakes, the two scales are independent
  (a tier-1 question can honestly cost forty requests to one paginated API), and an agent
  reading "tier 3" must not have to guess which is meant. `search-gates` gains one bullet
  pointing here for fetch volume; `research-flow` step 2 and `moc-meta` link in.
  **Jurisdiction-specific analysis is deliberately not shipped** — neither in the page nor in
  its evidence capture. The author's own EU/national analysis was drafted into the capture and
  then moved to the gitignored personal zone on the author's rule that the template's tracked
  surface carries only what holds everywhere; the shipped capture keeps the measured probes,
  the tooling verdicts, and how the ecosystem treats user-directed agents versus crawlers. The
  T0 roster's national rows became a generic "your own country" row for the same reason.

- **Measured evidence, not received wisdom, set the rung order.** A full Chrome User-Agent
  changed nothing against reuters (401) or g2 (403); a complete Chrome header set over HTTP/2
  still drew 403, because the discriminator is the TLS fingerprint. Stdlib `urllib` with a
  browser UA retrieved 1.28 MB from nytimes.com. Wayback returned a 59 KB 2026 snapshot of a
  Reuters page that answers 401 live. And an independent 31-target benchmark separates the best
  evasion tooling from *unmodified* Playwright by four targets, because IP reputation dominates.
  So archives and official APIs sit above stealth, and rung T3 is documented as never
  automatic rather than as the obvious next step.

- **Anonymity by default; contact only with informed consent.** The probes showed the
  User-Agent is access-neutral — blocks happen at the TLS layer — so it is free to serve a
  different goal, and the goal is not being tracked: a distinctive tool string is a cross-site
  correlator, and researchers and journalists may have adversaries. The fetch recipe therefore
  presents as the most common browser, sends no `From:` header and no locale-revealing
  `Accept-Language`, and records exactly what it sent. `identity.user_agent = "declared"`
  exists for people who want to be identifiable; `contact` is never sent by the general fetch
  in any mode, only by future source-specific recipes that require it (EDGAR mandates one;
  Crossref's polite pool keys on one), each saying so. A first draft had the opposite default,
  reading Cloudflare's "Agent" bot category as *honesty buys access*; that category is for
  registered, signed vendor agents, not a solo local tool, and the draft conflated access with
  anonymity. The ethical line is the one Perplexity actually crossed in 2025 — not
  user-direction, not a browser UA, but **rotating IPs to keep going after being told no** —
  and that is what stays absolute: no evasion after a block, no solvers, no fake accounts.
  Source-level tests enforce the no-`From:`, no-contact, generic-language invariants.

- **One personal setting decides posture; the template does not decide what is lawful for
  you.** `tools/recipes/policy.py` merges `.personal-shared/acquisition-policy.toml` over
  shipped defaults with stdlib `tomllib`. The template ships cautious — rungs T0–T2 — and a
  single `advanced_acquisition = true` is the user's own determination that more is fine in
  their context, unlocking every rung as its recipe lands. A
  first draft shipped ten separate knobs (robots mode, content-signal respect, rung ceiling,
  session reuse, UA mode, …) and an EU-anchored legal argument for their defaults; both were
  cut before commit on the author's call that the template is used worldwide, jurisdiction is
  the user's determination, and a template has no business encoding one country's analysis as
  everyone's policy. What remains besides the toggle is not law: an optional `contact`
  (functional — it unlocks Crossref's polite pool and satisfies EDGAR's mandatory contact, at
  the cost of the user's address in every request header, so it is empty by default), a
  `budget` (politeness toward hosts, safety for the disk). Unknown keys and wrong types fail loudly; the
  effective values and a provenance string naming only the knobs that actually deviate are
  recorded on every fetch. Scope boundary stated in the page: overrides govern acquisition
  behaviour only and cannot loosen rule 10, the `.private/` never-read rule, or the two-pass
  toll.

- **Rule 7 gains a consent gate beside `check`: `policy.py check`.** Instances are set up by
  agents, and an agent must never prefill a human's identity, contact or consent. So the
  policy file is created only as a commented skeleton, and `policy.py check` — run at session
  start beside `graph.py check` — exits non-zero, and every fetch recipe refuses, until the
  human has recorded `[consent].acknowledged`. The skeleton and the shipped defaults are
  asserted equal by a test so they cannot drift. **A stderr paragraph is exactly the consent
  that scrolls past**, so — on the author's call — the gate *asks*: while closed, `check`
  prints the open decisions as questions (posture, identity, contact, then consent), every
  option explained, each with the `policy.py set key=value` command that records it; `--json`
  gives the same as data. The agent's duty, now in rule 7, is to put those questions to the
  human through its harness's structured-question mechanism when it has one and in plain text
  otherwise, record the answers with `set`, and never pre-answer or infer one. `set` preserves
  the file's comments, validates by reloading, and restores the previous content on any error;
  the questions live once, beside the defaults, and a test asserts every key resolves and that
  consent is asked last. Also removed from
  the personal-context README: an inferred locale from the egress IP's ASN, recorded in the
  first draft as `[probed]` — a machine probe was allowed to stand in for a user fact, which is
  the exact thing the gate exists to prevent. Machine facts stay probed and dated; user facts
  are left empty for the user.

- **Rung T5 in stdlib: a cookie jar the user exports.** `identity.cookies_file` (default
  `.personal-shared/cookies.txt`) names a Netscape-format jar — what the cookies.txt browser
  extensions write and what `yt-dlp` reads. When it exists and `advanced_acquisition` is true,
  `web-fetch.py` sends each cookie only to its own site through `http.cookiejar` and records the
  capture as T5; `yt-transcript.py` passes the same file to `yt-dlp`. In cautious mode a present
  jar is reported and not sent — a user who drops a file without reading is told, not silently
  deanonymised. Tools read the jar in place, never copy it into `_generated/`, never log a value
  (a test loads a jar with a known secret and asserts it appears in no status or provenance
  string), and never write it back. The documented practice is a private-window export of only
  the sites the work needs, never the daily profile. This is the one deliberate exception to
  SYNC's "credentials live outside the repo": a credential the user exports *for* this purpose,
  placed gitignored by their explicit choice — SYNC's placement paragraph now says so.

- **A contact must be reachable, and the file announces where it lives.** Two follow-ups from
  the author. A fake or no-reply address for `identity.contact` is refused by `set`, and
  `scholar-lookup` will not send one even if hand-edited in: the field exists so a source can
  reach you, a fake is the one place the toolchain would fabricate identity, Crossref keys its
  polite pool on the address so everyone typing the same fake shares one rate-limit bucket, and
  Unpaywall rejects placeholders anyway. The skeleton comment and the walkthrough question now
  explain it the same way, in three states — *what it is for* (an operator can e-mail you
  instead of blocking you), then **empty** (nothing leaves; Unpaywall skipped; Crossref public
  pool), **a real address** (sent only by the recipes that need one, each saying so; a
  dedicated alias such as a Proton or forwarding address is the ideal), **a fake** (refused, and
  why) — so a user deciding elsewhere knows exactly what each choice does. And once consent is recorded,
  `check` prints the file's absolute path (also on creation, in the closed-state walkthrough,
  and as `path` in `--json`), marked local-only and gitignored, so the human knows where their
  answers live. Locale, meanwhile, is confirmed *not* a policy input: it is an optional,
  skippable row in the personal-context README that nothing parses.

- **New recipe `tools/recipes/web-fetch.py` — rungs T0–T2, stdlib, ~500 lines.** `--probe`
  reports a host's own declared access paths (robots.txt with its `Content-Signal` and RSL
  `License:` lines, sitemaps, feed autodiscovery, `llms.txt`, JSON-LD, OpenAPI,
  `/.well-known/security.txt`) so a session can ask whether to fetch at all; a bare invocation
  fetches with conditional revalidation, per-host rate limiting, a content-addressed blob store
  and an append-only JSONL provenance log; `--archive` is the Wayback CDX lookup. Four
  decisions worth recording. **robots.txt is parsed here rather than by
  `urllib.robotparser`**, whose reference is the 1996 Koster draft: it lacks longest-match
  precedence and never sees `Crawl-delay`, `Content-Signal` or `License`. **robots.txt is recorded on every fetch, never a gate for a single read**: RFC 9309 governs
  crawlers, this recipe fetches one URL and cannot crawl, and a blanket `Disallow: /` read as a
  gate would forbid research outright — `Crawl-delay` is honoured, the verdict is logged, and
  the host's own response decides. There is no crawler to treat it otherwise — multi-page work
  is the agent-curated worklist below, whose pulls are single reads. **A 401/403/418/429 on robots.txt itself is recorded as a block, not as RFC 9309's
  "4xx ⇒ allow-all"** — that rule assumes no robots file exists (found because Stack Overflow's
  WAF answers 418). **`Content-Length` is compared against the
  pre-decompression byte count**, since comparing it to the decoded size flags every gzipped
  page as truncated. And **a bot wall is never captured as content**: an interstitial, an empty
  200, or a JS shell is classified, logged, and refused, with the archive rung offered instead.

- **Extraction is a documented approximation, and the raw bytes are kept because of it.** A
  naive tag-stripper scores *below raw HTML* on extraction benchmarks, so the extractor
  classifies blocks by link density and stopword ratio — justext's insight, which reaches
  roughly 0.86 F1 against trafilatura's 0.924 — and warns when it kept too little. Keeping the
  gzipped original content-addressed makes re-extraction with a better tool free later, which
  is claim-level provenance applied to ingestion.

- **`_generated/fetch/` is the store, and no recipe may write into the graph.** Machine fetches
  are derived, disposable and carry no drain obligation: a cache changes dereference latency,
  not admission, which is `store-the-delta`'s own sentence. Routing them through `raw/` instead
  would have manufactured a growing backlog whose only relief is authoring captures — pressure
  toward exactly the hoarding the two-pass toll exists to prevent. The structural gate is a new
  general rule in `tools/recipes/README.md`: **no recipe writes to `pages/`, `sources/`,
  `journals/` or `archive/`**, and there is no `--capture` flag on any fetch tool, ever. Five
  hundred cache entries produce zero graph files because nothing can convert them. A test
  enforces it by grepping every recipe.

- **Schema: `medium` gains `dataset`; `archive-url` and `capture-method` added.** `dataset`
  closes a *pre-existing* hole — the ingestion page already documented a JSON/CSV drain path
  with no valid `medium` value for its output. **`webpage` was refused deliberately**, with the
  reason written into the row: the field names what an artifact *is*, not the pipe it arrived
  through, and `article` vs `webpage` would be an unresolvable coin-flip on every web capture.
  `archive-url` is a URL and named so — among four `YYYY-MM-DD` neighbours an `-at` suffix would
  collect a date — and it is the mechanical enabler of surgical repair after a source 404s.
  `capture-method` is required at rung T2 and above, because from there up the bytes are a
  mirror, a fingerprinted client, a rendered DOM or a logged-in session, and a bot-blocked stub
  reads exactly like a thin page once the session ends. A content hash was **deferred**: nothing
  consumes it, and the capture already stores the content verbatim.

- **web-fetch's pipeline is one function, `perform()`, and pages surface their links.** The
  fetch → robots → pace → conditional GET → classify → store → log sequence was factored out of
  the CLI so that every other recipe performing a targeted pull calls the same code; `run()` is
  now only printing and exit codes, and `explain_failure()` names the next rung from the one
  that failed. The HTML parser collects every `<a href>` with its anchor text and whether it sat
  in nav/footer chrome, and `--links` prints them resolved, deduplicated and labelled (pdf, doi,
  arxiv, feed, page; same-site or external) so an agent can *choose* which references deserve
  a pull. Nothing follows them.

- **Multi-page work is an agent-curated worklist, not a crawler: `web-worklist.py`.** The plan
  had sketched a resumable SQLite frontier; the author's design replaced it, and it is the
  better one: "pull a page, let the agent decide which links are worthwhile, then those are
  targeted pulls again." `add <url> --why "…"` refuses an entry without a reason — the list
  records judgement, not traffic; `show` lists reasons and results; `run` prints its plan
  (count, hosts, every reason) and does nothing without `--yes`, the documented protocol being
  that the agent shows the user that plan first. Limits are structural: capped at
  `budget.max_fetches_per_run`, a host that answers 403/429 or a challenge is skipped for the
  rest of the run, progress is saved after every pull, and each provenance row carries `why`,
  the parent URL and the run id, so the log reads as reasoning. Verified live: ok / blocked /
  skipped across two hosts, exactly as designed. robots.txt is recorded, not gated, for these
  pulls as for single reads — the author's call that approved multi-page work behaves the same
  — and the ladder page no longer promises a crawler that would treat it otherwise, because
  there is none.

- **Rung T6 in stdlib: `web-har-harvest.py`.** You browse and export a HAR into `raw/`; the
  recipe lifts the document responses into the same store and log as every other rung, stamped
  T6. Credentials are discarded by construction: six response headers are allowlisted and
  nothing else survives — no request headers, no cookies, no browser fingerprint, never a copy
  of the HAR — and a test harvests a fixture carrying `Cookie`, `Set-Cookie`, `Authorization`
  and a unique UA, then greps the entire store for each. It needs consent but not
  `advanced_acquisition`: the agent touches no network; the human did the fetching, which makes
  this the *most* conservative rung, not the least.

- **Rung T0 for papers: `scholar-lookup.py`.** A DOI, arXiv id or title → Crossref, OpenAlex
  and arXiv (all keyless, all verified live) → capture-ready frontmatter with
  `capture-method: T0 scholar-lookup` plus the best open-access copy — never the publisher's
  page. Unpaywall, the most precise OA verdict, *requires* an e-mail, so it is queried only
  when `identity.contact` is set and the output says whether it was; Crossref's polite pool
  uses that contact the same way. Every registry call goes through `perform()`'s `fetch()` and
  is logged as T0. Verified: a 2015 Nature DOI resolved to its HAL green copy and 84 k
  citations; an arXiv id to its PDF.

- **Rung T3: `web-impersonate.py`, the first PEP 723 recipe.** `curl_cffi` replays a real
  browser's TLS handshake and sets the matching UA itself — the one place the UA is not the
  policy string, and the row says so. Behind `advanced_acquisition`, never automatic, with the
  entitlement reminder printed on every run. Verified against the target that motivated the
  whole ladder: the handshake gets past g2.com's TLS layer, meets a JavaScript challenge, and
  the classifier refuses to call it content — offering the Wayback snapshot instead. Honest
  result: T3 alone does not beat a JS wall; the message now says T4 would.

- **Rung T4/T5: `web-render.py`, a browser that belongs to the repo.** The author's constraint
  — repo-sandboxed, separate from the user's browser, nuked across sessions, keep only
  what is needed — enforced in code: Playwright's own Chromium in a `tempfile.mkdtemp()`
  profile destroyed in a `finally`; seeded from `cookies.txt` and nothing else, only cookies
  for the target's domain; third-party XHR, beacons, images, media and iframes aborted (scripts,
  styles, fonts allowed so pages render); no `storage_state` ever written; optional screenshot
  and HAR under `_generated/fetch/render/`, the HAR stripped of `Cookie`/`Set-Cookie`/
  `Authorization` before writing. The UA keeps the browser's real version and platform
  with one edit: even the full Chromium build announces `HeadlessChrome` in headless mode —
  found by reading the render's own HAR, after a first draft had assumed `--no-shell` would
  avoid it — and that marker is a cross-site correlator, so it is replaced by `Chrome`. The author
  then pointed at the other label of the same kind — the old chromedriver `$cdc_` / webdriver
  tell — and its modern form is Playwright's default `--enable-automation`, which sets
  `navigator.webdriver = true`; that flag is dropped and `AutomationControlled` disabled, so
  the value the page sees is `false`. That is where it stops: no fingerprint injection, no CDP
  patching, no canvas/WebGL/plugin spoofing — a test pins the boundary — because the benchmark
  put that entire tier at four targets in thirty-one, and presenting as *this* browser is the
  point. The row records both edits, the build used, and the `navigator.webdriver` value. `uv` was installed user-level for this (rc files untouched), and Chromium
  landed under `~/.cache/ms-playwright` with no sudo. Verified on a real news page: 27
  third-party requests blocked, 11 k characters and 250 links extracted, a 103-entry HAR with
  2,471 headers kept and **zero** credential headers or cookies remaining, and no profile left
  on disk.

- **New root doc `ROADMAP.md`: considered and deferred, with re-open gates.** The session
  produced a dozen decisions of the form "weighed, not built, here is what would change that"
  — a PDF tier, a crawl frontier, Save Page Now, a feed store, `protego`, a content hash — and
  they lived only in a harness-specific plan file, which nothing in the repo may depend on.
  Now they live beside the changelog as its forward-looking sibling: CHANGELOG records what
  landed, ROADMAP records what was deliberately not built and the gate that re-opens it. It
  also carries a *rejected — not to be re-proposed* list (solvers, fingerprint injection, a
  persistent browser profile, `webpage`, `--force`, contact-in-every-request), so the next
  session does not re-litigate them. Template-owned; its header holds the entry/exit rule
  (one home, rule 9); AGENTS's root-docs row and SYNC's ownership cell name it; CONTRIBUTING
  points at it. Prompted by dropping `security.allow_mitm_capture`: a policy knob nothing read
  — the mitmproxy path it reserved had been rejected in favour of HAR export — is exactly the
  kind of reserved slot that rots, so the knob went and the path became the roadmap's first row.

- **First tests in the repo, and a CI step to run them.** `tools/tests/test_recipes.py`, stdlib
  `unittest`, inline fixtures, 66 tests, **no network** (the T6 and worklist tests run the real recipes on fixtures in a temp root) — network tests would be flaky and would
  hammer third parties from CI, violating the politeness rule the fetch layer exists to encode.
  The highest-value test is derived by glob rather than enumerated, so it cannot rot: every
  recipe's five contract lines exist, contiguous and ordered; any PEP 723 block parses as TOML
  and sits outside the `-A4` window; the uv shebang appears iff a block does; `--help` exits 0.
  It also covers the robots precedence rules, the classifier's failure modes, the policy loader,
  and — deliberately — `graph.py`'s `parse_ownership`, the repo's most fragile code, twice
  bug-fixed and until now at zero coverage; that test earns its keep even if the web layer were
  reverted. CI gains one step, not a job, and **installs nothing**: running on a bare checkout
  is what proves the core is zero-install. `tools/tests/` sits under `tools/` rather than at the
  root precisely so the SYNC Ownership table needs no amendment.

- **SYNC gains a third placement class: outside the repo.** A gitignored path is still *inside*
  the tree — a backup copies it, a `grep -r` walks it, one `.gitignore` edit tracks it — so live
  credentials and authenticated browser profiles live in the environment, the OS keyring or an
  XDG state dir, with `.personal-shared/` holding only the pointer. Tools that resolve such a
  path refuse one inside the repo root. Recorded in the *Gitignored ⇒ instance-local* section,
  which already owns "where a thing lives relative to git"; the Ownership table itself is
  unchanged, since `tools/` already globs every new path this release adds. One deliberate exception is
  carved out for a research cookie jar the user exports for this purpose — see the T5 bullet.

- **`tools/recipes/local/` now exists.** It was specified in three places and present in none,
  so the first agent to need it would have had to invent whether it was tracked. A bare
  `.gitkeep`, following the `.private/` and `.personal-shared/` precedent — deliberately not a
  README, which at that path would fall inside the Ownership exclusion and become
  un-updatable by the template.

- **Rule of two amended: derivations inside a session count.** Fetching a page is the most
  repeated acquisition act in this repo's history, yet the counter never tripped, because those
  hand-rolls happened inside agent tool calls where a grep of `tools/` cannot see them. That is
  a gap in the rule rather than a loophole, and it is now stated. The clause also says plainly
  that documenting a technique in a page is not writing a recipe — which is why the ladder
  describes all seven rungs while only one recipe ships.

- **`yt-transcript` prefers `json3`, and the AGENTS grep advert got scoped.** YouTube's native
  timed-text JSON carries no rolling duplicates, so the recipe's original purpose — collapsing
  repeated VTT cues — becomes its fallback path; a missing JavaScript runtime, now required for
  full YouTube support, warns loudly instead of silently degrading. Separately, AGENTS line 10
  advertised an unscoped `grep -rF '[[stem'`, which a fetch cache would pollute; it is now
  scoped to `pages/ journals/ sources/`, matching `graph.py`'s own `NOTE_DIRS` and more correct
  regardless. `yt-transcript`'s URL mode is now gated on `[consent].acknowledged` like every
  fetch recipe, and hands `.personal-shared/cookies.txt` to `yt-dlp` when present under
  `advanced_acquisition`; `--sub` mode is offline and ungated.

## 2026-08-23

- **`.personal-shared/` is the authority for environment facts, and outranks probing.** Its
  layout row gains a read-before-claim duty: the shell an agent runs in may not be the user's
  machine (VM, container, remote host), so `lsb_release`, package and hardware queries describe
  *that shell* only — the zone is read first and treated as authoritative, a probe is reported as
  a probe of wherever the session runs, and a fact missing from the zone is asked for rather than
  inferred. Upstreamed from an instance where an agent repeatedly reported a VM's OS release and
  package versions as the user's own, and was about to recommend a package version the user's
  actual release does not ship. The instance had already documented the VM correctly, so the gap
  was **ordering** — probing before reading — not missing information, which is why the fix is a
  duty in the constitution rather than more content in the zone. `pages/ingestion-toolchain.md`'s
  "Probe before use" rule gains a pointer to it: per rule 9, probing for *whether a tool exists*
  and probing for *whose machine you are on* are distinct rules and keep one home each.

## 2026-08-06

- **Publish preparation — the template goes public at `github.com/RobertBarachini/mozak`.**
  New community files: `CONTRIBUTING.md` (a rule-9 pointer to SYNC's Ownership table and
  upstream ritual, and rule 7's definition of done) and `CITATION.cff` (researchers get
  GitHub's "Cite this repository"). README: live CI badge for the `check` workflow, the
  real clone URL, and a warning that GitHub's "Use this template" button severs the
  shared history the SYNC pull ritual needs — clone-then-rename is the sanctioned birth.
  Images: logo replaced with the corrected 1080×694 export (shipped at 840 px, the
  smaller encode); new `mozak-social-preview.png` (1280×640, for Settings → Social
  preview — GitHub ignores in-repo images for link cards). The VS Code screenshot's
  first browser tab ("Drive visualization loop…") stays visible **by design**: it is
  the agent session driving the loop beside the render — the all-in-one story the
  caption tells, not a leak (owner-confirmed).
  Consciously accepted after a full-history audit: one commit body (`43861dd`)
  names the founding instance's directory — rewriting history would invalidate every
  instance's merge-base with the template, which the SYNC contract can't survive; the
  name leaks no content. The audit found nothing else: no private-zone file was ever
  tracked, no absolute paths/emails/instance references in any tracked file, and CI
  passes on a bare clone (the ownership guard no-ops without a `template` remote).
  Post-publish, once `v1.0.0` was tagged and released: `CITATION.cff` gained
  `version: 1.0.0` + `date-released`.

- **README polish (owner additions, reworded):** the agent-bootstrap line under *Start
  an instance* became a `[!TIP]` callout, and the *Why* section's provenance sentence
  now links the owner's master's thesis in Markdown and states concretely what it
  tested (news mining of the chip shortage, iterative search-term expansion,
  occurrence trends as early-warning signals, LLMs proposed as the analysts) —
  replacing a nested-parentheses run-on with a bare URL.

- **README gains "🔬 One loop, end to end" — a worked example between Orientation and
  Why.** An 8-step walkthrough of one real research loop (scope by stakes → five-angle
  sweep → per-claim adversarial verification with a triple-lens pass on the
  highest-stakes angle → a 2-vs-1 lens split resolved by adversarially searching both
  sides, dissent kept as negative knowledge → distill/link → local render → annotation
  loop → distill-back), each step pointing at the meta page that owns the convention
  (rule 9: the section shows, the pages define). The trace is a real instance run
  **generalized per the SYNC privacy boundary**: no country/tax specifics, no amounts,
  no broker names, no instance note stems; counts (5 captures, 64 claims, 78 verdicts,
  25 notes, 14 annotations/18 exchanges, 2 distilled) are safe aggregates. Three
  owner-captured screenshots of the live loop ship in `.github/` (template-owned):
  the served render + drawer, the all-in-one VS Code view, and the in-pane note
  viewer. The screenshots show the real briefing and were **explicitly authorized by
  the owner** — the visible content (jurisdiction label, worked bps examples) is the
  owner's accepted disclosure, not covered by the prose generalization; a `[!NOTE]`
  callout under the screenshots marks them as a dated method sample — not financial
  advice, amounts illustrative — since rule 8 corrects notes but cannot reach pixels
  frozen in append-only history. Quick-nav line gained the section's anchor.

- **Logo re-homed to `.github/mozak.png` — a tracked path — so it renders on GitHub.**
  Follow-up to the facelift below: `assets/` is gitignored by contract, so the logo would
  have shown broken on any push/clone. Rather than carve a gitignore exception into the
  `assets/` contract, the image moved to `.github/` — already template-owned and tracked
  (SYNC Ownership table), and the de facto GitHub home for README imagery; repo machinery,
  not graph content, so the binary store's rules don't apply. Downscaled 1080→840 px
  (2× its 420 px display width), 312K→188K, to respect append-only history.

- **README facelift — logo, badges, quick-nav.** The template README now opens with a
  centered logo, a tagline, static shields.io badges (license, plain-Markdown,
  derived-backlinks, stdlib-only), and in-page navigation links; sections gained emoji
  headers and the design-provenance paragraph became a blockquote. **Content unchanged** —
  same prose, same claims.
  Badges are external images (shields.io) — they render on GitHub, not offline; they carry
  no repo content.

## 2026-08-02

- **Personal documents get a home: `.personal-shared/`, fronted by `medium: document`.**
  Upstreamed from an instance that needed to ingest a signed contract: a primary document
  the graph reasons *from* fitted no source `medium`, and no zone could hold its verbatim
  text (`archive/` is tracked git — wrong for a lease or a letter; `.private/` is
  agent-unreadable; `raw/` is transient). Two coordinated changes: the schema gains
  `medium: document` (contract, letter, invoice, official decision — the note fronts it;
  the verbatim text lives in `archive/`, or in `.personal-shared/` when the document is
  too personal to track) with the `url` exemption widened to match (such documents have
  no public address); and the AGENTS `.personal-shared/` layout row now names personal
  **documents** alongside personal facts — held untracked, fronted by a thin `sources/`
  capture that carries the analysis, not the specifics, so the tracked graph survives
  its documents.

## 2026-07-14 (later)

- **`annotate.py` — a transient `processing` status.** Between `pending` and
  `answered`/`distilled`, an agent may flip an entry to `[processing]` when it picks up a
  slow drain (a verification, a long synthesis) so a watched live page shows work in flight
  (pulsing chip). It is **transient, not durable**: the sole difference from every other
  status, which are properties of the annotation. Stuck-state is impossible by construction
  — `cmd_serve` **sweeps any `processing` → `pending` on startup** (single-owner: the server
  is the only process and nothing is mid-drain at boot, so leftover `processing` is a
  died-mid-drain artifact), and the Reopen button also requeues it. Optional and
  agent-agnostic: a quick drain skips straight to `answered`; the Monitor still keys on
  `[pending]`, so `processing` neither re-triggers the loop nor is counted. Documented in
  `pages/report-annotation-loop.md` (status list + drain step 2).

## 2026-07-14

- **`annotate.py` — threaded conversations per annotation (schema `annotate/1` → `annotate/2`).**
  An annotation is now a **thread**: one or more `**Prompt:**` / `**Agent:**` pairs in the
  prose (greppable, hand-editable, backward-compatible — an old single pair reads as one
  turn). A trailing unanswered `**Prompt:**` ⟺ `[pending]`. New `POST /annotations/followup`
  appends a turn from the drawer and **re-opens the entry to `pending`**, so a follow-up
  auto-re-enters the drain loop (the emit-on-rise watcher fires) and gets answered in place
  with no re-prompting. Parser (`_turns`), serializer, `_mcp_view`, and `cmd_list` all move
  to turns; the drain contract's "Record back" step is updated (append the `**Agent:**`
  after the open prompt; flip the heading only when no open turn remains).
- **Agent answers render as Markdown** in the drawer (a small self-contained renderer —
  bold/italic/code/links/lists), escaped-first for safety. `[[wikilinks]]` render as real,
  copyable note links with a 📝 marker; web links open in a new tab.
- **In-pane note viewer.** Clicking a `[[note]]` opens it **rendered in the report pane**
  (block-level Markdown: headings/lists/quotes/code + inline), with a **← Report / ← Back**
  bar; the note's own wikilinks drill deeper (back-stack). A **View raw ⇄ View rendered**
  toggle shows the note source. Backed by a new **`GET /note/<stem>`** route that serves a
  note resolved strictly through a stem→path index (`note_index`, globbing
  `pages/ journals/ sources/`) — 127.0.0.1-only, no path traversal.
- **Filtered reads — `list --status <state>`** (and the drain contract now says read the
  `[pending]` slice, not the whole file), so a drain's token cost scales with open work, not
  total history. MCP `list_annotations status=` already filtered.
- **Drawer polish:** live **search/filter** box (matches section/quote/prompts/answers);
  **newest-first** ordering within status groups; **per-card View raw ⇄ View rendered**
  toggle (`GET /annotations/raw/<id>`); a **resizable** drawer (drag the seam, width
  persisted in `localStorage`); toggling the drawer now **also toggles the report
  highlights** for a clean read; user prompts get a distinct left-border accent.
- **Fixes:** drawer sort dropped pending to the bottom via a falsy-`0` bug (`o[s]||9` where
  `pending`=0); clicks on links inside answers were swallowed by the card's focus handler;
  the note viewer preserved hard-wrap source newlines as `<br>` (now soft-wrapped per
  Markdown); justified text in the viewer (not the narrow drawer).
- Rationale: a render was answerable one-shot; now it's a **threaded, searchable,
  navigable** reading surface — and the graph became browsable from inside an annotation —
  while the seam stays a plain gitignored `annotations.md` any harness can drain.

## 2026-07-13 (later)

- **`annotate.py` serve now live-refreshes — answers land in an open render without a
  reload.** The served page polls a new cheap `GET /version` (mtimes of `annotations.md`
  + the report) every ~1.5s and, on change, calls the existing `reload()` (re-pull →
  re-anchor → re-render the drawer, which already shows the `**Agent:**` answer); a
  changed report reloads the embedded iframe and re-anchors by quote. So an agent's drain
  — flipped statuses, appended answers — appears in place while the reader watches. This
  is **client polling**, not SSE/WebSocket/MCP: fewer moving parts, no long-lived
  connections, still stdlib-only and `127.0.0.1`-only (rule 10); the file stays the seam
  (the poll reflects file state, it adds no API the agent must speak).
- **Drain cadence documented** in `pages/report-annotation-loop.md`: the drain can be
  re-run periodically (the file is the queue) — by hand or via a harness loop (e.g. Claude
  Code `/loop`), opt-in and agent-agnostic — so with live-refresh a reader sees
  freshly-flagged passages answered as the agent works.
- **Auto-drain loop guidance corrected — event, not timer** (`pages/report-annotation-loop.md`
  Cadence section, rewritten to three autonomy tiers). Field-tested finding: an in-session
  fixed-interval trigger (cron / `/loop 5m`) **does not fire** in an interactive agent
  session — there's no between-turn wall-clock scheduler — but an **event/completion wake
  channel does work** (the same one that reports a finished background task). So the live
  loop must be driven by a **file-change event**: a persistent watcher on `annotations.md`
  that **emits only when the `[pending]` count rises** (emit-on-rise — the agent's own drain
  writes lower the count, so they don't self-retrigger the loop), which wakes the agent to
  drain, then re-arms. Session-lived by nature (dies with the session — the right fit for
  interactive report investigation). True unattended draining instead needs an OS-level
  scheduler running the agent headless (cron → `claude -p`) with its own credentials, a
  least-privilege allowlist, and answer-only scoping. Also recorded: the
  `grep -c … || echo 0` double-count gotcha that silently breaks such a watcher.

## 2026-07-13

- **New tool `tools/annotate.py` — the report annotation loop.** A stdlib-only
  capture-and-serve tool: `python3 tools/annotate.py <report.html>` serves a render on
  `127.0.0.1` only (a local artifact, rule 10) inside a same-origin iframe with an injected
  overlay; the user highlights passages and attaches follow-up prompts, saved to an
  `annotations.md` beside the render. The tool applies **no AI** — no SDK, key, or model —
  so the AI harness stays a replaceable lens (`pages/plain-text-knowledge-graphs.md`): any
  agent drains the file, and swapping harness/model/provider changes neither the tool nor
  the file format. Highlights are non-destructive (CSS Custom Highlight API) and anchored by
  a text-quote selector (exact + prefix/suffix + nearest heading), so they re-attach by
  content and survive a re-render; a passage that vanishes surfaces as `orphaned`, never
  silently lost.
- **Fix — the report iframe rendered as a ~300×150 box.** The `#mzk-report` iframe was
  sized by `top/right/bottom/left` offsets with `width/height:auto`, but an `<iframe>` is a
  *replaced* element: those offsets don't stretch it and `auto` collapses to the intrinsic
  ~300×150. Now sized explicitly with `height:calc(100% - 46px)` and (drawer-open)
  `width:calc(100% - 360px)`. Reproduced in Firefox and Brave; surfaced on the loop's first
  live shakedown.
- **Drain contract in one home — `pages/report-annotation-loop.md`** (a new template-owned
  meta page): the mini-ingestion loop an agent runs over `annotations.md` (read pending →
  work → distill into `pages/` → record status + an `**Agent:**` line → journal → re-render
  → check). Linked from `pages/research-flow.md` ("Synthesizing outward" — the render's
  talk-back verb) and `pages/moc-meta.md`; the AGENTS `tools/` row points to the tool.
- **Two optional lenses over the file, never dependencies:** a Claude Code `/drain-report`
  skill (`.claude/skills/drain-report/` — a thin pointer to the contract, like `CLAUDE.md`
  is a thin shim), and a read-only MCP stdio interface (`annotate.py mcp` — a minimal
  hand-rolled JSON-RPC server, since the official SDK is a third-party dep — registered
  optionally per SETUP.md §5, defaulting to the latest render).
- **Ownership plumbing for the shipped skill:** `.claude/skills/` joins the SYNC
  Template-owned set (the guard's table parser picks up the new token, no manifest to
  maintain — rule 9); `.gitignore` ships `.claude/skills/` but keeps per-machine Claude
  state local (`.claude/*` + `!.claude/skills/`, mirroring the `raw/*` idiom).
- Rationale: a render was a one-way projection of the graph until now — this closes
  research → render → sharper research without leaving the plain-text substrate, and the
  genericity comes from the tool doing zero AI: the seam is a file, not an API.

## 2026-07-09 (later)

- **File-grain ownership replaces the two designated zones** (SYNC Ownership table).
  `pages/start-here.md` is now a **birth seed** — template-shipped at instantiation,
  instance-owned outright from then on (the `## Domains` index grows there; template-side
  edits reach only future instances; conflicts resolve keep-ours). The other
  template-shipped **meta pages move from shared-evolving to template-owned**: instances
  never edit their bodies — they annotate by *linking from their own notes*; backlinks
  are derived, so the connection surfaces without touching the shared file, and the
  in-file `## Sources` zone is gone. Shared-evolving shrinks to the four contract docs
  (`AGENTS.md`, `SYNC.md`, schema, `SETUP.md` body). Rationale: zones made ownership
  section-grained, which no tool can check; file-grain is machine-checkable, and the
  zones were solving a problem the link graph already solves.
- **`graph.py ownership` learned the new boundary.** The meta-page roster is resolved
  dynamically (ls-tree of the template ref, minus birth seeds — no maintained list,
  rule 9). Content byte-identical to the template ref is a **sync receipt**, never
  flagged — a pull-in-progress stays clean even with the pre-commit hook installed
  (fixes the mid-merge false positive an instance reported on 2026-07-09). A flagged
  roster page absent at the merge-base reports as **STEM-COLLISION** (the instance
  coined a stem the template now ships): rename the local note, then merge; collisions
  stay advisory even under `--strict`, since the authoring commit was innocent. Also
  hardened: the `template/HEAD` fallback now propagates to the roster/receipt diffs,
  and a failed receipt diff skips the filter loudly instead of blanking the candidate
  set.
- **`graph.py domains`** — derived domain lookup: frontmatter `domain:` lists → note
  count + MOC hub per domain; `domains <name>` lists that domain's notes. The MOC stays
  the curated layer; the mechanical index is derivable, so no enumeration can rot
  (rule 9). AGENTS' Domains section and `tools/` row point to it.

## 2026-07-09

- **Ownership guard — `graph.py ownership` enforces the template-owned boundary.** New
  subcommand that, in an instance (a repo with a `template` remote), flags any
  template-owned file (SYNC Ownership table) the instance authored locally — detected via
  `git diff` from the merge-base with `template/main`, so being un-pulled never
  false-positives, and birth divergences (`SETUP.md`, `README.md`) are structurally out
  of scope since they aren't template-owned. No-op in the template itself. Surfaces:
  - **advisory** inside the rule-7 `check` bracket (never changes `check`'s exit code);
  - **opt-in hard gate** via a shipped `tools/hooks/pre-commit`
    (`git config core.hooksPath tools/hooks` — SETUP);
  - an **AGENTS rule-7 clause**: in an instance, route generalizable improvements upstream
    (SYNC *Instance upstreams an improvement*), never author template-owned files locally.
  The template-owned path set is **parsed from the SYNC.md Ownership table** — the one
  normative home (rule 9), no duplicate manifest — failing loud if the parse yields zero
  paths. CI stays link-check only (a bare checkout has no `template` remote); the
  ownership-in-CI recipe is documented, not wired.
- **Gitignore Python bytecode** (`__pycache__/`, `*.pyc`): surfaced by the guard's own
  test — `graph.py` is now importable, so caches must never be committed and would
  otherwise trip the ownership guard as stray files under `tools/`.
- **New MUST rule 10 — never publish outward without authorization.** Renders
  (presentations, reports, HTML/PDF, slide decks) stay in `_generated/` or a location the
  user explicitly names; the agent must not push them, or any repo content, to
  Claude/Anthropic Artifacts or any other external destination without the user's
  explicit per-request authorization. `pages/research-flow.md` ("Synthesizing outward")
  points to it.

## 2026-07-08

- **Local-only privacy zones: `.private/` and `.personal-shared/`.** Two zones whose
  contents never enter git — each ships only an empty `.gitkeep` so a fresh clone shows
  the zone exists and is usable — documented in one home, the [AGENTS.md](AGENTS.md)
  Layout table:
  - `.private/` — the user's own notes; the agent must not read, open, or grep it
    without explicit per-request approval. Nothing readable ever ships, keeping the
    never-read rule absolute.
  - `.personal-shared/` — personal facts (name, measurements, preferences) that both the
    user and the agent may view and edit; the agent uses them to make answers concrete
    and keeps a top-level index in a local `.personal-shared/README.md` (gitignored,
    generated if absent). Never committed.
- **Introduced this `CHANGELOG.md` and split the done-log by kind (AGENTS rule 7):**
  template-system changes are recorded here; this repo's own knowledge work and
  maintenance stay in `journals/`. Before this, rule 7 sent *every* substantive change
  to a journal — which dropped template-development history into the instance-owned
  journal namespace, where it clashed with users' own dated entries on pull.
- **Made the zone model explicit** (AGENTS Layout preamble + a SYNC "gitignored ⇒
  instance-local" principle): the repo's folders sort along three independent axes —
  sync ownership, agent access, and durability — and any gitignored path is
  user-visible yet untouchable by upstream. Documents an existing guarantee (e.g.
  `_generated/presentations/`); no new directory.
- **`check` now brackets a session, not just ends it (AGENTS rule 7):** run
  `graph.py check` at the *start* of a task too — to refresh or materialize the
  gitignored `_generated/links.json` before working (notes may have been edited
  outside a checked session) — not only at done.
