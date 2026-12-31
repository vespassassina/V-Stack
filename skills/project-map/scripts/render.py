#!/usr/bin/env python3
"""Draw the project map: content.json (explainer) + facts.json (roadmap) -> one HTML page.

Usage: render.py <project-root> [--fragment] [-o out.html]

Full mode writes a standalone document that opens by double-click, offline.
--fragment writes the same page without doctype/html/body, for the claude.ai Artifact tool.
No dependencies, no network, no JavaScript beyond a theme toggle.
"""
import html, json, pathlib, re, sys

E = html.escape
BUCKETS = [("done", "Done", "✓"), ("partial", "Partly done", "◐"), ("next", "Next", "→"),
           ("later", "Later", "…"), ("dropped", "Dropped", "✕")]


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


class Linker:
    """Turns glossary terms and item ids in plain text into links, first use per section."""

    def __init__(self, glossary, ids):
        self.plain = {g["term"].lower(): g for g in glossary}
        terms = sorted(self.plain, key=len, reverse=True)
        alt = "|".join(re.escape(t) for t in terms) or "(?!x)x"
        self.rx = re.compile(rf"(?<![\w-])({alt})(?![\w-])|\b([A-Z]-\d{{2,3}}|[A-Z]\d+\.\d+)\b", re.I)
        self.ids = ids
        self.seen = set()

    def section(self):
        self.seen = set()

    def __call__(self, text):
        def sub(m):
            word = m.group(0)
            if m.group(2) and m.group(2).upper() in self.ids:
                return f'<a class="id" href="#item-{word.upper()}">{word}</a>'
            if m.group(1):
                key = m.group(1).lower()
                if key in self.seen:
                    return word
                self.seen.add(key)
                g = self.plain[key]
                return f'<a class="term" href="#g-{slug(g["term"])}" title="{E(g["plain"])}">{word}</a>'
            return word
        return self.rx.sub(sub, E(text or ""))


def section(sid, title, body, lead=""):
    lead_html = f'<p class="lead">{lead}</p>' if lead else ""
    return f'<section id="{sid}"><h2>{E(title)}</h2>{lead_html}{body}</section>'


def ul(items, L):
    return "<ul>" + "".join(f"<li>{L(i)}</li>" for i in items) + "</ul>"


def cards(rows, title_key, body_key, L, cls="cards"):
    return f'<div class="{cls}">' + "".join(
        f'<div class="card"><h3>{E(r[title_key])}</h3><p>{L(r.get(body_key, ""))}</p></div>'
        for r in rows) + "</div>"


def hero(c, f):
    counts = {b: sum(1 for i in f["items"] if i["bucket"] == b) for b, _, _ in BUCKETS}
    total = sum(counts.values()) or 1
    bar = "".join(
        f'<span class="seg b-{b}" style="flex:{counts[b]}" title="{label}: {counts[b]}"></span>'
        for b, label, _ in BUCKETS if counts[b])
    stats = "".join(
        f'<div class="stat b-{b}"><b>{counts[b]}</b><span>{sym} {label}</span></div>'
        for b, label, sym in BUCKETS)
    stats += f'<div class="stat"><b>{f["decisions"]["count"]}</b><span>Decisions logged</span></div>'
    stats += f'<div class="stat warn"><b>{len(c.get("openDecisions", []))}</b><span>? Need you</span></div>'
    code = f' <span class="muted">· code name {E(c["codeName"])}</span>' if c.get("codeName") else ""
    return (f'<header class="hero"><div class="kicker">Project map{code}</div>'
            f'<h1>{E(c["project"])}</h1><p class="tag">{E(c.get("tagline", ""))}</p>'
            f'<p class="one">{E(c["what"]["oneLiner"])}</p>'
            f'<div class="bar" role="img" aria-label="{counts["done"]} of {total} items done">{bar}</div>'
            f'<div class="stats">{stats}</div>'
            f'<div class="asof"><span class="chip">Roadmap: {E(f["commit"])} · {E(f["commitDate"])}</span>'
            f'<span class="chip">Explainer: {E(c.get("sourceCommit", "?"))} · {E(c.get("asOf", "?"))}</span>'
            f'<button class="chip btn" onclick="flip()" aria-label="Switch light or dark">◑ Theme</button></div></header>')


def nav(c):
    parts = [("what", "What"), ("how", "How it works"), ("build", "Built of"), ("ways", "Strategy"),
             ("tools", "Tools"), ("rivals", "Others"), ("roadmap", "Roadmap"),
             ("decide", "Decide"), ("log", "Log"), ("glossary", "Words")]
    if not c.get("competitors"):
        parts = [p for p in parts if p[0] != "rivals"]
    return '<nav class="nav">' + "".join(f'<a href="#{i}">{t}</a>' for i, t in parts) + "</nav>"


def what(c, L):
    L.section()
    body = ul(c["what"]["bullets"], L)
    if c.get("whoFor"):
        body += "<h3>Who it is for</h3>" + ul(c["whoFor"], L)
    if c.get("rules"):
        body += "<h3>Rules it never breaks</h3>" + cards(c["rules"], "name", "why", L, "cards rules")
    # Optional `links`: companion pages drawn from the same project (for example a diagram),
    # kept here rather than in `sources`, which are the pages the explainer was written from.
    if c.get("links"):
        body += ('<p class="more">More pages: ' +
                 ", ".join(f'<a href="{E(l["href"])}">{E(l["label"])}</a>' for l in c["links"]) +
                 ".</p>")
    return section("what", "What it is", body)


def flow(c, L):
    L.section()
    steps = c["flow"]["steps"]
    boxes = '<span class="arrow" aria-hidden="true">→</span>'.join(
        f'<div class="step"><div class="num">{n}</div><b>{E(s["label"])}</b><p>{L(s.get("detail", ""))}</p></div>'
        for n, s in enumerate(steps, 1))
    return section("how", c["flow"].get("title", "How it works"), f'<div class="flow">{boxes}</div>')


def build(c, L):
    L.section()
    lay = c["layers"]
    stack = '<div class="down" aria-hidden="true">↓</div>'.join(
        f'<div class="layer l{n}"><b>{E(x["name"])}</b><span>{L(x["role"])}</span>'
        f'<em>{L(x.get("example", ""))}</em></div>' for n, x in enumerate(lay["items"]))
    note = f'<p class="muted small">{L(lay.get("note", ""))}</p>' if lay.get("note") else ""
    groups = {}
    for comp in c.get("components", []):
        groups.setdefault(comp.get("group", "Parts"), []).append(comp)
    comps = "".join(f"<h3>{E(g)}</h3>" + cards(rows, "name", "what", L, "cards small")
                    for g, rows in groups.items())
    body = (f'<div class="split"><div><h3>{E(lay.get("title", "Layers"))}</h3>'
            f'<div class="stack">{stack}</div>{note}</div><div>{comps}</div></div>')
    return section("build", "What it is built of", body)


def ways(c, L):
    L.section()
    body = "<h3>Strategies</h3>" + cards(c.get("strategies", []), "name", "why", L)
    for p in c.get("processes", []):
        steps = "".join(f"<li><span>{L(s)}</span></li>" for s in p["steps"])
        body += f'<h3>{E(p["name"])}</h3><ol class="stepper">{steps}</ol>'
    return section("ways", "Strategy and process", body)


def tools(c, L):
    L.section()
    groups = {}
    for t in c.get("tools", []):
        groups.setdefault(t.get("kind", "Other"), []).append(t)
    body = '<div class="toolgrid">' + "".join(
        f'<div class="toolgroup"><h3>{E(k)}</h3>' + "".join(
            f'<div class="tool"><b>{L(t["name"])}</b><span>{L(t["use"])}</span></div>' for t in rows)
        + "</div>" for k, rows in groups.items()) + "</div>"
    return section("tools", "Tools", body)


def rivals(c, L):
    if not c.get("competitors"):
        return ""
    L.section()
    rows = "".join(
        f'<tr><th scope="row"><a href="{E(r["url"])}" rel="noopener">{E(r["name"])}</a></th>'
        f'<td>{L(r["does"])}</td><td>{L(r["differs"])}</td></tr>' for r in c["competitors"])
    checked = sorted({r.get("checked", "") for r in c["competitors"]} - {""})
    note = f'<p class="muted small">Checked {", ".join(checked)}. Names link to the page checked.</p>'
    table = (f'<div class="tablewrap"><table><thead><tr><th>App</th><th>What it does</th>'
             f'<th>How we differ</th></tr></thead><tbody>{rows}</tbody></table></div>')
    return section("rivals", "Others in this space", table + note)


def roadmap(f, L):
    L.section()
    cols = ""
    for b, label, sym in BUCKETS:
        items = [i for i in f["items"] if i["bucket"] == b]
        if not items:
            continue
        if b in ("done", "dropped"):
            chips = "".join(f'<a class="mini" id="item-{i["id"]}" title="{E(i["title"])}">{i["id"]}</a>' for i in items)
            inner = (f'<details><summary>{len(items)} items</summary><div class="minis">{chips}</div>'
                     + "".join(f'<p class="small"><b>{i["id"]}</b> {E(i["title"])}</p>' for i in items)
                     + "</details>")
        else:
            inner = "".join(
                f'<div class="item" id="item-{i["id"]}"><b>{i["id"]}</b> {E(i["title"])}'
                + (f'<span class="status">{E(i["status"])}</span>' if i["status"] else "") + "</div>"
                for i in items)
        cols += f'<div class="col b-{b}"><h3>{sym} {label} <span class="count">{len(items)}</span></h3>{inner}</div>'
    body = f'<div class="board">{cols}</div>'
    p = f.get("plan")
    if p and p["tasks"]:
        done = sum(t["done"] for t in p["tasks"])
        sprints = {}
        for t in p["tasks"]:
            sprints.setdefault(t["sprint"], []).append(t)
        rows = "".join(
            f'<div class="sprint"><b>{E(s)}</b>' + "".join(
                f'<div class="task{" ok" if t["done"] else ""}">{"☑" if t["done"] else "☐"} {L(t["text"])}</div>'
                for t in ts) + "</div>" for s, ts in sprints.items())
        body += (f'<h3>Current plan: {E(p["title"])} <span class="count">{done}/{len(p["tasks"])}</span></h3>'
                 f'<details><summary>Tasks by sprint</summary>{rows}</details>')
    if f.get("handoff"):
        body += f'<p class="banner">Handoff note open: {E(f["handoff"])}</p>'
    return section("roadmap", "Roadmap", body)


def decide(c, L):
    L.section()
    out = ""
    for n, d in enumerate(c.get("openDecisions", []), 1):
        refs = " ".join(L(r) for r in d.get("refs", []))
        opts = "".join(f'<li><b>{E(o["label"])}</b> {L(o.get("tradeoff", ""))}</li>' for o in d.get("options", []))
        out += (f'<div class="decision"><div class="qnum">?{n}</div><div><h3>{L(d["question"])}</h3>'
                f'<p class="muted small">{refs}</p><p>{L(d.get("why", ""))}</p><ul class="opts">{opts}</ul></div></div>')
    return section("decide", "Decisions waiting for you", out or '<p class="muted">None open.</p>')


def log(f, L):
    L.section()
    dec = "".join(f'<li><b>{E(d["id"])}</b> {L(d["title"])}</li>' for d in f["decisions"]["latest"])
    com = "".join(f'<li><code>{E(c["hash"])}</code> <span class="muted">{E(c["date"])}</span> {L(c["subject"])}</li>'
                  for c in f["recentCommits"])
    body = (f'<div class="split"><div><h3>Latest decisions</h3><ol class="timeline">{dec}</ol></div>'
            f'<div><h3>Latest commits</h3><ol class="timeline">{com}</ol></div></div>')
    return section("log", "What changed lately", body)


def glossary(c):
    rows = "".join(f'<div class="g" id="g-{slug(g["term"])}"><dt>{E(g["term"])}</dt><dd>{E(g["plain"])}</dd></div>'
                   for g in sorted(c.get("glossary", []), key=lambda g: g["term"].lower()))
    return section("glossary", "Words, explained", f'<dl class="gloss">{rows}</dl>')


def source_label(s):
    """A source is text, except a relative .html page inside the project, which is a link."""
    if isinstance(s, dict):
        return f'<a href="{E(s["href"])}">{E(s.get("label", s["href"]))}</a>'
    if s.endswith(".html") and not re.match(r"^[a-z][a-z0-9+.-]*:", s):
        return f'<a href="{E(s)}">{E(s)}</a>'
    return E(s)


def footer(c, f):
    src = ", ".join(source_label(s) for s in c.get("sources", []))
    return (f'<footer><p>Roadmap read by script from the project files at {E(f["commit"])} ({E(f["generated"])}). '
            f'Explainer written from: {src}.</p>'
            f'<p>Regenerate: <code>project-map</code> skill.</p></footer>')


def page(root, fragment):
    c = json.loads((root / "docs/map/content.json").read_text())
    f = json.loads((root / "docs/map/facts.json").read_text())
    L = Linker(c.get("glossary", []), {i["id"] for i in f["items"]})
    css = (pathlib.Path(__file__).parent.parent / "templates/map.css").read_text()
    body = (hero(c, f) + nav(c) + "<main>" + what(c, L) + flow(c, L) + build(c, L) + ways(c, L)
            + tools(c, L) + rivals(c, L) + roadmap(f, L) + decide(c, L) + log(f, L) + glossary(c)
            + "</main>" + footer(c, f))
    js = ("<script>function flip(){var r=document.documentElement,d=r.dataset.theme;"
          "var dark=d?d==='dark':matchMedia('(prefers-color-scheme: dark)').matches;"
          "r.dataset.theme=dark?'light':'dark'}"
          "var q=new URLSearchParams(location.search).get('theme');"
          "if(q==='light'||q==='dark')document.documentElement.dataset.theme=q</script>")
    head = (f'<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{E(c["project"])} project map</title><style>{css}</style>')
    if fragment:
        return f'<title>{E(c["project"])} project map</title><style>{css}</style>{body}{js}'
    return f'<!doctype html><html lang="en"><head>{head}</head><body>{body}{js}</body></html>'


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: render.py <project-root> [--fragment] [-o out.html]")
    root = pathlib.Path(sys.argv[1]).resolve()
    frag = "--fragment" in sys.argv
    default = root / ("docs/map/artifact.html" if frag else "docs/map/index.html")
    out = pathlib.Path(sys.argv[sys.argv.index("-o") + 1]) if "-o" in sys.argv else default
    out.write_text(page(root, frag))
    print(f"page: {out}  {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
