#!/usr/bin/env python3
# recipe: scholar-lookup
# input:  a DOI, an arXiv id, pmid:<n>, a PMCID, or a quoted title; with --search, a Europe PMC query
# output: capture-ready frontmatter + the best open-access full-text URL on stdout (--fulltext adds the open-access text; --json for the merged record); --search lists candidates
# needs:  nothing (stdlib); every source is keyless. Sends your contact ONLY to Crossref/Unpaywall, only if set
# usage:  python3 tools/recipes/scholar-lookup.py <doi | arxiv:id | pmid:n | PMCn | "title words"> [--fulltext] [--json] | --search 'QUERY' [-n 5]

"""Rung T0 for papers: don't scrape the publisher — ask the registries.

Given a DOI, an arXiv id, a PubMed id, a PMCID, or a title, this asks Crossref
(canonical metadata), OpenAlex (open-access location, citation count), arXiv (for
preprints) and Europe PMC (PubMed ids and an open-access copy agents can reach) —
all keyless, all verified working in 2026 — and prints a frontmatter block
ready to paste into a `sources/` capture, plus the best open-access URL. It
never touches the publisher's page.

Europe PMC also covers what a search engine would otherwise be needed for: --search
takes its fielded query syntax (AUTH:"Momma H", TITLE:"exact phrase", DOI:"10.x/y",
EXT_ID:<pmid>, SRC:MED for peer-reviewed only or SRC:PPR for preprints, AND/OR/NOT)
and lists candidates with their ids, and --fulltext turns an open-access article's
full text into Markdown for the capture. It answers when a search budget runs out,
when PubMed's pages serve a cookie wall, and when a publisher refuses agents
(all three seen 2026-08-29), and it asks for neither a key nor an e-mail. A title
search goes to OpenAlex first and to Europe PMC when OpenAlex gives nothing. Unpaywall, which gives the most precise OA
verdict, *requires* an e-mail; it is queried only when you have set
`identity.contact`, and the output says whether it was. Crossref's polite pool
likewise uses that contact if present. Nothing else leaves your machine.

Each API call runs through web-fetch's `fetch()` — same User-Agent policy, same
per-host pacing, same provenance log (rung T0). OpenAlex meters anonymous use
(~100 title searches a day); id lookups are free. Conventions: AGENTS.md; this
recipe never writes into the graph.
"""

import argparse
import importlib.util
import json
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import policy as _policy  # noqa: E402

ROOT = HERE.parent.parent
DOI_RE = re.compile(r"\b(10\.\d{4,9}/[^\s\"<>]+)", re.I)
PMID_RE = re.compile(r"pmid:\s*(\d{1,9})", re.I)
PMCID_RE = re.compile(r"(?:pmcid:\s*)?(PMC\d+)", re.I)
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest"
ARXIV_RE = re.compile(r"(?:arxiv:)?(\d{4}\.\d{4,5}(?:v\d+)?|[a-z\-]+(?:\.[A-Z]{2})?/\d{7})", re.I)
ATOM = {"a": "http://www.w3.org/2005/Atom"}


def _load_webfetch():
    spec = importlib.util.spec_from_file_location("web_fetch", HERE / "web-fetch.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def classify_query(q: str) -> tuple[str, str]:
    q = q.strip()
    m = DOI_RE.search(q)
    if m:
        return "doi", m.group(1).rstrip(".,;)")
    m = PMID_RE.fullmatch(q)
    if m:
        return "pmid", m.group(1)
    m = PMCID_RE.fullmatch(q)
    if m:
        return "pmcid", m.group(1).upper()
    m = ARXIV_RE.fullmatch(q) or (ARXIV_RE.search(q) if "arxiv" in q.lower() else None)
    if m:
        return "arxiv", m.group(1)
    return "title", q.strip('"\'')


# ----------------------------------------------------------------- parsers (pure, tested)

def parse_crossref(msg: dict) -> dict:
    d = msg.get("message", msg)
    authors = [" ".join(x for x in (a.get("given"), a.get("family")) if x) for a in d.get("author", [])]
    parts = (d.get("issued") or d.get("published") or {}).get("date-parts", [[None]])[0]
    published = "-".join(f"{x:02d}" if i else str(x) for i, x in enumerate(parts) if x is not None) or None
    lic = [l.get("URL") for l in d.get("license", []) if l.get("URL")]
    return {"title": (d.get("title") or [""])[0], "authors": authors, "published": published,
            "venue": (d.get("container-title") or [""])[0] or d.get("publisher"),
            "doi": d.get("DOI"), "url": d.get("URL"), "type": d.get("type"),
            "license": lic[0] if lic else None, "source": "crossref"}


def parse_openalex(d: dict) -> dict:
    oa = d.get("open_access") or {}
    best = d.get("best_oa_location") or {}
    prim = d.get("primary_location") or {}
    return {"title": d.get("title") or d.get("display_name"),
            "authors": [a.get("author", {}).get("display_name") for a in d.get("authorships", [])],
            "published": d.get("publication_date"),
            "venue": (prim.get("source") or {}).get("display_name"),
            "doi": (d.get("doi") or "").replace("https://doi.org/", "") or None,
            "oa_status": oa.get("oa_status"), "oa_url": oa.get("oa_url") or best.get("pdf_url"),
            "pdf_url": best.get("pdf_url"), "license": best.get("license"),
            "cited_by": d.get("cited_by_count"), "openalex_id": d.get("id"),
            "landing": prim.get("landing_page_url"), "source": "openalex"}


def parse_unpaywall(d: dict) -> dict:
    best = d.get("best_oa_location") or {}
    return {"oa_status": d.get("oa_status"), "is_oa": d.get("is_oa"),
            "pdf_url": best.get("url_for_pdf"), "oa_url": best.get("url"),
            "license": best.get("license"), "host_type": best.get("host_type"),
            "source": "unpaywall"}


def parse_arxiv(atom_xml: str) -> dict | None:
    root = ET.fromstring(atom_xml)
    e = root.find("a:entry", ATOM)
    if e is None or e.find("a:id", ATOM) is None:
        return None
    pdf = next((l.get("href") for l in e.findall("a:link", ATOM) if l.get("title") == "pdf"), None)
    doi = e.find("{http://arxiv.org/schemas/atom}doi")
    aid = (e.findtext("a:id", default="", namespaces=ATOM) or "").rsplit("/abs/", 1)[-1]
    return {"title": re.sub(r"\s+", " ", e.findtext("a:title", default="", namespaces=ATOM)).strip(),
            "authors": [a.findtext("a:name", default="", namespaces=ATOM) for a in e.findall("a:author", ATOM)],
            "published": (e.findtext("a:published", default="", namespaces=ATOM) or "")[:10] or None,
            "arxiv_id": aid, "doi": doi.text if doi is not None else None,
            "pdf_url": pdf, "oa_url": pdf, "oa_status": "green", "license": "arXiv",
            "url": f"https://arxiv.org/abs/{aid}", "venue": "arXiv", "source": "arxiv"}


def parse_openalex_search(d: dict) -> list[dict]:
    return [{"title": r.get("title") or r.get("display_name"), "year": r.get("publication_year"),
             "doi": (r.get("doi") or "").replace("https://doi.org/", "") or None,
             "cited_by": r.get("cited_by_count")} for r in d.get("results", [])]


def parse_epmc(r: dict) -> dict:
    """One Europe PMC `resultType=core` record."""
    urls = (r.get("fullTextUrlList") or {}).get("fullTextUrl", [])

    def oa(style):
        return next((u.get("url") for u in urls if u.get("availability") == "Open access"
                     and u.get("site") == "Europe_PMC" and u.get("documentStyle") == style), None)
    pmid, pmcid = r.get("pmid"), r.get("pmcid")
    return {"title": (r.get("title") or "").strip().rstrip(".") or None,
            "authors": [a["fullName"] for a in (r.get("authorList") or {}).get("author", []) if a.get("fullName")],
            "published": r.get("firstPublicationDate") or r.get("pubYear"),
            "venue": ((r.get("journalInfo") or {}).get("journal") or {}).get("title"),
            "doi": r.get("doi"), "pmid": pmid, "pmcid": pmcid,
            "is_oa": r.get("isOpenAccess") == "Y", "oa_url": oa("html"), "pdf_url": oa("pdf"),
            "license": r.get("license"), "cited_by": r.get("citedByCount"),
            "url": (f"https://europepmc.org/abstract/MED/{pmid}" if pmid
                    else f"https://europepmc.org/article/PMC/{pmcid}" if pmcid else None),
            "source": "europepmc"}


def parse_epmc_search(d: dict) -> list[dict]:
    return [{"title": e["title"], "year": (e["published"] or "")[:4] or None, "doi": e["doi"],
             "cited_by": e["cited_by"], "pmid": e["pmid"], "pmcid": e["pmcid"],
             "venue": e["venue"], "is_oa": e["is_oa"]}
            for e in map(parse_epmc, (d.get("resultList") or {}).get("result", []))]


def jats_to_markdown(xml_text: str, level: int = 2) -> str:
    """An open-access article's JATS XML -> Markdown: the abstract, then the body's sections
    as headings below `level`, paragraphs and list items as text, and figures and tables as
    their captions. The reference list is counted, not copied."""
    root = ET.fromstring(xml_text)
    out = []

    def text(el):
        return re.sub(r"\s+", " ", "".join(el.itertext())).strip()

    def walk(el, depth):
        for ch in el:
            if ch.tag == "title" and text(ch):
                out.append("#" * min(depth, 6) + " " + text(ch))
            elif ch.tag == "p" and text(ch):
                out.append(text(ch))
            elif ch.tag == "sec":
                walk(ch, depth + 1)
            elif ch.tag == "list":
                out.extend("- " + text(i) for i in ch.iter("list-item"))
            elif ch.tag in ("fig", "table-wrap", "supplementary-material"):
                cap = ch.find(".//caption")
                label = ch.findtext("label") or {"fig": "Figure", "table-wrap": "Table"}.get(
                    ch.tag, "Supplementary material")
                if cap is not None and text(cap):
                    out.append(f"*{label.strip()}: {text(cap)}*")
            elif ch.tag in ("disp-quote", "boxed-text"):
                walk(ch, depth)

    abstract = root.find(".//article-meta/abstract")
    if abstract is not None:
        if abstract.find("title") is None:
            out.append("#" * (level + 1) + " Abstract")
        walk(abstract, level + 1)
    body = root.find("body")
    if body is not None:
        walk(body, level)
    out = _drop_empty_headings(out)
    refs = len(root.findall(".//ref-list//ref"))
    if refs:
        out.append(f"*{refs} references, not copied: they are in the full-text XML.*")
    return "\n\n".join(out)


def _drop_empty_headings(blocks: list) -> list:
    """Drop a heading with nothing under it before the next heading of its level or higher."""
    def depth(b):
        return len(b) - len(b.lstrip("#")) if b.startswith("#") else 0
    kept = []
    for i, b in enumerate(blocks):
        d = depth(b)
        if d:
            rest = blocks[i + 1:]
            nxt = next((x for x in rest if not depth(x) or depth(x) <= d), None)
            if nxt is None or depth(nxt):
                continue
        kept.append(b)
    return kept


# ----------------------------------------------------------------- lookups (network)

def _get_json(wf, cfg, url: str, host_delay: float = 1.0):
    wf.rate_limit(urllib.parse.urlsplit(url).netloc, host_delay)
    rec = wf.fetch(url, cfg, {"Accept": "application/json"})
    wf.log_append({k: v for k, v in rec.items() if not k.startswith("_") and k not in ("text", "headers")}
                  | {"rung": "T0", "tool": "scholar-lookup", "verdict": "ok" if rec.get("http_status") == 200 else "error"})
    if rec.get("http_status") != 200:
        return None, rec.get("http_status")
    try:
        return json.loads(rec["text"]), 200
    except Exception:
        return None, "non-json"


def epmc_search(wf, cfg, query: str, n: int):
    """Europe PMC search -> (raw response or None, status)."""
    return _get_json(wf, cfg, f"{EPMC}/search?" + urllib.parse.urlencode(
        {"query": query, "format": "json", "resultType": "core", "pageSize": n}))


def lookup(wf, cfg, kind: str, q: str, contact: str) -> dict:
    out = {"query": q, "kind": kind, "queried": [], "skipped": [], "candidates": []}
    doi = q if kind == "doi" else None

    if kind in ("pmid", "pmcid"):
        d, st = epmc_search(wf, cfg, f"EXT_ID:{q} AND SRC:MED" if kind == "pmid" else f"PMCID:{q}", 1)
        out["queried"].append(f"europepmc ({st})")
        recs = (d or {}).get("resultList", {}).get("result", [])
        if recs:
            out["europepmc"] = parse_epmc(recs[0])
            doi = out["europepmc"]["doi"]
        if not doi:
            return out

    if kind == "title":
        d, st = _get_json(wf, cfg, "https://api.openalex.org/works?"
                          + urllib.parse.urlencode({"search": q, "per-page": 3}))
        out["queried"].append(f"openalex search ({st}; anonymous use is metered ~100/day)")
        if d:
            out["candidates"] = parse_openalex_search(d)
        if not out["candidates"]:
            d, st = epmc_search(wf, cfg, f'TITLE:"{q}"', 3)
            out["queried"].append(f"europepmc title search ({st}; OpenAlex gave nothing)")
            recs = (d or {}).get("resultList", {}).get("result", [])
            if recs:
                out["candidates"] = parse_epmc_search(d)
                # the record whose DOI the lookup follows, so ids and metadata name one paper
                out["europepmc"] = parse_epmc(next((r for r in recs if r.get("doi")), recs[0]))
        doi = next((c["doi"] for c in out["candidates"] if c.get("doi")), None)
        if not doi:
            return out

    if kind == "arxiv":
        rec_url = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode({"id_list": q})
        wf.rate_limit("export.arxiv.org", 3.0)                # arXiv TOU: 1 req / 3 s
        rec = wf.fetch(rec_url, cfg, {"Accept": "application/atom+xml"})
        wf.log_append({k: v for k, v in rec.items() if not k.startswith("_") and k not in ("text", "headers")}
                      | {"rung": "T0", "tool": "scholar-lookup", "verdict": "ok" if rec.get("http_status") == 200 else "error"})
        out["queried"].append(f"arxiv ({rec.get('http_status')})")
        ax = parse_arxiv(rec["text"]) if rec.get("http_status") == 200 else None
        if ax:
            out["arxiv"] = ax
            doi = ax.get("doi")

    if doi:
        cr_url = f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='/')}"
        if contact:
            cr_url += "?" + urllib.parse.urlencode({"mailto": contact})
        d, st = _get_json(wf, cfg, cr_url)
        out["queried"].append(f"crossref ({st}; polite pool: {'yes — your contact was sent' if contact else 'no'})")
        if d:
            out["crossref"] = parse_crossref(d)
        d, st = _get_json(wf, cfg, f"https://api.openalex.org/works/https://doi.org/{doi}")
        out["queried"].append(f"openalex ({st})")
        if d:
            out["openalex"] = parse_openalex(d)
        if contact:
            d, st = _get_json(wf, cfg, f"https://api.unpaywall.org/v2/{urllib.parse.quote(doi, safe='/')}?"
                              + urllib.parse.urlencode({"email": contact}))
            out["queried"].append(f"unpaywall ({st}; your contact was sent — it is mandatory there)")
            if d:
                out["unpaywall"] = parse_unpaywall(d)
        else:
            out["skipped"].append("unpaywall — requires an e-mail; set identity.contact to enable")
        if "europepmc" not in out:
            d, st = epmc_search(wf, cfg, f'DOI:"{doi}"', 1)
            out["queried"].append(f"europepmc ({st})")
            recs = (d or {}).get("resultList", {}).get("result", [])
            if recs:
                out["europepmc"] = parse_epmc(recs[0])
        out["doi"] = doi
    return out


def merge(res: dict) -> dict:
    """Best value per field, most authoritative source first."""
    srcs = [res.get(k) for k in ("crossref", "arxiv", "europepmc", "openalex", "unpaywall") if res.get(k)]
    def first(field):
        return next((s[field] for s in srcs if s.get(field)), None)
    oa = res.get("unpaywall") or {}
    ep = res.get("europepmc") or {}
    ox = res.get("openalex") or {}
    best_pdf = oa.get("pdf_url") or (res.get("arxiv") or {}).get("pdf_url") or ep.get("pdf_url") or ox.get("pdf_url")
    best_url = best_pdf or oa.get("oa_url") or ep.get("oa_url") or ox.get("oa_url")
    cited, cited_src = ((ox["cited_by"], "OpenAlex") if ox.get("cited_by") is not None
                        else (ep["cited_by"], "Europe PMC") if ep.get("cited_by") is not None else (None, None))
    return {"title": first("title"), "authors": first("authors") or [], "published": first("published"),
            "venue": first("venue"), "doi": res.get("doi"), "arxiv_id": (res.get("arxiv") or {}).get("arxiv_id"),
            "pmid": ep.get("pmid"), "pmcid": ep.get("pmcid"),
            "url": f"https://doi.org/{res['doi']}" if res.get("doi") else first("url"),
            "oa_status": oa.get("oa_status") or ox.get("oa_status") or ("open" if ep.get("is_oa") else None),
            "oa_url": best_url, "license": oa.get("license") or first("license"),
            "fulltext_pmcid": ep.get("pmcid") if ep.get("is_oa") else None,
            "cited_by": cited, "cited_by_src": cited_src}


def render(m: dict, res: dict) -> str:
    today = date.today().isoformat()
    authors = ", ".join(a for a in m["authors"] if a) or "<author>"
    t = (m["title"] or "<title>").replace('"', "'")
    lines = ["---", f'title: "Paper: {t}"', "type: source", "domain: [<domain>]",
             f"url: {m['url'] or '<url>'}", "medium: paper", f"author: {authors}"]
    if m["published"]:
        lines.append(f"published: {m['published']}")
    lines += [f"retrieved: {today}", f"created: {today}", f"updated: {today}",
              "capture-method: T0 scholar-lookup", "---", "", f"# {m['title'] or '<title>'}", "",
              "## Open access", ""]
    if m["oa_url"]:
        lines.append(f"- **Full text:** {m['oa_url']}  (status: {m['oa_status'] or '?'}"
                     f"{', license: ' + m['license'] if m['license'] else ''})")
    else:
        lines.append(f"- No open-access copy found (status: {m['oa_status'] or 'unknown'}). "
                     f"Rung T2 (Wayback) or your own institutional access is next — not the paywall.")
    if m.get("fulltext_pmcid"):
        lines.append("- Open-access text agents can reach: Europe PMC; --fulltext adds it below as Markdown.")
    if m["venue"]:
        lines.append(f"- Venue: {m['venue']}")
    ids = [f"PMID {m['pmid']}" if m.get("pmid") else "", f"PMCID {m['pmcid']}" if m.get("pmcid") else ""]
    if any(ids):
        lines.append(f"- Identifiers: {', '.join(i for i in ids if i)}")
    if m["cited_by"] is not None:
        lines.append(f"- Cited by ({m.get('cited_by_src') or 'OpenAlex'}): {m['cited_by']}")
    if res.get("candidates") and len(res["candidates"]) > 1:
        lines += ["", "## Other title matches (verify you have the right one)", ""]
        lines += [f"- {c['title']} ({c['year']}) — doi:{c['doi'] or '?'}, cited {c['cited_by']}"
                  for c in res["candidates"][1:]]
    lines += ["", "## Provenance", "", f"- Queried: {'; '.join(res['queried']) or 'nothing'}"]
    if res["skipped"]:
        lines.append(f"- Skipped: {'; '.join(res['skipped'])}")
    lines.append("- Every call is logged under _generated/fetch/ as rung T0.")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query", help='a DOI, "arxiv:2301.01234", "pmid:35228201", a PMCID, or a "quoted title"; '
                                  "with --search, a Europe PMC query")
    ap.add_argument("--search", action="store_true",
                    help="list Europe PMC records matching the query instead of looking one up")
    ap.add_argument("-n", type=int, default=5, help="with --search: how many records (1-25, default 5)")
    ap.add_argument("--fulltext", action="store_true",
                    help="add the open-access full text from Europe PMC as Markdown, when there is one")
    ap.add_argument("--json", action="store_true", help="emit the merged record and raw source fields")
    ap.add_argument("--root", type=Path, default=ROOT)
    args = ap.parse_args()
    cfg, prov = _policy.load(args.root)
    refusal = _policy.gate(cfg)
    if refusal:
        print(refusal, file=sys.stderr)
        return 2
    wf = _load_webfetch()
    wf.STORE = args.root / "_generated" / "fetch"
    if args.search:
        return search_main(wf, cfg, args)
    kind, q = classify_query(args.query)
    contact = (cfg["identity"]["contact"] or "").strip()
    ok, why = _policy.looks_reachable(contact)
    if contact and not ok:
        print(f"note: identity.contact {contact!r} not sent — {why}. The field exists so a source can "
              f"reach you; proceeding as if empty.", file=sys.stderr)
        contact = ""
    res = lookup(wf, cfg, kind, q, contact)
    if not ok and (cfg["identity"]["contact"] or "").strip():
        res["skipped"].append(f"contact not sent — {why}")
    m = merge(res)
    if args.fulltext and m.get("fulltext_pmcid"):
        url = f"{EPMC}/{m['fulltext_pmcid']}/fullTextXML"
        wf.rate_limit(urllib.parse.urlsplit(url).netloc, 1.0)
        rec = wf.fetch(url, cfg, {"Accept": "application/xml"})
        wf.log_append({k: v for k, v in rec.items() if not k.startswith("_") and k not in ("text", "headers")}
                      | {"rung": "T0", "tool": "scholar-lookup", "verdict": "ok" if rec.get("http_status") == 200 else "error"})
        res["queried"].append(f"europepmc full text ({rec.get('http_status')})")
        if rec.get("http_status") == 200:
            try:
                res["fulltext"] = jats_to_markdown(rec["text"])
            except ET.ParseError as e:
                print(f"warning: Europe PMC's full text did not parse ({e}); use the Full text URL.", file=sys.stderr)
    elif args.fulltext:
        print("note: Europe PMC has no open-access full text for this record; the output's Full "
              "text line is the way in, if it has one.", file=sys.stderr)
    if args.json:
        print(json.dumps({"merged": m, **res}, indent=2, sort_keys=True))
    else:
        print(render(m, res))
        if res.get("fulltext"):
            print(f"\n## Full text (Europe PMC {m['fulltext_pmcid']}, license: {m['license'] or 'see the article'})\n")
            print(res["fulltext"])
    if not (m["title"] or res.get("candidates")):
        print(f"\nerror: nothing found for {kind} {q!r} — {'; '.join(res['queried'])}", file=sys.stderr)
        return 4
    return 0


def render_search(cands: list[dict], total) -> str:
    lines = [f"{len(cands)} of {total} Europe PMC records"]
    for c in cands:
        ident = f"pmid:{c['pmid']}" if c.get("pmid") else c.get("pmcid") or (f"doi {c['doi']}" if c.get("doi") else "?")
        meta = " · ".join(x for x in (c.get("year"), c.get("venue"), "open access" if c.get("is_oa") else "",
                                      f"cited {c['cited_by']}" if c.get("cited_by") is not None else "") if x)
        lines += ["", f"{ident}  {meta}", f"  {c.get('title') or '(no title)'}"]
        if c.get("doi"):
            lines.append(f"  doi:{c['doi']}")
    lines += ["", "Look one up: python3 tools/recipes/scholar-lookup.py <pmid:n | PMCn | doi> [--fulltext]"]
    return "\n".join(lines)


def search_main(wf, cfg, args) -> int:
    d, st = epmc_search(wf, cfg, args.query, max(1, min(args.n, 25)))
    if not d:
        print(f"error: Europe PMC search failed ({st}) for {args.query!r}", file=sys.stderr)
        return 4
    cands = parse_epmc_search(d)
    if args.json:
        print(json.dumps({"query": args.query, "hits": d.get("hitCount"), "candidates": cands}, indent=2))
    elif cands:
        print(render_search(cands, d.get("hitCount")))
    if not cands:
        print(f"error: no Europe PMC records for {args.query!r}", file=sys.stderr)
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
