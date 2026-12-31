#!/usr/bin/env python3
"""Pull the roadmap facts out of a project's own files and git. No model, no network.

Usage: extract.py <project-root> [-o docs/map/facts.json]

Reads docs/map/map.json for patterns; every key is optional and falls back to the
defaults below, which match the B-nn / D-nnn markdown convention. Writes facts.json.
"""
import json, re, subprocess, sys, datetime, pathlib

DEFAULTS = {
    "backlog": {"file": "BACKLOG.md",
                "pattern": r"^## ([A-Z]+-\d+) · (.+?)(?: · \*\*(.+?)\*\*)?\s*$"},
    "decisions": {"file": "DECISIONS.md",
                  "pattern": r"^\*\*([A-Z]+-\d+) · (.+?)\*\*",
                  "section": r"^## (.+)$"},
    "plan": "docs/PLAN.md",
    "handoff": "docs/HANDOFF.md",
    "latestDecisions": 12,
    # First matching rule wins. Order matters: "Done, partial" must hit partial first.
    "buckets": [
        ["dropped", r"^(supersed|dropped|cancel)"],
        ["later", r"^(planned, not now|deferred|later)"],
        ["partial", r"partial|in progress|built|except|deferred"],
        ["done", r"^done"],
    ],
    "overrides": {},
}


def load_config(root):
    path = root / "docs/map/map.json"
    cfg = json.loads(json.dumps(DEFAULTS))
    if path.exists():
        for k, v in json.loads(path.read_text()).items():
            cfg[k] = {**cfg[k], **v} if isinstance(cfg.get(k), dict) and isinstance(v, dict) else v
    return cfg


def git(root, *args):
    try:
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                              text=True, check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


def bucket_for(status, rules):
    if not status:
        return "next"
    s = status.lower()
    for name, rx in rules:
        if re.search(rx, s):
            return name
    return "next"


def items_from_plan(root, cfg):
    """Plan-driven projects: each `- [ ] ID text` task is an item. Checked is done; the
    sprint holding the first open task is next; later sprints are later."""
    p = plan(root, cfg)
    if not p:
        return []
    b = cfg["backlog"]
    current = b.get("current") or next((t["sprint"] for t in p["tasks"] if not t["done"]), None)
    out, seen = [], {}
    for t in p["tasks"]:
        if b.get("autoIds"):
            # Tasks without ids: task 3 of "Sprint C2 — Tags" becomes C2.3.
            code = re.sub(r"^Sprint\s+", "", t["sprint"]).split()[0] if t["sprint"] else "T"
            seen[code] = seen.get(code, 0) + 1
            iid, title = f"{code}.{seen[code]}", t["text"].rstrip(".")
        else:
            m = re.match(r"^(\S+)\s+(.*)$", t["text"])
            if not m:
                continue
            iid, title = m.group(1), m.group(2).rstrip(".")
        bucket = cfg["overrides"].get(iid) or ("done" if t["done"] else "next" if t["sprint"] == current else "later")
        out.append({"id": iid, "title": title, "status": "done" if t["done"] else "", "bucket": bucket, "refs": []})
    return out


def items(root, cfg):
    if cfg["backlog"].get("fromPlan"):
        return items_from_plan(root, cfg)
    path = root / cfg["backlog"]["file"]
    if not path.exists():
        return []
    rx = re.compile(cfg["backlog"]["pattern"])
    out = []
    for line in path.read_text().splitlines():
        m = rx.match(line)
        if not m:
            continue
        iid, title, status = m.group(1), m.group(2).strip(), (m.group(3) or "").strip()
        bucket = cfg["overrides"].get(iid) or bucket_for(status, cfg["buckets"])
        refs = re.findall(r"D-\d+", status)
        out.append({"id": iid, "title": title, "status": status, "bucket": bucket, "refs": refs})
    return sorted(out, key=lambda i: int(re.sub(r"\D", "", i["id"]) or 0))


def decisions(root, cfg):
    d = cfg["decisions"]
    path = root / d["file"]
    if not path.exists():
        return {"count": 0, "latest": []}
    rx, sx = re.compile(d["pattern"]), re.compile(d["section"])
    section, found = "", []
    for line in path.read_text().splitlines():
        s = sx.match(line)
        if s:
            section = s.group(1).strip()
        m = rx.match(line)
        if m:
            found.append({"id": m.group(1), "title": m.group(2).rstrip("."), "section": section})
    found.sort(key=lambda x: int(re.sub(r"\D", "", x["id"])))
    return {"count": len(found), "latest": found[-cfg["latestDecisions"]:][::-1]}


def plan(root, cfg):
    path = root / cfg["plan"]
    if not path.exists():
        return None
    title, sprint, tasks = "", "", []
    for line in path.read_text().splitlines():
        if line.startswith("# ") and not title:
            title = line[2:].strip()
        elif line.startswith("## "):
            sprint = line[3:].strip()
        m = re.match(r"^\s*- \[( |x|X)\] (.+)", line)
        if m:
            tasks.append({"sprint": sprint, "done": m.group(1) != " ", "text": m.group(2).strip()})
    return {"title": title, "file": cfg["plan"], "tasks": tasks}


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: extract.py <project-root> [-o out.json]")
    root = pathlib.Path(sys.argv[1]).resolve()
    out = pathlib.Path(sys.argv[sys.argv.index("-o") + 1]) if "-o" in sys.argv else root / "docs/map/facts.json"
    cfg = load_config(root)
    log = git(root, "log", "-8", "--pretty=%h\x1f%cs\x1f%s")
    handoff = root / cfg["handoff"]
    facts = {
        "generated": datetime.date.today().isoformat(),
        "commit": git(root, "rev-parse", "--short", "HEAD"),
        "commitDate": git(root, "log", "-1", "--pretty=%cs"),
        "branch": git(root, "branch", "--show-current"),
        "recentCommits": [dict(zip(("hash", "date", "subject"), l.split("\x1f"))) for l in log.splitlines() if l],
        "items": items(root, cfg),
        "decisions": decisions(root, cfg),
        "plan": plan(root, cfg),
        "handoff": handoff.read_text().splitlines()[0].lstrip("# ").strip() if handoff.exists() else None,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(facts, indent=1, ensure_ascii=False) + "\n")
    counts = {}
    for i in facts["items"]:
        counts[i["bucket"]] = counts.get(i["bucket"], 0) + 1
    print(f"facts: {out}  items={len(facts['items'])} {counts}  decisions={facts['decisions']['count']}  commit={facts['commit']}")


if __name__ == "__main__":
    main()
