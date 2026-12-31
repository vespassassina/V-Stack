---
name: theme-studio
description: Define, try and enforce a refined UI theme for a project, on web (CSS, Tailwind) and SwiftUI. Use BEFORE building any new UI, screen, page, component or app, and before changing how an existing UI looks (layout, colour, type, spacing, dark mode, "make it look better", "polish", "redesign", "restyle"). If the project has DESIGN.md, load it and follow it; if not, run the guided theme session first. Also use to compare themes, save a theme to the library, pick fonts or a palette, or lint a project for raw colours and off-scale sizes.
---

# Theme Studio

One small `design/theme.json` per project. Scripts turn it into tokens,
CSS, Tailwind, SwiftUI and a `DESIGN.md` that agents follow. A linter checks
they did.

```bash
TS="${CLAUDE_SKILL_DIR}/scripts/ts.py"   # python3, stdlib only
```

Set `TS` in the same command that uses it: each shell call starts fresh.

```bash
# saved themes live in ~/.claude/theme-studio/library
```

## Pick the mode

- `DESIGN.md` at the project root: **Apply**.
- No `DESIGN.md`: **Define** first, then Apply.
- A throwaway page or a quick prototype: ask once. Default: `new --from quiet`,
  no interview.

## Apply: every UI change

1. Read `DESIGN.md` in full. Read `references/refinement.md` once per session.
2. Build only with tokens and the `base.css` components. Patterns and
   snippets: `references/components.md`. Avoid everything in
   `references/anti-slop.md`. Text to a minimum: no lines that explain
   the UI; a tooltip or an info button beside the thing, if it needs one.
3. Run `python3 $TS lint .` and fix every finding. A `ts-lint-ignore`
   needs a comment saying why.
4. Look at the result in light and dark: a browser screenshot for web, the simulator for iOS.
5. If the theme itself must change, edit `design/theme.json`, then
   `python3 $TS build .` and `python3 $TS check .`. Never edit generated files.

## Define: the guided session

**1. Brief.** Ask these in one message, each with a default:
- What is it, and who uses it?
- Three words for the feeling.
- Platform: web, iOS or both. Default: what the repo already uses.
- An app or site you like the look of. Optional.
- A brand colour. Optional; `python3 $TS hex '#2563eb'` turns it into knobs.

**2. Shortlist.** Pick the closest preset and two contrasting ones.

| Preset | Feels | Good for |
|---|---|---|
| quiet | calm, precise, airy | tools, settings, internal apps |
| editorial | literate, warm, serif | content, reports, docs |
| technical | dense, exact, square | dashboards, data, admin |
| warm | friendly, soft, rounded | consumer, health, onboarding |
| bold | loud, modern, high contrast | landing pages, launches |

```bash
python3 $TS new . --from quiet
python3 $TS preview . --vs editorial technical
```

**3. Show.** The preview has type, colour roles, buttons, form, table,
cards, dashboard and a phone screen, with a light/dark switch and Compare.
Publish `design/preview.html` as an Artifact so it opens on a phone, or open
it in the browser pane. Send a screenshot as well. Ask which one, and what to
change, in plain words.

**4. Tweak.** Turn words into knobs (table below), rebuild, re-preview. Each
round changes two or three knobs at most. Three rounds, then lock.

**5. Lock.**
```bash
python3 $TS build .     # tokens.json, tokens.css, base.css, theme.css, Theme.swift, DESIGN.md
python3 $TS check .     # every pair must pass
python3 $TS save . --as "Project name"
```
Then wire it in (below), add this line to the project's CLAUDE.md, and
commit with a `docs/DECISIONS.md` entry:

> UI work: read DESIGN.md first and follow it. Run theme-studio lint after.

## Words to knobs

| They say | Change |
|---|---|
| warmer | neutral hue 60–85, neutral chroma 0.012–0.018 |
| cooler, cleaner | neutral hue 240–265, neutral chroma 0.004–0.01 |
| calmer, more serious | accent chroma −0.03, radius −2, shadow none or crisp |
| livelier, more fun | accent chroma +0.04, radius +4 |
| dark first, for dim rooms | `mode: dark` |
| tighter, denser | density compact, type ratio 1.125, base −1 |
| more air | density comfy, leading +0.05 |
| bigger headings | type ratio +0.05, headingWeight +100 |
| softer | radius 10–14, shadow soft |
| sharper | radius 0–4, shadow crisp, border 1 |
| more premium | fewer colours, neutral chroma ≤0.008, tracking −0.015, serif display |
| our brand colour | `ts.py hex` → accent hue and chroma |

Font ideas by mood: `references/fonts.md`.

## theme.json knobs

| Knob | Range | Notes |
|---|---|---|
| `fonts.sans`, `display`, `mono` | Google Fonts name or `system-ui` | `displayStyle`: sans or serif |
| `type.base` | 12–22 px | 15–16 for apps, 17 for reading |
| `type.ratio` | 1.05–1.6 | 1.125 dense, 1.2 apps, 1.25+ editorial |
| `type.leading` | 1.1–2 | body line height |
| `type.headingWeight`, `tracking` | 300–900, −0.05–0.05 em | |
| `space.base` | 2–8 px | 4 almost always |
| `radius`, `border` | 0–32, 0–3 px | |
| `shadow` | none, soft, crisp | |
| `density` | compact, regular, comfy | control height 32 / 36 / 44 |
| `mode` | system, dark, light | which mode opens first; default system |
| `color.neutral` | hue 0–360, chroma 0–0.05 | the greys; most of the UI |
| `color.text` | hue 0–360, chroma 0–0.05 | optional: own ramp for text (warm text on cool greys) |
| `color.backdrop` | hue 0–360, chroma 0–0.08 | optional: `backdrop-top` grey to `backdrop-bottom` colour, a page gradient |
| `color.darkLift` | 0–0.08 | optional: raises dark-mode backgrounds and borders (OKLCH L); 0.04 reads as layered grey, not black. Light mode unchanged |
| `color.accent` | hue 0–360, chroma 0–0.37 | one colour |
| `color.success`, `warning`, `danger` | hue | |

Contrast is fixed for you: roles are generated and nudged until text
reaches 7:1 on the background, secondary text 4.5:1 and UI parts 3:1, in
both modes.

## Wiring

- **Plain web:** `<link rel="stylesheet" href="design/tokens.css">` then `design/base.css`.
- **Tailwind v4:** `@import "tailwindcss"; @import "./design/theme.css";`. It
  removes the default palette, so only theme colours exist: `bg-surface`,
  `text-text-muted`, `bg-accent text-accent-fg`.
- **SwiftUI:** add `design/Theme.swift` to the target. Use `Theme.Colors.text`,
  `Theme.Fonts.base`, `Theme.Headings.h1`, `Theme.Space.s4`, `Theme.Radius.md`.
- **Dark mode:** automatic. Web follows the system and accepts
  `data-theme="light|dark"` on `<html>`.

## Other commands

`python3 $TS presets` lists presets and saved themes.
`python3 $TS lint DIR --theme quiet` audits a project before it adopts a theme.
