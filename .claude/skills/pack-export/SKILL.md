---
name: pack-export
description: Build a self-contained knowledge pack, a folder the user will zip and send, from this knowledge repo for someone outside it (a relative, a colleague, or the agent they use). Use when the user asks to prepare, package, export or share notes, a strategy, a guide or a cheatsheet as a folder or zip for another person.
---

Build a knowledge pack. This skill is a thin Claude Code lens over an agent-agnostic
contract; the contract lives in `pages/mozak-knowledge-packs.md` (building, manifest, the
gate, clearing values) and the style in `pages/mozak-render-house-style.md`.

1. **Read both pages first**, then the notes the pack draws from. Ask who the reader is if the
   request does not say (their situation sets the assumptions the README states).
2. **Scaffold** with `python3 tools/pack.py init <slug> --title "…"` and write for the
   recipient, following the page's *Building one* steps: re-verify time-bound claims, distill
   anything new into `pages/` first, keep the pack self-contained.
3. **Gate** with `python3 tools/pack.py check <dir>` until it exits 0. For each `PERSONAL`
   finding, remove the value or, when it belongs in the pack, clear it in `<dir>.allow` as
   `public` or `personal`. Clearing a value as `personal` is the user's decision, never yours:
   ask. Run `pack.py strip <dir>` for image metadata.
4. **Show the user** every image and PDF the check lists under REVIEW, and the absolute path of
   the folder. Zip only when they ask: `python3 tools/pack.py zip <dir> --reviewed`.
5. **Journal** the pack and its source notes, and finish with `python3 tools/graph.py check`.
   Never send, upload or publish the pack anywhere (AGENTS rule 10): the user does that.

The pages are the source of truth. Do **not** restate the contract here; read them and follow
them, so this skill never drifts from them.
