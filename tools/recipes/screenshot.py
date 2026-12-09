#!/usr/bin/env -S uv run --quiet --script
# recipe: screenshot
# input:  a TOML spec: local pages, the state to put each in, a viewport and a colour scheme
# output: one PNG per shot, metadata stripped: .github/ in the template, assets/ in an instance, or --out DIR
# needs:  uv (resolves playwright); a Chromium: Playwright's own, the newest in its cache, or $MOZAK_CHROMIUM
# usage:  uv run tools/recipes/screenshot.py SPEC [--only NAME] [--out DIR] [--allow FILE] [--list]

# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright>=1.62,<2"]
# ///
"""Screenshots of the repo's own pages, retaken from a spec instead of by hand.

An image taken by hand goes stale with the page it shows, and nobody remembers the window
size, the open drawer or the scroll position that made it. The spec keeps all of that, so
after a redesign one command takes every image again.

The spec is TOML. Every key but `name` and `page` (or `url`) is optional, and `[defaults]`
sets any of `viewport`, `scale`, `scheme`, `locale`, `full_page`, `serve` and `root` for every
shot:

    [defaults]
    viewport = [1280, 640]     # CSS pixels
    scale = 2                  # device pixel ratio: a 1280-wide shot is 2560 pixels wide
    scheme = "light"           # "light", "dark", or ["light", "dark"] for one of each

    [[shot]]
    name = "annotation-drawer"           # the file: <out>/annotation-drawer.png
    page = "_generated/presentations/2026-12-08-sample/index.html"
    serve = "annotate"                   # through tools/annotate.py: the drawer, the note viewer
    steps = [
      { click = "#show-details" },       # put the page in the state the image shows
      { wait = ".details" },
      { scroll = "#results", frame = "#mzk-report" },   # inside the report annotate serves
    ]
    clip = "#mzk-drawer"                 # only this element (default: the viewport)
    full_page = false                    # true: the whole scrollable page

A step is one action: `click`, `hover`, `wait` (until visible), `scroll` (into view) or
`fill` (with `text`), each naming a CSS selector, or `press` naming a key. `frame` names the
iframe a step acts in. `page` is a file in this repo, never under `.private/`; `url` is a
page something on this machine already serves (loopback only). `serve = "annotate"` starts
tools/annotate.py for the page, which creates an empty `annotations.md` beside it if there
is none, as serving always does; `root` names the folder it treats as the repo, whose
`pages/` the note viewer opens (default: this repo; the README's demo is a small repo of its
own under `.github/demo/`). A list `scheme` writes `<name>-light.png` and
`<name>-dark.png`. `locale` defaults to en-GB, the time zone is UTC, motion is reduced and
animations are stopped, so a retake differs only where the page did.

Every shot passes three checks before it is written:

* **Nothing leaves the machine.** Requests to any host but this one are blocked, and the
  browser resolves no host but this one, IP addresses included, so a page cannot fetch,
  track or report while it is photographed. Blocked requests are listed: a render is self-contained
  (pages/mozak-render-house-style.md), so one that reaches out needs fixing.
* **The page text passes the outbound gate's personal-values check**: tools/pack.py's own
  index of `.personal-shared/` and its own grading, over the visible text of every frame
  and the values of form fields. A value graded an error stops the shot. `--allow FILE`
  clears values, in the pack gate's `.allow` format; keep that file out of git
  (`.personal-shared/` is a good place), because it lists the values it clears.
* **Metadata is stripped** with `pack.py strip`'s code, and checked gone.

No check can see pixels: an image inside the page, a chart, a photo. A person looks at every
shot before it is committed or sent (pages/mozak-knowledge-packs.md).

Output goes to `.github/` in the template, where the README's images live; to `assets/`, the
untracked binary store, in an instance; or to `--out DIR`. A shot is written only when it
passes, so a refused shot leaves the previous image in place.

Chromium: `$MOZAK_CHROMIUM` if set; else Playwright's own build; else the newest Chromium
already in Playwright's cache on Linux, because a newer Playwright than the cached browser
still drives it. With none at all, `uv run tools/recipes/web-render.py --install` downloads
one, user-level. Fonts come from the machine, so take one set of images on one machine.

Conventions: AGENTS.md. Never writes into the graph.
"""

import argparse
import contextlib
import os
import re
import struct
import subprocess
import sys
import threading
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import bootstrap as _bootstrap  # noqa: E402
import pack as _pack  # noqa: E402

ANNOTATE = ROOT / "tools" / "annotate.py"
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
SCHEMES = ("light", "dark")
SERVERS = ("annotate",)
ACTIONS = ("click", "hover", "wait", "scroll", "fill", "press")
SHOT_KEYS = {"name", "page", "url", "serve", "root", "viewport", "scale", "scheme", "locale",
             "steps", "clip", "full_page"}
DEFAULT_KEYS = {"viewport", "scale", "scheme", "locale", "full_page", "serve", "root"}
DEFAULTS = {"viewport": [1280, 640], "scale": 2, "scheme": "light", "locale": "en-GB",
            "full_page": False, "serve": None, "root": None, "page": None, "url": None,
            "steps": [], "clip": None}
LOOPBACK = {"localhost", "127.0.0.1", "::1"}
NOT_IN = (".private", "pages", "sources", "journals", "archive")
STEP_TIMEOUT_MS = 10_000
# The hard guarantee behind the request filter: no host but this machine resolves, IP
# addresses included, so nothing the filter misses (a WebSocket, a prefetch) gets out either.
# Each loopback form is excluded on its own: the rule maps 127.0.0.1 too (seen 2026-12-08).
ARGS = ["--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1, EXCLUDE ::1",
        "--disable-background-networking", "--disable-component-update",
        "--disable-default-apps", "--disable-extensions", "--disable-sync",
        "--no-first-run", "--no-default-browser-check", "--disable-breakpad",
        "--disable-domain-reliability", "--metrics-recording-only"]
PAGE_TEXT = """() => {
  if (!document.body) return "";
  const fields = [...document.querySelectorAll("input, textarea")].map(e => e.value).filter(Boolean);
  return [document.body.innerText, ...fields].join("\\n");
}"""
SETTLE = "() => document.fonts.ready.then(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))))"


# ------------------------------------------------------------------------- the spec

def _inside(path: Path, parent: Path) -> bool:
    return path == parent or parent in path.parents


def is_local(url: str) -> bool:
    """What a shot may load: this machine's files and servers, and inline data."""
    u = urllib.parse.urlsplit(url)
    if u.scheme in ("file", "data", "blob", "about"):
        return True
    return u.scheme in ("http", "https", "ws", "wss") and (u.hostname or "") in LOOPBACK


def _check_step(step) -> list[str]:
    if not isinstance(step, dict):
        return ["a step is a table, such as { click = \"#id\" }"]
    acts = [k for k in step if k in ACTIONS]
    errs = []
    if len(acts) != 1:
        errs.append(f"a step takes exactly one of {', '.join(ACTIONS)}; got {sorted(step) or 'none'}")
    extra = set(step) - set(ACTIONS) - {"frame", "text"}
    if extra:
        errs.append(f"unknown step key(s): {', '.join(sorted(extra))}")
    for k in acts:
        if not isinstance(step[k], str) or not step[k].strip():
            errs.append(f"`{k}` needs a {'key name' if k == 'press' else 'CSS selector'}")
    if ("fill" in acts) != ("text" in step):
        errs.append("`text` goes with `fill`, and `fill` needs it")
    if "frame" in step and (not isinstance(step["frame"], str) or "press" in acts):
        errs.append("`frame` is the iframe's CSS selector, for a step that names an element")
    return errs


def _check_shot(shot: dict, root: Path) -> list[str]:
    errs = []
    if not isinstance(shot.get("name"), str) or not NAME.fullmatch(shot["name"]):
        errs.append("`name` is kebab-case, a-z 0-9 and hyphens: it becomes the file name")
    page, url = shot["page"], shot["url"]
    if (page is None) == (url is None):
        errs.append("give `page` (a file in the repo) or `url` (a local server), one of them")
    if page is not None:
        if not isinstance(page, str):
            errs.append("`page` is a path relative to the repo")
        else:
            p = (root / page).resolve()
            if not _inside(p, root):
                errs.append(f"`page` leaves the repo: {page}")
            elif _inside(p, root / ".private"):
                errs.append("`page` is under .private/, which the agent never reads")
            elif not p.is_file():
                errs.append(f"`page` is not a file: {page}")
    if url is not None and (not isinstance(url, str) or not is_local(url)
                            or urllib.parse.urlsplit(url).scheme not in ("http", "https")):
        errs.append("`url` is an http(s) page on this machine: localhost, 127.0.0.1 or [::1]")
    if shot["serve"] is not None:
        if shot["serve"] not in SERVERS:
            errs.append(f"`serve` is one of: {', '.join(SERVERS)}")
        elif page is None:
            errs.append("`serve` serves a `page`; a `url` is already served")
    if shot["root"] is not None:
        r = (root / shot["root"]).resolve() if isinstance(shot["root"], str) else None
        if shot["serve"] is None:
            errs.append("`root` is the folder `serve` treats as the repo; it needs `serve`")
        elif r is None or not _inside(r, root) or _inside(r, root / ".private") or not r.is_dir():
            errs.append("`root` is a folder in this repo, not under .private/")
    vp = shot["viewport"]
    if not (isinstance(vp, list) and len(vp) == 2
            and all(isinstance(n, int) and not isinstance(n, bool) and 0 < n <= 10_000 for n in vp)):
        errs.append("`viewport` is [width, height] in whole CSS pixels")
    sc = shot["scale"]
    if isinstance(sc, bool) or not isinstance(sc, (int, float)) or not 0 < sc <= 4:
        errs.append("`scale` is a device pixel ratio above 0, up to 4")
    sch = shot["scheme"]
    listed = sch if isinstance(sch, list) else [sch]
    if not listed or any(s not in SCHEMES for s in listed) or len(set(listed)) != len(listed):
        errs.append("`scheme` is \"light\", \"dark\", or a list of them")
    if not isinstance(shot["locale"], str) or not shot["locale"]:
        errs.append("`locale` is a language tag, such as en-GB")
    if not isinstance(shot["full_page"], bool):
        errs.append("`full_page` is true or false")
    if shot["clip"] is not None and (not isinstance(shot["clip"], str) or not shot["clip"].strip()):
        errs.append("`clip` is a CSS selector")
    if shot["clip"] is not None and shot["full_page"]:
        errs.append("`clip` or `full_page`, not both")
    steps = shot["steps"]
    if not isinstance(steps, list):
        errs.append("`steps` is a list of tables")
    else:
        for n, step in enumerate(steps, 1):
            errs += [f"step {n}: {e}" for e in _check_step(step)]
    return errs


def load_spec(text: str, root: Path) -> tuple[list[dict], list[str]]:
    """The spec's shots, one per file to write, and every error in it (all of them, so one
    pass over the spec fixes it)."""
    import tomllib
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as e:
        return [], [f"not valid TOML: {e}"]
    errors = []
    extra = set(data) - {"defaults", "shot"}
    if extra:
        errors.append(f"unknown top-level key(s): {', '.join(sorted(extra))} "
                      "(the spec has [defaults] and [[shot]] tables)")
    defaults = data.get("defaults", {})
    if not isinstance(defaults, dict):
        errors.append("[defaults] is a table")
        defaults = {}
    extra = set(defaults) - DEFAULT_KEYS
    if extra:
        errors.append(f"[defaults]: not a default: {', '.join(sorted(extra))}")
    raw = data.get("shot", [])
    if not isinstance(raw, list) or not raw:
        errors.append("no [[shot]] tables")
        raw = []
    shots, files = [], {}
    for i, entry in enumerate(raw, 1):
        if not isinstance(entry, dict):
            errors.append(f"shot {i}: a [[shot]] table")
            continue
        where = f"shot {i}" + (f" ({entry['name']})" if isinstance(entry.get("name"), str) else "")
        extra = set(entry) - SHOT_KEYS
        if extra:
            errors.append(f"{where}: unknown key(s): {', '.join(sorted(extra))}")
        shot = {**DEFAULTS, **{k: v for k, v in defaults.items() if k in DEFAULT_KEYS},
                **{k: v for k, v in entry.items() if k in SHOT_KEYS}}
        errs = _check_shot(shot, root)
        errors += [f"{where}: {e}" for e in errs]
        if errs:
            continue
        several = isinstance(shot["scheme"], list)
        for scheme in (shot["scheme"] if several else [shot["scheme"]]):
            file = f"{shot['name']}-{scheme}.png" if several else f"{shot['name']}.png"
            if file in files:
                errors.append(f"{where}: {file} is also written by shot {files[file]}")
            files[file] = i
            shots.append({**shot, "scheme": scheme, "file": file})
    return shots, errors


def default_out(root: Path, template: bool) -> Path:
    """The README's images live in .github/ in the template; an instance's go to assets/,
    the untracked binary store (AGENTS.md, Layout)."""
    return root / (".github" if template else "assets")


def personal_hits(text: str, pidx: dict, allow: dict) -> list[tuple]:
    """Values in the page text that the personal-context zone also holds, graded as the pack
    gate grades them: (level, kind, value, as seen, zone files), once per value."""
    hits, seen = [], set()
    for kind, value, off, _cur in _pack.tokens(text):
        entry = pidx.get((kind, value))
        if not entry or value in allow or (kind, value) in seen:
            continue
        seen.add((kind, value))
        files, currency = entry
        hits.append((_pack.leak_level(kind, value, currency), kind, value,
                     text[off:off + 30].split("\n", 1)[0], sorted(files)))
    return hits


def png_size(path: Path) -> tuple[int, int]:
    head = path.read_bytes()[:24]
    return struct.unpack(">II", head[16:24]) if head.startswith(_pack.PNG_SIG) else (0, 0)


# ----------------------------------------------------------------------- the browser

def cache_dir(env, home: Path) -> Path:
    """Where Playwright keeps its browsers on Linux, or where PLAYWRIGHT_BROWSERS_PATH says."""
    given = env.get("PLAYWRIGHT_BROWSERS_PATH")
    return Path(given) if given and given != "0" else home / ".cache" / "ms-playwright"


def cached_chromiums(cache: Path) -> list[Path]:
    """The full Chromium builds in Playwright's cache, newest revision first (both layouts:
    chrome-linux64/ now, chrome-linux/ in older Playwright). Headless shells are skipped."""
    found = []
    for d in cache.glob("chromium-*") if cache.is_dir() else ():
        m = re.fullmatch(r"chromium-(\d+)", d.name)
        if not m:
            continue
        exe = next((d / sub / "chrome" for sub in ("chrome-linux64", "chrome-linux")
                    if (d / sub / "chrome").is_file()), None)
        if exe:
            found.append((int(m.group(1)), exe))
    return [exe for _rev, exe in sorted(found, reverse=True)]


def _need():
    try:
        from playwright.sync_api import Error as PWError, sync_playwright
        return sync_playwright, PWError
    except ImportError:
        sys.exit("error: playwright is not available. Run this recipe with uv:\n"
                 "  uv run tools/recipes/screenshot.py SPEC\n"
                 "or without uv: python3 -m venv .venv && .venv/bin/pip install 'playwright>=1.62,<2'"
                 " && .venv/bin/python tools/recipes/screenshot.py SPEC")


def _first_line(e) -> str:
    return (str(e).strip().splitlines() or ["?"])[0][:200]


def launch(pw, PWError, env):
    """(browser, which one) from the first Chromium that starts, or (None, what failed)."""
    own = env.get("MOZAK_CHROMIUM")
    if own:
        try:
            return pw.chromium.launch(executable_path=own, args=ARGS), f"$MOZAK_CHROMIUM ({own})"
        except PWError as e:
            return None, [f"$MOZAK_CHROMIUM ({own}): {_first_line(e)}"]
    tried = []
    for kw, which in (({"channel": "chromium"}, "Playwright's Chromium"),
                      ({}, "Playwright's headless shell")):
        try:
            return pw.chromium.launch(args=ARGS, **kw), which
        except PWError as e:
            tried.append(f"{which}: {_first_line(e)}")
    for exe in cached_chromiums(cache_dir(env, Path.home())):
        try:
            return (pw.chromium.launch(executable_path=str(exe), args=ARGS),
                    f"the newest cached Chromium ({exe.parent.parent.name})")
        except PWError as e:
            tried.append(f"{exe}: {_first_line(e)}")
    return None, tried


@contextlib.contextmanager
def annotate_server(root: Path, page: Path, timeout: float = 20):
    """Serve the page through tools/annotate.py on a free loopback port; yield its URL."""
    cmd = [sys.executable, "-u", str(ANNOTATE), "--root", str(root),
           "serve", str(page), "--port", "0", "--no-browser"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    timer = threading.Timer(timeout, proc.kill)
    drain = None
    try:
        timer.start()
        url, lines = None, []
        for line in proc.stdout:
            lines.append(line)
            m = re.search(r"http://127\.0\.0\.1:\d+/", line)
            if m:
                url = m.group(0)
                break
        timer.cancel()
        if not url:
            raise RuntimeError("tools/annotate.py did not start: " + " ".join(l.strip() for l in lines[-6:]))
        # Keep reading what it prints, or a full pipe would stall the server mid-shot.
        drain = threading.Thread(target=lambda: [None for _ in proc.stdout], daemon=True)
        drain.start()
        yield url
    finally:
        timer.cancel()
        proc.terminate()
        try:
            proc.wait(5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        if drain:
            drain.join(5)
        proc.stdout.close()


@contextlib.contextmanager
def page_url(shot: dict, root: Path):
    if shot["url"]:
        yield shot["url"]
    elif shot["serve"] == "annotate":
        served = (root / shot["root"]).resolve() if shot["root"] else root
        with annotate_server(served, (root / shot["page"]).resolve()) as url:
            yield url
    else:
        yield (root / shot["page"]).resolve().as_uri()


def run_step(page, step: dict) -> None:
    if "press" in step:
        page.keyboard.press(step["press"])
        return
    act = next(k for k in step if k in ACTIONS)
    scope = page.frame_locator(step["frame"]) if step.get("frame") else page
    loc = scope.locator(step[act]).first
    if act == "click":
        loc.click()
    elif act == "hover":
        loc.hover()
    elif act == "wait":
        loc.wait_for(state="visible")
    elif act == "scroll":
        loc.scroll_into_view_if_needed()
    elif act == "fill":
        loc.fill(step["text"])


def shoot(browser, shot: dict, url: str, tmp: Path, pidx: dict, allow: dict) -> dict:
    """Load, set up and check one shot; write it to `tmp` only when no value stops it."""
    blocked: list[str] = []
    w, h = shot["viewport"]
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=shot["scale"],
                              color_scheme=shot["scheme"], reduced_motion="reduce",
                              locale=shot["locale"], timezone_id="UTC", service_workers="block")
    try:
        def route(r, request):
            if is_local(request.url):
                r.continue_()
            else:
                blocked.append(request.url)
                r.abort()
        ctx.route("**/*", route)
        page = ctx.new_page()
        page.set_default_timeout(STEP_TIMEOUT_MS)
        page.goto(url, wait_until="load")
        for step in shot["steps"]:
            run_step(page, step)
        page.evaluate(SETTLE)
        text = "\n".join(f.evaluate(PAGE_TEXT) for f in page.frames)
        hits = personal_hits(text, pidx, allow)
        if not any(hit[0] == "error" for hit in hits):
            target = page.locator(shot["clip"]).first if shot["clip"] else page
            kw = {} if shot["clip"] else {"full_page": shot["full_page"]}
            target.screenshot(path=str(tmp), type="png", animations="disabled", caret="hide", **kw)
        return {"hits": hits, "blocked": blocked}
    finally:
        ctx.close()


def take(browser, PWError, shot: dict, out: Path, root: Path, pidx: dict, allow: dict) -> bool:
    dest = out / shot["file"]
    tmp = dest.with_name(f".{dest.name}.tmp")
    say = lambda mark, msg: print(f"{mark} {shot['file']}: {msg}", file=sys.stderr)  # noqa: E731
    tmp.unlink(missing_ok=True)   # a leftover from an interrupted run is not this shot
    try:
        with page_url(shot, root) as url:
            result = shoot(browser, shot, url, tmp, pidx, allow)
    except (PWError, RuntimeError) as e:
        tmp.unlink(missing_ok=True)
        say("✗", _first_line(e))
        return False
    for level, kind, value, seen, files in result["hits"]:
        say("✗" if level == "error" else "!",
            f"{kind} {value} (as {seen!r}) is in .personal-shared/: {', '.join(files[:2])}")
    for u in result["blocked"][:5]:
        say("!", f"blocked a request off this machine: {u[:100]}")
    if len(result["blocked"]) > 5:
        say("!", f"and {len(result['blocked']) - 5} more blocked requests")
    if not tmp.is_file():
        say("✗", "not written: the page shows values from .personal-shared/. Change the page, "
                 "or clear them with --allow FILE")
        return False
    _pack.strip_metadata(tmp)
    left = _pack.metadata_found(tmp)
    if left:
        tmp.unlink(missing_ok=True)
        say("✗", f"metadata survived the strip ({', '.join(left)}); not written")
        return False
    os.replace(tmp, dest)
    w, h = png_size(dest)
    shown = dest.relative_to(root) if _inside(dest, root) else dest
    print(f"✓ {shown}  {w}x{h}  {shot['scheme']}")
    return True


# ---------------------------------------------------------------------------- main

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", type=Path, help="the TOML spec")
    ap.add_argument("--only", action="append", metavar="NAME", help="take only this shot (repeatable)")
    ap.add_argument("--out", type=Path, metavar="DIR",
                    help="write here instead of .github/ (template) or assets/ (instance)")
    ap.add_argument("--allow", type=Path, metavar="FILE",
                    help="values cleared for the personal-values check, in the pack gate's .allow format")
    ap.add_argument("--list", action="store_true",
                    help="check the spec and print each file it writes; no browser")
    ap.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    root = args.root.resolve()

    try:
        text = args.spec.read_text(encoding="utf-8")
    except OSError as e:
        print(f"error: cannot read the spec: {e}", file=sys.stderr)
        return 2
    shots, errors = load_spec(text, root)
    if args.only:
        missing = set(args.only) - {s["name"] for s in shots}
        if missing and not errors:
            errors.append(f"--only: no shot named {', '.join(sorted(missing))}")
        shots = [s for s in shots if s["name"] in args.only]
    out = (args.out or default_out(root, _bootstrap.template_checkout(_bootstrap.remotes(root)))).resolve()
    if any(_inside(out, root / d) for d in NOT_IN):
        errors.append(f"--out {out}: not into .private/ or the graph's folders")
    if errors:
        for e in errors:
            print(f"error: {args.spec}: {e}", file=sys.stderr)
        return 2
    if args.list:
        for s in shots:
            w, h = s["viewport"]
            print(f"{out / s['file']}  {w}x{h} at {s['scale']}x  {s['scheme']}  {s['page'] or s['url']}")
        return 0

    allow: dict[str, str] = {}
    if args.allow:
        if not args.allow.is_file():
            print(f"error: --allow: not a file: {args.allow}", file=sys.stderr)
            return 2
        found = _pack.Findings()
        allow = _pack.read_allow(args.allow, found)
        if found.count("error"):
            found.print()
            return 2
    pidx, nfiles = _pack.personal_index(root)
    if not nfiles:
        print("note: no personal-context files, so the personal-values check had nothing to match",
              file=sys.stderr)

    sync_playwright, PWError = _need()
    out.mkdir(parents=True, exist_ok=True)
    failed = 0
    with sync_playwright() as pw:
        browser, which = launch(pw, PWError, os.environ)
        if browser is None:
            print("error: no Chromium would start:\n  " + "\n  ".join(which) +
                  "\nDownload one (user-level): uv run tools/recipes/web-render.py --install\n"
                  "or set MOZAK_CHROMIUM to a Chrome or Chromium binary.", file=sys.stderr)
            return 3
        print(f"browser: {which}, {browser.version}", file=sys.stderr)
        try:
            for shot in shots:
                failed += not take(browser, PWError, shot, out, root, pidx, allow)
        finally:
            browser.close()
    print(f"{len(shots) - failed} of {len(shots)} written. Look at each image before it is "
          "committed or sent: no check reads pixels.", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
