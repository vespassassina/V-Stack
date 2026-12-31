---
name: project-map
description: "One visual page per project that explains it simply and doubles as its live roadmap. Use when the user asks to explain, map, visualise or roadmap a project, or after a backlog item or decision lands in a project with docs/map/."
---

# Project map

One page per project: `docs/map/index.html` in the repo, plus a pinned private Artifact.
Visual first. Text short. Every technical word links to a plain meaning.

```bash
PM="${CLAUDE_SKILL_DIR}/scripts"   # set it in the same command that uses it
```

## Two layers, two costs

| Layer | File | Written by | When |
|---|---|---|---|
| Roadmap facts | `docs/map/facts.json` | `extract.py`, no model | every refresh |
| Explainer | `docs/map/content.json` | Haiku agent (`tester`), schema in `references/content-schema.md` | first time, and when `check.py` says the design docs moved |
| Page | `index.html`, `artifact.html` | `render.py`, no model | every refresh |

Never hand-write the HTML. Never hand-edit `facts.json`. Fix the source doc or `map.json`.

## Refresh (the usual case)

1. Work in the project's worktree or branch, never the main checkout if the project forbids it.
2. `$PM/map.sh <root>`: extract, render both pages, check, screenshot.
3. `check.py` warnings tell you what is stale:
   - "roadmap sources changed": run map.sh again.
   - "commits changed the design docs": send Haiku to update `content.json` (step 4 of First time).
   - "open decision refers to B-nn, which is now done": ask the user, or drop it from `openDecisions`.
4. Look at `docs/map/shots/*.png` (Read them). Desktop, phone, dark.
5. Republish the Artifact with the same `artifact.html` path, so the pinned link stays.
6. Commit `docs/map/` (not `shots/`) with the work it reflects.

## First time in a project

1. `$PM/extract.py <root>`. Read the bucket counts. If the backlog or decision log uses other
   patterns, write `docs/map/map.json` (keys: `backlog.file/pattern`, `decisions.file/pattern/section`,
   `plan`, `handoff`, `buckets`, `overrides` per item id). A project whose backlog is the plan's
   checkboxes (`- [ ] S1.2 text`) sets `backlog.fromPlan: true`: checked is done, the sprint with
   the first open task is next, later sprints are later. Tasks with no ids add `backlog.autoIds: true`
   (task 3 of "Sprint C2" becomes C2.3); `backlog.current` names the next sprint's heading when the
   first open task is a leftover. Rerun until the counts match the docs.
2. Gitignore `docs/map/shots/` and `docs/map/artifact.html`.
3. Spawn one `v-stack:tester` agent, `model: haiku`, in the background. Prompt: the schema file path,
   the project root, which docs to read (README, CLAUDE.md, product and architecture docs, backlog
   status, latest spec), facts you already know, the open decisions you see (owner's call, 2–3
   options), and: source 5–7 competitors with WebSearch, URL plus checked date, else omit. Never
   let it read `.env*` or secrets. Output only `docs/map/content.json`, then run `check.py`.
4. `$PM/map.sh <root>`; fix every ERROR; read every WARN.
5. Look at the shots. Fix layout in `templates/map.css` only if it is broken for all projects.
6. Publish `docs/map/artifact.html` with the Artifact tool (`icon: map`). Pin it when the user
   wants it on top. Record the URL in the project's `docs/map/map.json` as `"artifact"`.
7. Add to the project's CLAUDE.md, once:
   > Project map: after a backlog item changes status or a decision is logged, run
   > run the `project-map` skill to refresh `docs/map/` and the map Artifact.
8. DECISIONS entry in the same commit if the project keeps one.

## Rules

- Facts only from the repo or a named web source. A blank beats a guess.
- `openDecisions` are questions for the user, not tasks. Each names its item ids.
- Cheapest model that can do it: scripts first, Haiku for words, nothing bigger unless Haiku's
  text fails `check.py` twice or reads wrong to you.
- The page works offline, no external scripts. `check.py` enforces it and scans for secrets.
- A public publish is the user's call; Artifacts start private.

## Files

- `scripts/extract.py` roadmap from markdown and git
- `scripts/render.py` page from the two JSON files; `--fragment` for the Artifact
- `scripts/check.py` schema, sources, freshness, secrets, offline
- `scripts/map.sh` all of it; `scripts/shot.sh` screenshots via headless Chrome
- `templates/map.css` the look, light and dark, phone width
- `references/content-schema.md` what Haiku writes
