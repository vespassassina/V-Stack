#!/usr/bin/env python3
"""Check the map before it ships, and say what has gone stale.

Usage: check.py <project-root>
Exit 1 on errors (broken data, secrets, missing fields). Warnings name what to refresh.
"""
import json, pathlib, re, subprocess, sys

REQUIRED = ["project", "what", "flow", "layers", "glossary", "asOf", "sourceCommit"]
LIMITS = {"detail": 140, "what": 140, "why": 140, "plain": 160}
SECRET = re.compile(r"(sk-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY)")
ROADMAP_DOCS = ["BACKLOG.md", "DECISIONS.md", "docs/PLAN.md", "docs/HANDOFF.md"]
EXPLAINER_DOCS = ["README.md", "PRODUCT.md", "ARCHITECTURE.md", "CLAUDE.md", "docs/specs"]

errors, warns = [], []


def git(root, *args):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def changed_since(root, since, paths):
    """Commits after `since` touching `paths`, minus the map's own commits (they touch facts.json)."""
    hashes = git(root, "log", "--format=%h", f"{since}..HEAD", "--", *paths).split()
    own = set(git(root, "log", "--format=%h", f"{since}..HEAD", "--", "docs/map/facts.json").split())
    return [h for h in hashes if h not in own]


def walk(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            if isinstance(v, str) and k in LIMITS and len(v) > LIMITS[k]:
                warns.append(f"{path}.{k} is {len(v)} chars (limit {LIMITS[k]}): shorten for a 12-year-old")
            walk(v, f"{path}.{k}")
    elif isinstance(node, list):
        for n, v in enumerate(node):
            walk(v, f"{path}[{n}]")
    elif isinstance(node, str) and "—" in node:
        warns.append(f"{path}: em dash")


def check_content(c, ids):
    for k in REQUIRED:
        if k not in c:
            errors.append(f"content.json: missing '{k}'")
    walk(c)
    terms = {g["term"].lower() for g in c.get("glossary", [])}
    for t in c.get("tools", []):
        if t["name"].lower() not in terms:
            warns.append(f"tool '{t['name']}' has no glossary entry")
    for r in c.get("competitors", []):
        if not r.get("url", "").startswith("http") or not r.get("checked"):
            errors.append(f"competitor '{r.get('name')}' needs a source url and a checked date")
    for d in c.get("openDecisions", []):
        for ref in d.get("refs", []):
            if ref not in ids:
                errors.append(f"open decision '{d['question'][:40]}' refers to unknown {ref}")
            elif ids[ref] in ("done", "dropped"):
                warns.append(f"open decision refers to {ref}, which is now {ids[ref]}: still open?")


def check_fresh(root, c, f):
    head = git(root, "rev-parse", "--short", "HEAD")
    # The map's own commit always moves HEAD, so only warn when the roadmap sources changed.
    if head and f.get("commit") != head:
        moved = changed_since(root, f.get("commit"), ROADMAP_DOCS)
        if moved or git(root, "cat-file", "-t", f.get("commit", "")) != "commit":
            warns.append(f"roadmap sources changed since facts.json ({f.get('commit')}): run map.sh")
    src = c.get("sourceCommit")
    if src and git(root, "cat-file", "-t", src) == "commit":
        n = len(changed_since(root, src, EXPLAINER_DOCS))
        if n:
            warns.append(f"{n} commits changed the design docs since the explainer was written ({src}): refresh content.json")
    elif src:
        warns.append(f"content sourceCommit {src} not found in git")


def check_html(root):
    for name in ("index.html", "artifact.html"):
        p = root / "docs/map" / name
        if not p.exists():
            continue
        text = p.read_text()
        if SECRET.search(text):
            errors.append(f"{name}: looks like a secret")
        if re.search(r'<script[^>]+src=|<link[^>]+href="http', text):
            errors.append(f"{name}: loads an external file; the page must work offline")
        if len(text) > 2_000_000:
            warns.append(f"{name}: {len(text) // 1024} KB, heavy for a phone")


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: check.py <project-root>")
    root = pathlib.Path(sys.argv[1]).resolve()
    d = root / "docs/map"
    try:
        c = json.loads((d / "content.json").read_text())
        f = json.loads((d / "facts.json").read_text())
    except (FileNotFoundError, json.JSONDecodeError) as e:
        sys.exit(f"ERROR {e}. Run extract.py, then write content.json (see references/content-schema.md).")
    ids = {i["id"]: i["bucket"] for i in f["items"]}
    check_content(c, ids)
    check_fresh(root, c, f)
    check_html(root)
    for w in warns:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print(f"check: {len(errors)} errors, {len(warns)} warnings")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
