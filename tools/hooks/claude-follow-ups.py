#!/usr/bin/env python3
"""Topic follow-ups as the conversation reaches them, for Claude Code (opt-in: SETUP §2).

One script for three hook events, so a topic follow-up (AGENTS rule 7) fires when its topic
comes up rather than only at the closing `check`:

  UserPromptSubmit  the user's message
  PostToolUse       the input of every tool call: notes read or edited, commands, searches
  Stop              the agent's final reply of the turn

The matching is graph.py's (`follow-ups --match` runs the same code). This file only maps
the hook's input to text, keeps per-session state in _generated/, and answers in the hook's
output format. It reads documented hook fields only, never the session transcript, whose
format Claude Code documents as internal.

An item fires only in a session it predates: one present at the session's first event, or
before an idle gap of REARM_GAP (a resumed conversation). So the session that wrote it never
trips it. Each item fires at most once per session. A hit in a subagent's tool call waits
for the main agent's next event, and a Stop hit while Claude is already continuing for a
stop hook waits too. Text about the follow-ups themselves (listing them, writing one) is not
matched. Any failure exits 0 with no output: a broken hook must never break a session.
Stdlib only (AGENTS `tools/` row).
"""

import importlib.util
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
STATE_DIR = "_generated/follow-up-sessions"  # gitignored, disposable (AGENTS `_generated/` row)
REARM_GAP = 6 * 3600   # seconds idle after which a session's later events count as a new conversation
KEEP = 30 * 86400      # seconds after which a session's state file is pruned
EVENTS = ("UserPromptSubmit", "PostToolUse", "Stop")


def load_graph():
    spec = importlib.util.spec_from_file_location("mozak_graph", Path(__file__).resolve().parent.parent / "graph.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def strings(obj):
    """Every string inside a tool input, depth first."""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from strings(v)


def event_text(data: dict) -> str:
    ev = data.get("hook_event_name")
    if ev == "UserPromptSubmit":
        return str(data.get("prompt") or "")
    if ev == "PostToolUse":
        return "\n".join(strings(data.get("tool_input")))
    if ev == "Stop":
        return str(data.get("last_assistant_message") or "")
    return ""


def read_state(path: Path):
    try:
        s = json.loads(path.read_text(encoding="utf-8"))
        return s if isinstance(s, dict) else None
    except (OSError, ValueError):
        return None


def write_state(path: Path, state: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def prune(state_dir: Path, now: float):
    """Delete this hook's own state files older than KEEP, one named file at a time."""
    for p in state_dir.glob("*.json"):
        try:
            if now - p.stat().st_mtime > KEEP:
                p.unlink()
        except OSError:
            pass


def render(ev: str, hits, g):
    body = "\n".join(f"  - on {g.anchors_label(it.anchors)} | {it.what}   (matched {g._via(rs)})"
                     for it, rs in hits)
    msg = (f"Topic follow-up fired ({g.FOLLOW_UPS}, AGENTS rule 7):\n{body}\n"
           "End your reply with a \"Follow-ups due\" section listing it. Act on it only if the "
           "user asks; once it is handled, delete its line and log the handling.")
    if ev == "Stop":
        return {"decision": "block", "reason": msg}
    return {"hookSpecificOutput": {"hookEventName": ev, "additionalContext": msg}}


def run(data: dict, root: Path = ROOT, now: float = None):
    """The hook's answer to one event, as the dict to print, or None to say nothing."""
    ev = data.get("hook_event_name")
    if ev not in EVENTS:
        return None
    g = load_graph()
    parsed = g.read_follow_ups(root)
    topics = {it.key: it for it in (parsed[0] if parsed else []) if it.topic}
    # State is kept even while there is nothing to watch: an item written later in this
    # session must find the session already started, or it would fire in the session that set it.
    now = time.time() if now is None else now
    now_dt = datetime.fromtimestamp(now, timezone.utc)
    sid = re.sub(r"[^A-Za-z0-9_-]", "", str(data.get("session_id") or "")) or "unknown"
    path = root / STATE_DIR / f"{sid}.json"
    state = read_state(path)
    if state is None:
        prune(root / STATE_DIR, now)
        state = {}
    armed = set(state.get("armed", []))
    if now - float(state.get("last", 0)) > REARM_GAP:  # the session's first event, or resumed after a gap
        armed |= set(topics)
    announced = set(state.get("announced", []))
    queued = {k: v for k, v in dict(state.get("queued", {})).items() if k in topics}

    text = event_text(data)
    if topics and text and not g.mentions_follow_ups(text):
        live = [it for k, it in topics.items()
                if k in armed and k not in announced and k not in queued and it.armed_by_date(now_dt)]
        if live:
            idx = g.topic_index(root)
            for w, reasons in g.watch_hits(g.build_watches(live, idx), text, (), idx["notes"]):
                queued[w.item.key] = reasons
    out = None
    in_main = not data.get("agent_id") and not (ev == "Stop" and data.get("stop_hook_active"))
    if in_main and queued:
        out = render(ev, [(topics[k], rs) for k, rs in queued.items()], g)
        announced |= set(queued)
        queued = {}
    write_state(path, {"armed": sorted(armed), "announced": sorted(announced),
                       "queued": queued, "last": now})
    return out


def main() -> int:
    try:
        data = json.load(sys.stdin)
        out = run(data) if isinstance(data, dict) else None
    except Exception:
        return 0
    if out:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
