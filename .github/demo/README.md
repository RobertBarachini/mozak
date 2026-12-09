# The README's demo: a small repo of its own

What the README's images show, kept as files so the images can be retaken rather than redrawn.
It is real research, done the way the template says research is done, in a throwaway instance
cloned from this template on 2026-12-08: sources captured, notes distilled from them, a
briefing rendered from the notes, and three questions asked of the briefing (written for the demo)
and answered.

| Folder | What it holds |
|---|---|
| `sources/` | The captures. Excerpts with locators only: this folder is public, and the sources are other people's work, so their full texts stay with them (each capture links its original). |
| `pages/` | The notes distilled from the captures, as the graph would hold them. |
| `2026-12-08-four-day-week/` | The rendered briefing (`index.html`, from `templates/report.html`) and its annotation threads (`annotations.md`). |

It is not part of this repo's graph: `graph.py` indexes the top-level `pages/`, `journals/` and
`sources/` only, so nothing here can collide with an instance's notes or show up in its
backlinks. It ships with `.github/`, which the template owns (SYNC.md).

## Look at it

```bash
python3 tools/annotate.py --root .github/demo serve .github/demo/2026-12-08-four-day-week/index.html
```

`--root` makes this folder the repo for the note viewer, so a note linked from the briefing or
from an answer opens beside it.

## Its claims

The briefing is dated: it states what the evidence said as of its date, and it is an example of
the method, not advice about working hours. Its notes would be corrected in place if the
evidence moved (AGENTS rule 8); the images taken of it would not, which is why they are retaken
from these files.
