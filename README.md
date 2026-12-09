<div align="center">

<img src=".github/mozak.png" alt="mozak logo, a circuit-maze brain" width="420">

# mozak

**An LLM wiki your agent builds and maintains, in plain Markdown you own.**

*Built to last: claims you can trace to their sources, template updates you merge without
touching your notes, and core tools that need nothing installed. Readable in Obsidian,
Logseq, or any editor, and maintained by any agent.*

[![check](https://github.com/RobertBarachini/mozak/actions/workflows/check.yml/badge.svg)](https://github.com/RobertBarachini/mozak/actions/workflows/check.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Source of truth](https://img.shields.io/badge/source_of_truth-plain_Markdown-ec4899.svg)](AGENTS.md)
[![Backlinks](https://img.shields.io/badge/backlinks-derived%2C_never_stored-9f2b68.svg)](AGENTS.md)
[![Core tooling](https://img.shields.io/badge/core_tooling-stdlib_only-black.svg)](tools/)

[Hand it over](#-hand-it-to-your-agent) ·
[Highlights](#-highlights) ·
[What to ask](#-what-people-ask-it) ·
[What this is](#what-this-is) ·
[Orientation](#-orientation) ·
[One loop, end to end](#-one-loop-end-to-end) ·
[Why](#-why)

</div>

---

| | |
|---|---|
| **What** | A research memory your agent keeps for you: plain Markdown notes you own, linked into a graph, readable by any tool. |
| **How** | You don't set it up, your agent does. Paste one block into it (next section) and talk to it two minutes later. |
| **Why** | Notes that outlive every app, an agent that does the upkeep, and a record you can trace claim by claim. |

<div align="center">

<picture>
<source media="(prefers-color-scheme: dark)" srcset=".github/mozak-hero-dark.png">
<img src=".github/mozak-hero-light.png" alt="A note titled 'A four-day week has held output, not raised it', opened beside the annotation thread whose answer links to it" width="860">
</picture>

<em>A note opened from the agent's answer beside it: every underlined link is another note or
a source capture. From the demo that ships with the template, a briefing on whether a four-day
week raises output, as of 2026-12; <a href="#-one-loop-end-to-end">the walkthrough</a> opens it
with one command.</em>

</div>

## 🤝 Hand it to your agent

Copy the block below (the button in its corner) and paste it into any agent that can run
commands: Claude Code, Codex, Cursor, Gemini CLI, or another. The block tells it where the
rules live.

```text
Set up a personal knowledge repo for me from the mozak template. Follow these steps
exactly, in order. Ask me before anything that needs my input, and never invent an
answer for me.

1. Clone https://github.com/RobertBarachini/mozak.git into a folder named as I say
   (default: mybrain), then work inside it.
2. Read AGENTS.md (the rules) and SETUP.md (the procedure). They win over this message.
3. Run `python3 tools/bootstrap.py`. It checks the setup and prints what is still
   missing, with the exact command for each item. Do what it says and re-run it until
   it reports ready.
4. Whenever it prints questions, ask me each one with its options explained, then
   record my answer the way it says. That covers the web-acquisition consent and my
   personal context in .personal-shared/ (how to address me, locale, preferences,
   whether this machine is mine). Those answers are mine to give, never yours to
   guess, and any of them may be "skip".
5. Rewrite README.md and pages/start-here.md so they describe MY repo from what I
   told you, write the first journals/ entry, run `python3 tools/graph.py check`,
   draft a commit message, and stop. I commit.

Finish by telling me: "Ready. Open <folder> in your agent and ask it for the tour,
or to research something."
```

What happens next: it clones into a folder you name, installs nothing, runs the checks, asks
you a few questions it will never answer for you, and says **Ready**. About two minutes. Then
ask it for the tour, which shows one area at a time with something to try in each, or start
from [what people ask it](#-what-people-ask-it), the openers one instance started with.

> [!TIP]
> **Not sure what to do, or how?** Ask your agent, in your own words. For example:
>
> - *"What can I do with this?"*
> - *"How do I add this article?"*
> - *"How do I turn what we found into a presentation?"*
> - *"How do I ask follow-up questions about it, and will you answer them on your own?"*
> - *"Why did you link these two notes?"*
>
> It reads the repo's rules at the start of every session and knows where each feature is
> documented, so you never need to learn a command first.

No agent that can run commands yet? Do the first step yourself,
`git clone https://github.com/RobertBarachini/mozak.git mybrain`, then open the folder in one
that can, and paste the block. Clone rather than pressing GitHub's *"Use this template"*
button: it copies files with an unrelated history and no `template` remote, which severs the
ancestry the [SYNC.md](SYNC.md) pull ritual depends on ([SETUP.md](SETUP.md) §1, Born by clone).

## ✨ Highlights

- **Your agent does the upkeep.** Paste one block into Claude Code, Codex, Cursor, Gemini CLI,
  or another agent; it sets the repo up and keeps it linked, checked, and logged.
- **Claims you can trace.** Load-bearing claims cite the source they came from, and a claim
  proven wrong stays in the note, struck through with the date and the evidence.
- **Updates that never touch your notes.** Your repo pulls system improvements from the
  template with an ordinary `git merge`, and an ownership table says which side owns each file.
- **Nothing to install.** The core tools run on a bare `python3`; optional add-ons declare what
  they need and install only when you want them.
- **Any viewer.** Plain Markdown with wikilinks, readable in Obsidian, Logseq, VS Code, or plain
  `grep`. Backlinks are derived, never stored.
- **Loose ends that come back.** Ask it to pick something up after a date, or the next time a
  topic comes up; the check at the start or close of a session brings it back once.
- **Private by design.** A private folder the agent never reads without your say-so, a personal
  one git never tracks, and nothing published without your explicit approval.
- **Research you can talk back to and hand on.** Briefings you annotate in the browser while
  the agent answers live, and knowledge packs you can give to someone else, checked before
  they leave.

Every feature, each linked to the rule or tool that defines it: **[FEATURES.md](FEATURES.md)**.

## 💡 What people ask it

Openers from one instance's first five months:

- *"Research long-horizon passive investing for my country and tax situation. Verify every tax figure against primary law, then brief me."*
- *"Set up a coding agent that runs entirely on my own hardware, with no calls to any provider, and test that nothing leaks."*
- *"Read this contract: which clauses are actually enforceable, and what does each side owe when it ends?"*
- *"A repeatable yearly health baseline for someone my age: which tests earn their place, which to refuse, what to track at home."*
- *"A new open model came out today. Is it better than the one I run? Trust independent evaluations over the vendor's, and re-check once the engine fixes land."*

<details>
<summary>Thirteen more</summary>

- *"Can I start a side business while I keep my day job? Check my employment contract against the law and recent court rulings, tell me what must happen before I register, and set up how I track leads."*
- *"Get local control of this air conditioner without its cloud. Rank the paths and write the protocol down."*
- *"A security advisory just named the web server behind my home proxy. Am I exposed, and has the fix reached the image I run?"*
- *"An article says my smart TV records everything I watch. Check it against the original research, then tell me which switch actually stops it."*
- *"A new document-reading model claims top scores. Test it on real pages, scored against their own text, before I trust it."*
- *"Is the next version of my fitness tracker coming? Check the regulator's filings, not the rumours."*
- *"Turn the investing strategy we worked out into a pack a relative can follow on their own, with a section for their agent."*
- *"Why did syncing between my phone and PC degrade to silence? Find the cause and store what we learned."*
- *"Read my body-composition scale and fitness band directly, without the vendor app, so the measurements land in my own files."*
- *"Get my old music projects playing again on Linux, with the plugins and samples from my old PC, and keep them working offline."*
- *"Map who owns the food brands on a supermarket shelf: which labels share a parent, how that consolidated over time, and what it means for price and choice."*
- *"How do open-source projects actually get found? Research it, then plan how mine grows without paid promotion."*
- *"Every winter my boots lose their shape, run cold or leak within a year. Find out what actually lasts, army boots included."*

</details>

And they compound: each question starts from what the earlier ones captured, verified, and
linked, so nothing said here goes into the void when the tab closes. Every load-bearing claim
cites the source it came from; [one loop, end to end](#-one-loop-end-to-end) shows a real run.

## What this is

*Mozak* ("brain") is a **template for agent-maintained, program-agnostic knowledge graphs**,
the kind of system now often called an LLM wiki. Plain Markdown is the single source of truth;
every tool (Claude Code, other agents, Obsidian, Logseq, grep) is a replaceable lens. Forward
links are double-bracket wikilinks in note bodies; **backlinks are derived, never stored**
(`python3 tools/graph.py check` materialises `_generated/links.json`; plain grep works too).

This repo is the **template**: the constitution, schema, note templates, link tooling, and the
meta-domain pages that document the system. Living **instances** (your actual knowledge bases)
are born from it and stay connected, pulling system updates down and upstreaming generalisable
improvements, per the contract in [SYNC.md](SYNC.md). The by-hand path (clone, attach the
template as upstream, smoke-test) is [SETUP.md](SETUP.md) §1–§3, Born by clone through Make it
yours; `python3 tools/bootstrap.py` walks the same steps as a checklist.

## 🧭 Orientation

| Who | Where |
|---|---|
| 🧑 Humans | [pages/start-here.md](pages/start-here.md), the root map of content |
| 🤖 Agents | [AGENTS.md](AGENTS.md), the constitution (Claude Code loads it via [CLAUDE.md](CLAUDE.md)) |
| ✨ Everything it does | [FEATURES.md](FEATURES.md), each feature linked to the rule or tool that defines it |
| 🗺️ A guided tour | ask your agent for the tour: [TOUR.md](TOUR.md) is its script, one area at a time |
| 🔬 A worked example | [.github/demo/](.github/demo/), a small research repo with its briefing and answered threads: the one the images show |
| 🔧 Ops | [SETUP.md](SETUP.md) · [SYNC.md](SYNC.md) · [CHANGELOG.md](CHANGELOG.md) · [ROADMAP.md](ROADMAP.md) |
| 🤔 Why it's shaped this way | the meta pages: design rationale, lineage, research flow |

> Designed 2026-07 from an adversarially verified deep-research run over the agentic-PKM
> landscape (MCP servers, evergreen notes, Zettelkasten and digital-garden methodology,
> Logseq-versus-Obsidian authoring trade-offs); the rationale lives in-graph under the `meta`
> domain.

## 🔬 One loop, end to end

What a working session looks like, shown on the demo in [.github/demo/](.github/demo/). It was
researched on 2026-12-08 in a throwaway instance cloned from this template, the way any instance
researches, then copied here, so the files behind every image ship with the template. Each step
links to the page that owns the convention; this section shows, the meta pages define.

> **The question:** *Does a four-day week raise output?*

1. **Gather → capture.** Nine sources land as `sources/` captures with provenance frontmatter
   and locators: the UK, German and Icelandic trial reports, a 141-organisation study, a
   state audit, a systematic review, two economics papers on working hours, and the press
   release behind the most quoted figure, per the
   [ingestion workflow](AGENTS.md#ingestion-workflow-two-pass--never-skip-the-raw-layer).
2. **Trace the famous number.** Microsoft Japan's 40% is followed back to its source: one month
   of sales per employee, which the company withdrew as a trial result eight days after
   publishing it. Per [claim-level provenance](pages/mozak-claim-level-provenance.md), the
   claim stays in the note, struck through with the date and the evidence, so it is never
   argued again.
3. **Distil → link.** Six notes and a hub. The main note's title states the best current
   understanding, *"A four-day week has held output, not raised it"*, and every wikilink says
   why it is there. Only what passes the [admission test](pages/mozak-store-the-delta.md)
   becomes a note, and `graph.py check` exits 0.
4. **Render.** A briefing from [templates/report.html](templates/report.html): a bottom line,
   numbered sections, cited claims, the key ones marked as holding, unshown or withdrawn, and an
   as-of chip. It is written to `_generated/presentations/`, local and disposable
   ([research flow](pages/mozak-research-flow.md)): every insight in it lives in `pages/`
   first, and publishing is a separate, explicitly authorised act (AGENTS rule 10).
5. **Talk back to it.** `python3 tools/annotate.py <report>` serves the briefing with an
   [annotation overlay](pages/mozak-report-annotation-loop.md): highlight a passage, ask about
   it, and the agent's answer appears in the open page. The render is plain, self-contained
   HTML, so this works in any browser, an editor's built-in one included.
6. **Close the loop.** All three questions asked of the demo were answered by pointing at notes
   the graph already held, which is the diagnostic win: no gaps, nothing new to distil. An
   answer that carries something new is verified and distilled back, and its thread moves from
   `answered` to `distilled`. A session ends with a journal entry, a final `check` and a
   drafted commit; the human reviews and commits.

Open the demo yourself, from a clone, with nothing installed:

```bash
python3 tools/annotate.py --root .github/demo serve .github/demo/2026-12-08-four-day-week/index.html
```

<div align="center">

<picture>
<source media="(prefers-color-scheme: dark)" srcset=".github/mozak-briefing-dark.png">
<img src=".github/mozak-briefing-light.png" alt="The rendered briefing: a headline, an as-of chip, a bottom-line box with three cited points, and the first numbered section">
</picture>

<em>The briefing as the render leaves the agent: a bottom line first, each point cited, and an
as-of chip that says when it was true.</em>

<br><br>

<picture>
<source media="(prefers-color-scheme: dark)" srcset=".github/mozak-drawer-dark.png">
<img src=".github/mozak-drawer-light.png" alt="The briefing served by tools/annotate.py with the annotation drawer open: highlighted passages beside their answered threads">
</picture>

<em>Served by <code>tools/annotate.py</code> with the drawer open: highlighted passages carry
their questions and answers, and status chips (<code>pending → answered → distilled</code>)
change live as the agent works through the queue.</em>

<br><br>

<picture>
<source media="(prefers-color-scheme: dark)" srcset=".github/mozak-struck-claim-dark.png">
<img src=".github/mozak-struck-claim-light.png" alt="A note opened in the overlay, its 'Claims struck' section showing the 40% claim struck through with the date and the refuting note, beside the thread that asked where the figure came from">
</picture>

<em>A claim proven wrong stays in its note, struck through with the date and the note that
refutes it. Click a linked note and it opens rendered in place, with <code>← Report</code>,
<code>← Back</code> and a raw view, while the thread stays alongside.</em>

</div>

> [!NOTE]
> The demo is dated: it states what the evidence said as of 2026-12 (note the *"As of 2026-12 ·
> verify before acting"* chip). It shows the method and is not advice about working hours. The
> notes would be corrected in place if the evidence moved (rule 8); the images are retaken from
> the same files with one command, from [.github/screenshots.toml](.github/screenshots.toml).

<details>
<summary><strong>One exchange from the demo's threads</strong></summary>

> **Prompt:** Is the 35% wrong, then? It's the number I keep seeing quoted.
>
> **Agent:** Not wrong, but it answers a different question. It compares revenue during the
> trial with an earlier six-month period, across 24 of the 61 companies, and the report gives
> no test of whether the rise is more than noise. Measured from the start of the trial to its
> end, revenue rose 1.4%. Neither figure is output per hour. The detail is in
> [four-day-week-and-output](.github/demo/pages/four-day-week-and-output.md).

Most exchanges end like this: the right outcome is usually a pointer into the graph, not a new
note. That is [store the delta](pages/mozak-store-the-delta.md) working as intended.

</details>

## 🧠 Why

I've always wanted to systematically gather, organise, categorise, and retrieve
knowledge. After years of research, abstraction-building, and trial and error, I
landed on outliner tools - especially Logseq, which kicked off my interest in
outliners, ontology, epistemics, and everything adjacent. The problem I kept
hitting, even while following solid, established frameworks, was **retrieval and
drift**: knowledge went in, but finding it later - and keeping it true - didn't
scale.

From the first LLMs onward I wanted to leverage them for retrieval and for
synthesising knowledge into actionable insight. I started theorising about their
potential when OpenAI's early closed programming demos appeared, and first put
them to the test in my
[master's thesis](https://repozitorij.uni-lj.si/IzpisGradiva.php?id=165469&lang=eng) -
mining news coverage of the global chip shortage, iteratively expanding search
terms, and tracking occurrence trends as early-warning signals, with LLMs proposed
as the analysts inside the alert system. But only recently has the ecosystem
matured enough for agents to act as the brain of a full, end-to-end integrated
research system - one that builds and maintains the second brain rather than
merely querying it.

This repository is my current iteration of that attempt: a system for knowledge
synthesis with a thin ontology and thick epistemics - and a meta-tool meant to
evolve into ever more integrated systems for human knowledge augmentation.

---

*Read this far? The next step is the same as the first: [hand it to your agent](#-hand-it-to-your-agent).*
