---
title: Render house style — what a generated artifact must look like
aliases: [render-house-style]
type: note
domain: [meta]
tags: [workflow]
created: 2026-12-06
updated: 2026-12-08
status: seed
---

# Render house style — what a generated artifact must look like

A render is the only part of this system a stranger ever sees. Everything else in the repo is
plain Markdown addressed to its owner and to agents; a render under `_generated/` is opened
on a screen, shown across a desk, exported to PDF and sent, or, as a
[[mozak-knowledge-packs|knowledge pack]] in `_generated/packs/`, handed to someone else entirely. That difference in
audience, and nothing about the file format, earns renders a style the graph itself does not
have. This page is the normative home for that style (AGENTS rule 9); `python3 tools/pack.py
lint <render>` enforces it, and a render is not done until it exits 0.

## The rules

**No em-dashes in text a reader sees.** Use commas, parentheses, semicolons or colons, or
restructure the sentence. The reason is social, not typographic: many readers now treat
em-dash-heavy prose as a marker of machine authorship and discount the content for it, so the
punctuation costs credibility the substance then has to win back. HTML entities count
(`&mdash;`); text inside `<script>`, `<style>` and HTML comments does not. `--strict` also flags
a spaced en-dash, the substitute people reach for, which reads the same way; it is off by
default because an en-dash in a numeric range is legitimate.

**Scope: visible product only.** Renders, packs, and anything drafted for someone else to
receive. The graph is exempt, deliberately: `pages/`, `journals/`, `sources/` and the
constitution use em-dashes freely, because their audience is the owner and the agents reading
them, and a rule that reached them would demand rewriting the whole repo for nothing. The line
is drawn by audience, not by file type.

**Outbound links open in a new tab and carry `rel="noopener"`.** A render is a reference
document read in passes; a link that navigates the page away discards the reader's position and
any state the page holds. So every `http`, `https` or `mailto` href in HTML takes
`target="_blank" rel="noopener noreferrer"`. The `rel` half is a security requirement: without
it the opened page receives a `window.opener` handle and can send the original tab elsewhere
(reverse tabnabbing). Browsers now imply `noopener` for `_blank`, but a render opened as a local
`file://` in an embedded or older browser does not reliably inherit that, and the explicit
attribute is what makes the intent reviewable.

**In-page and relative links must not open a new tab.** A contents link to `#section-4`, or a
link to a sibling file, spawning a tab is a defect, not compliance. The rule covers outbound
schemes only, and the linter enforces exactly that scope.

## The report template

`templates/report.html` gives these rules a look, so briefings stop being styled from scratch:
the answer first (a title that states it, a dek, a bottom-line box), an as-of chip that scopes
time-bound claims (AGENTS rule 5c), citations beside the claims they carry (rule 8), status
pills for claims that hold, are contested or were refuted, and the notes the render was built
from in its footer. It is self-contained (system fonts, no scripts, nothing fetched), follows the
reader's light or dark setting, and prints. The template is a starting point, not a rule: a
render may look otherwise and still pass, because the rules above are what `lint` checks.

## Why a linter rather than a habit

`graph.py check` walks the graph and never opens `_generated/`, by design: derived artifacts are
not source of truth and have no place in the link index. No existing gate can therefore see a
render, and a style rule for renders is unenforceable unless something else looks. `pack.py
lint` is that something for every render; `pack.py check` runs the same rules as part of the
fuller gate a pack passes before it leaves. It complements [[mozak-report-annotation-loop]]:
the annotation loop is how a person talks back to a render, the linter holds the render to a
standard before anyone sees it.

## Sources

- Proposed by an instance owner on 2026-08-29 after reading a generated playbook, extending a
  rule the owner already applied to third-party correspondence; staged in that instance and landed
  here with the knowledge-pack gate on 2026-12-06. The new-tab and `noopener` behaviour is the
  documented semantics of `target="_blank"` and `rel="noopener"` in the HTML standard.
