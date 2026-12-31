# content.json — the explainer layer

Written by a cheap model (Haiku) from the project's docs, checked by `check.py`, drawn by
`render.py`. The roadmap (`facts.json`) is never written by hand; this file is.

## Rules for the writer

- Reader is a smart 12-year-old. Short sentences. Plain words. One idea per bullet.
- Every technical word used anywhere goes in `glossary` with a one-line plain meaning and,
  where it helps, an everyday comparison ("like a ...").
- Facts only from the project's files or a named web source. No guesses. Unknown: leave it out.
- No marketing words. No em dashes.
- Max lengths: `detail`/`what`/`why` 140 characters, bullets 120, glossary `plain` 160.
- Competitors: name, what they do, how this project differs, and a source URL. Only ones you
  can source; mark `"checked": "YYYY-MM-DD"`.
- `openDecisions`: only questions the docs show are open and need the user. Each names the
  item ids it touches and 2–3 options with one-line trade-offs.

## Shape

```json
{
  "project": "Public name",
  "codeName": "Name in code (optional)",
  "tagline": "One line",
  "asOf": "YYYY-MM-DD",
  "sourceCommit": "short hash the content was written against",
  "what": { "oneLiner": "...", "bullets": ["..."] },
  "whoFor": ["..."],
  "rules": [{ "name": "Short rule", "why": "Plain reason" }],
  "flow": { "title": "How it works", "steps": [{ "label": "Log", "detail": "..." }] },
  "layers": { "title": "How the code is stacked", "note": "arrow meaning",
              "items": [{ "name": "UI", "role": "...", "example": "..." }] },
  "components": [{ "name": "...", "what": "...", "group": "App | Package | Outside" }],
  "strategies": [{ "name": "...", "why": "..." }],
  "processes": [{ "name": "...", "steps": ["..."] }],
  "tools": [{ "name": "...", "use": "...", "kind": "Language | Apple | Library | Service | Agent | Docs" }],
  "competitors": [{ "name": "...", "does": "...", "differs": "...", "url": "https://...", "checked": "YYYY-MM-DD" }],
  "openDecisions": [{ "question": "...", "refs": ["B-91"], "why": "...",
                      "options": [{ "label": "...", "tradeoff": "..." }] }],
  "glossary": [{ "term": "SwiftData", "plain": "..." }],
  "sources": ["PRODUCT.md", "https://..."]
}
```

`layers.items` run top to bottom. `flow.steps` run left to right, 3–7 steps.
