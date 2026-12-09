# Tour

The agent's script for showing someone what this repo does, one level at a time. People can
read it too, but it is written for the agent giving the tour. **Template-owned**
([SYNC.md](SYNC.md)): instances receive it unchanged.

**What it covers, and the rule that keeps it whole.** Each area below is a section of
[FEATURES.md](FEATURES.md), with prompts the user can try. A prompt's *Shows* line names the
FEATURES rows it demonstrates, in their exact words, and every row appears in at least one
*Shows* line: a capability lands with its place here, and `tools/tests/test_tour.py` fails
when one is missing. Like FEATURES, the tour describes and points. The rule behind a feature
is read from its home and never restated here (AGENTS rule 9).

## How to give the tour

**When.** Give it when someone asks for the tour, asks what the repo can do, or asks what is
new. Offer it once in the first session after setup, then never push it again.

**One level at a time.** Stop after each level and ask before going on. Someone shown
everything at once remembers nothing, and someone shown too little does not know what to ask.

1. **One sentence:** an LLM wiki the agent builds and maintains, in plain Markdown the user
   owns.
2. **The map:** the six areas below, one line each, then ask which to open.
3. **One area:** its sentence, its prompts with what each one shows, and what to look at.
   Then offer another area or the map.
4. **The rule behind a feature, on request:** follow the feature's link in FEATURES.md and
   explain it from there.

**Prompts are real requests.** A prompt the user runs is ordinary work in their repo, under
every rule: a fetch waits for the consent check (AGENTS rule 7), and a new note passes the
admission test (rule 5). If the user only wants to see what would happen, describe it
instead of doing it. Where `git remote` lists no `template` remote, which is the template
itself or a clone not yet set up (the test `tools/bootstrap.py` uses), always describe and
never run: the template holds the system and never anyone's notes, and a clone is set up
first (SETUP.md).

**Examples come from the template's own pages and tools,** never from the user's notes.
Showing their own graph is deferred until this version has been tried in a real first
session ([ROADMAP.md](ROADMAP.md)).

**Speak the user's language.** Their personal context in `.personal-shared/` says which.
Translate the prompts rather than quoting them in English.

**Progress.** Keep it in `.personal-shared/tour.md`, created on first use and listed in that
zone's README: the level reached, each area seen with its date, and the newest CHANGELOG entry
the user has been shown, by its date heading and the bold words it opens with. A later tour
resumes from there instead of starting over.

**What's new.** After a template sync ([SYNC.md](SYNC.md), the pull ritual), or when asked,
read the [CHANGELOG.md](CHANGELOG.md) entries above the one the progress file records. The
CHANGELOG runs newest first within a date too, so an entry added later on the same date sits
above it and is not missed. If the progress file names no entry, or its entry is gone, read
the entries under later date headings instead. Tell the user, in plain words, only what
changes for them: a new capability or a changed habit, not internals. Name the area each one
belongs to, then record the newest entry. With no progress file, give the tour instead: a
first tour records the CHANGELOG's newest entry, so what's new starts from there.

## Start and stay current

**In one sentence:** the agent sets the repo up for you, and template improvements arrive
without touching your notes.

**Try asking:**

- *"Is this repo set up properly?"*
  - Shows: **Birth checklist**, **Setup by your agent**
- *"Pull the latest template and tell me what's new."*
  - Shows: **Template updates**, **Renames that follow you**, **A guided tour**
- *"I improved a recipe here. How does that get back to the template?"*
  - Shows: **Upstreaming**, **Ownership guard**

**See it:** `python3 tools/bootstrap.py` prints the setup checklist, and
[SYNC.md](SYNC.md) holds the table that decides, path by path, whose side wins a merge.

## Notes and links

**In one sentence:** your notes are plain files you own, and every link between them says
why it is there.

**Try asking:**

- *"Note that I've decided to switch electricity supplier, and why."*
  - Shows: **Links that say why**, **Templates and a schema**, **Honest maturity**, **A log of every day's work**
- *"What do I have on this topic, and what links to it?"*
  - Shows: **Derived backlinks**, **Derived indexes**
- *"Rename that note to something clearer."*
  - Shows: **Safe rename**, **Link check**
- *"Can I read all this in Obsidian?"*
  - Shows: **Plain Markdown, any viewer**

**See it:** `python3 tools/graph.py backlinks mozak-store-the-delta` lists every note that
links to [that page](pages/mozak-store-the-delta.md), computed on the spot, and
`python3 tools/graph.py check` is the link check.

## Research you can trust

**In one sentence:** research is captured before it is summarised, so every claim can be
traced back to the source it came from.

**Try asking:**

- *"Research whether a heat pump pays off in my flat, and keep the sources."*
  - Shows: **Two-pass ingestion**, **Claim-level provenance**, **Search sized by stakes**, **Your judgement, not a copy**, **Consent before fetching**, **The acquisition ladder**
- *"I've put a PDF and a YouTube link in raw/. Take them in."*
  - Shows: **A drop zone**, **An ingestion toolchain**, **Recipes**
- *"This article contradicts my note. Which one is right?"*
  - Shows: **Contested claims kept**
- *"Remind me to look at this again in March."*
  - Shows: **Follow-ups**

**See it:** [claim-level provenance](pages/mozak-claim-level-provenance.md) explains why
claims cite their capture, and the [search gates](pages/mozak-search-gates.md) show how much
searching a question gets.

## Renders and sharing

**In one sentence:** the agent turns notes into briefings you can talk back to, and into
folders you can give to someone else.

**Try asking:**

- *"Turn what we have on this into a briefing I can comment on."*
  - Shows: **Briefings you can talk back to**, **One house style**
- *"Take screenshots of this briefing with the annotation drawer open, light and dark."*
  - Shows: **Screenshots from a spec**
- *"Package my notes on this for a friend, as a folder I can send."*
  - Shows: **Knowledge packs**
- *"Someone sent me this zip of their notes. What's in it?"*
  - Shows: **Safe import**

**See it:** [the annotation loop](pages/mozak-report-annotation-loop.md) and
[knowledge packs](pages/mozak-knowledge-packs.md).

## Privacy and control

**In one sentence:** you decide what the agent reads, what git keeps, and what leaves your
machine.

**Try asking:**

- *"Where should my payslips go, and who gets to see them?"*
  - Shows: **A private zone**, **Personal context**, **Binaries out of git**
- *"Put this report online for me."* (The agent asks first, every time.)
  - Shows: **Nothing published without you**
- *"Commit what we did today."*
  - Shows: **You commit**

**See it:** the `.private/` and `.personal-shared/` rows of the
[layout table](AGENTS.md#layout), and rules 10 and 11 in [AGENTS.md](AGENTS.md#authoring-rules-must).

## Agents and tooling

**In one sentence:** any agent can maintain the repo, and the core needs nothing installed.

**Try asking:**

- *"Can I use this with a different agent?"*
  - Shows: **Any agent**, **Claude Code skills**
- *"What do I need to install?"*
  - Shows: **Nothing to install**, **MCP, optional**
- *"How do I know the repo's tools still work?"*
  - Shows: **Checked on every push**

**See it:** `python3 -m unittest discover -s tools/tests` runs the same tests CI runs, on a
bare `python3`.
