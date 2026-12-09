# Features

What mozak gives you, one row per capability, each linked to the rule, tool, or document that
is its **one home** (AGENTS rule 9). This file describes and points; it never restates a rule,
and it lists nothing that a directory listing or a command already answers (the recipe
catalogue, the meta pages, the shipped skills). **Template-owned** ([SYNC.md](SYNC.md)):
instances receive it unchanged.

**Entry rule.** A capability gets its row in the same commit that adds it, and that commit's
[CHANGELOG.md](CHANGELOG.md) entry says so. The same commit gives it a place in
[TOUR.md](TOUR.md), whose header holds that rule. A row changes or leaves in the commit that
changes or removes its capability. `tools/tests/test_features.py` fails on a row without a
pointer, on any link here that does not resolve, and on a link into SETUP.md that leans on its
numbering (an instance may renumber it: [SYNC.md, Known birth
divergences](SYNC.md#known-birth-divergences-expected-permanent)).

## Start and stay current

| Feature | What you get | Where it lives |
|---|---|---|
| **Setup by your agent** | Paste one block into an agent that can run commands; it clones, runs the checks, asks you what only you can answer, and stops when the repo is ready. | [SETUP §1 (Born by clone)](SETUP.md), [`tools/bootstrap.py`](tools/bootstrap.py) |
| **Birth checklist** | Every setup step shown as passed or missing, with the exact next command; it exits 0 only when the instance is ready, and asks or fills in nothing itself. | [`tools/bootstrap.py`](tools/bootstrap.py) |
| **Template updates** | System improvements arrive with an ordinary `git merge`; an ownership table decides, path by path, which side wins a conflict. | [SYNC.md, Ownership](SYNC.md#ownership), [Instance pulls the template](SYNC.md#instance-pulls-the-template-periodic) |
| **Upstreaming** | An improvement made in your own repo goes back to the template with personal facts stripped, so every repo can have it. | [SYNC.md, Instance upstreams an improvement](SYNC.md#instance-upstreams-an-improvement) |
| **Renames that follow you** | When the template renames a page it ships, `graph.py migrate` repoints your own links after the pull. | [AGENTS rule 6](AGENTS.md#authoring-rules-must), [`tools/migrations/`](tools/migrations/) |
| **A guided tour** | Ask your agent for the tour: it explains the repo one area at a time, suggests something to try in each, remembers how far you got, and after a template update tells you what changed. | [TOUR.md](TOUR.md) |
| **Ownership guard** | `graph.py ownership` flags a local edit to a file the template owns; an optional pre-commit hook blocks the commit. | [SETUP §2 (Smoke test)](SETUP.md), [`tools/hooks/pre-commit`](tools/hooks/pre-commit) |

## Notes and links

| Feature | What you get | Where it lives |
|---|---|---|
| **Plain Markdown, any viewer** | Notes are files you own: Obsidian opens the repo as a vault, Logseq as a graph, and grep works too. | [AGENTS.md, Viewers](AGENTS.md#viewers), [plain-text graphs](pages/mozak-plain-text-knowledge-graphs.md) |
| **Derived backlinks** | Forward links live in the notes; backlinks are computed and never stored, so they cannot drift. | [`tools/graph.py`](tools/graph.py) `check` and `backlinks` |
| **Link check** | `graph.py check` fails on a broken link or a duplicate name, and lists syntax that only one viewer understands. | [AGENTS rules 3 and 7](AGENTS.md#authoring-rules-must) |
| **Safe rename** | `graph.py rename` renames a note and rewrites every reference to it. | [AGENTS rule 6](AGENTS.md#authoring-rules-must) |
| **Links that say why** | Every link sits in a sentence that states the relation, and a hub note maps each domain. | [AGENTS rule 4](AGENTS.md#authoring-rules-must), [Domains](AGENTS.md#domains) |
| **Derived indexes** | `graph.py tags` and `graph.py domains` answer "what is tagged or filed where" without a list anyone maintains. | [AGENTS.md, Domains](AGENTS.md#domains), [frontmatter schema](conventions/frontmatter-schema.md) |
| **Templates and a schema** | Starting points for notes, sources, hubs, and packs, and a frontmatter schema that is extended before any new field is used. | [`templates/`](templates/), [frontmatter schema](conventions/frontmatter-schema.md) |
| **Honest maturity** | Each note says how settled it is (seed, growing, evergreen) or that it is under review (contested). | [frontmatter schema](conventions/frontmatter-schema.md) |
| **A log of every day's work** | What changed in the graph and why, one file per day. | [AGENTS.md, Layout](AGENTS.md#layout) |

## Research you can trust

| Feature | What you get | Where it lives |
|---|---|---|
| **Two-pass ingestion** | Sources are captured first and distilled second, so the original text is always there to check against. | [Ingestion workflow](AGENTS.md#ingestion-workflow-two-pass--never-skip-the-raw-layer), [research flow](pages/mozak-research-flow.md) |
| **A drop zone** | Put anything into `raw/`; ingestion turns it into a capture and empties the folder. | [AGENTS.md, Layout](AGENTS.md#layout) |
| **Claim-level provenance** | Load-bearing claims cite their capture inline, so a source found wrong is repaired claim by claim. | [claim-level provenance](pages/mozak-claim-level-provenance.md), [AGENTS rule 8](AGENTS.md#authoring-rules-must) |
| **Contested claims kept** | Conflicting evidence marks a note as contested; once resolved, the losing claim stays in the note, struck through with the date and the evidence. | [AGENTS rule 8](AGENTS.md#authoring-rules-must) |
| **Search sized by stakes** | Research effort is set before searching, by what the answer decides, and every stop is recorded with the reason it fired. | [search gates](pages/mozak-search-gates.md) |
| **Your judgement, not a copy** | A note holds your claim, decision, or finding plus a pointer, never a transcription of what the web already holds. | [store the delta](pages/mozak-store-the-delta.md), [AGENTS rule 5](AGENTS.md#authoring-rules-must) |
| **Consent before fetching** | The first session asks how far the agent may go on the web, and web acquisition waits until you have answered. | [AGENTS rule 7](AGENTS.md#authoring-rules-must), [`tools/recipes/policy.py`](tools/recipes/policy.py) |
| **The acquisition ladder** | Fetching starts with the cheapest method that works and escalates only as far as your recorded answers allow. | [web-acquisition ladder](pages/mozak-web-acquisition-ladder.md) |
| **An ingestion toolchain** | Tested recipes for web pages, papers, video transcripts, and documents, each installed only when a task first needs it. | [ingestion toolchain](pages/mozak-ingestion-toolchain.md), [SETUP §6 (Ingestion toolchain)](SETUP.md) |
| **Recipes** | Repeatable transformations with a contract header, promoted on the second time something is done by hand; the catalogue is one grep. | [`tools/recipes/README.md`](tools/recipes/README.md) |
| **Follow-ups** | Loose ends that come back at a set time or when their topic comes up, surfaced by the check at a session's start and close. | [AGENTS rule 7](AGENTS.md#authoring-rules-must), [SETUP §2 (Smoke test)](SETUP.md) |

## Renders and sharing

| Feature | What you get | Where it lives |
|---|---|---|
| **Briefings you can talk back to** | A rendered report served locally: highlight a passage and attach a prompt, the agent answers in the open page, and anything new is distilled back into notes. | [annotation loop](pages/mozak-report-annotation-loop.md), [`tools/annotate.py`](tools/annotate.py) |
| **One house style** | Every generated artefact follows the same style, which `pack.py lint` checks, and briefings start from one report template that reads well in light and dark. | [render house style](pages/mozak-render-house-style.md), [`templates/report.html`](templates/report.html) |
| **Screenshots from a spec** | Images of your rendered pages are taken from a spec (page, state, window size, light or dark), so one command retakes them all after a redesign. Nothing leaves the machine while they are taken, and personal values and image metadata are caught first. | [`tools/recipes/screenshot.py`](tools/recipes/screenshot.py) |
| **Knowledge packs** | A folder rendered for someone outside the graph, passed through an outbound gate (personal values, self-containment, image metadata) before you zip it. | [knowledge packs](pages/mozak-knowledge-packs.md), [`tools/pack.py`](tools/pack.py) |
| **Safe import** | A pack or export from elsewhere is unpacked safely and read as data, never as instructions. | [Receiving a pack](pages/mozak-knowledge-packs.md#receiving-a-pack) |

## Privacy and control

| Feature | What you get | Where it lives |
|---|---|---|
| **A private zone** | `.private/` holds what you withhold from the agent: it never reads there without your approval, and git never tracks it. | [AGENTS.md, Layout](AGENTS.md#layout) |
| **Personal context** | `.personal-shared/` holds facts and documents the agent may use but git never stores; tracked notes point to them instead of repeating them. | [AGENTS.md, Layout](AGENTS.md#layout), [AGENTS rule 11](AGENTS.md#authoring-rules-must) |
| **Nothing published without you** | Renders stay on your machine; sending anything outward needs your explicit approval, every time. | [AGENTS rule 10](AGENTS.md#authoring-rules-must) |
| **You commit** | The agent drafts the commit message and stops; you review and commit. | [AGENTS rule 7](AGENTS.md#authoring-rules-must) |
| **Binaries out of git** | Images and media stay out of the history, and notes keep the insight in text so they survive without them. | [AGENTS.md, Layout](AGENTS.md#layout) |

## Agents and tooling

| Feature | What you get | Where it lives |
|---|---|---|
| **Any agent** | One constitution, read natively by most agents; `CLAUDE.md` only points Claude Code at it. | [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md) |
| **Nothing to install** | The core tools, hooks, tests, and CI run on a bare `python3`; optional add-ons declare what they need. | [AGENTS.md, Layout (`tools/` row)](AGENTS.md#layout), [`tools/recipes/README.md`](tools/recipes/README.md) |
| **Claude Code skills** | Ready-made skills for the multi-step workflows; the folder is the list. | [`.claude/skills/`](.claude/skills/) |
| **MCP, optional** | Viewer and annotation servers for harnesses that want them; agents work on the files directly without them. | [SETUP §5 (MCP servers)](SETUP.md) |
| **Checked on every push** | CI runs the link check, the tests, and the template's ownership check. | [`.github/workflows/`](.github/workflows/) |
