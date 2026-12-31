# What makes a UI look refined

Check each screen against this before calling it done.

## Type
- One sans for UI, at most one display face. Two families total, three with mono.
- Sizes only from the scale. Most screens need three: `sm`, `base`, one heading.
- Hierarchy by weight and colour first, size second. A muted label beats a smaller one.
- Body line length 50–75 characters (`max-width: 65ch`).
- Headings: tighter line height, slight negative tracking, `text-wrap: balance`.
- Numbers in tables and stats: tabular figures, right-aligned, mono if columns must line up.
- Sentence case for buttons, titles and labels. No ALL CAPS except tiny eyebrow labels.

## Space
- Every gap from the scale. Use fewer steps: 4, 8, 12, 16, 24, 32, 48 cover most screens.
- Related things closer than unrelated ones. Space inside a group < space between groups.
- Generous outer padding; tight inner padding. Cards: `space-5` or `space-6` inside.
- Align to one left edge. Text in cards lines up with headings outside them.
- Prefer space over dividers. Prefer a divider over a box.

## Colour
- 90% neutral. The accent marks one thing per view: the primary action or the current item.
- Three text levels only: `text`, `text-muted`, `text-subtle`.
- Status colours for status only, never decoration.
- Backgrounds step by tiny amounts: `bg` → `surface` → `surface-hover`. No loud panels.
- Never pure black text on pure white in long reading; the roles handle this.

## Shape and depth
- One radius family: controls `md`, cards `lg`, pills `full`. Nested corners: inner radius = outer − padding.
- Borders 1px and quiet (`border-subtle`). Inputs use `border`.
- Shadows only on things that float. One shadow per elevation level.

## States
- Hover, active, focus-visible, disabled on everything interactive.
- Loading: keep the layout; skeleton or inline spinner, not a full-screen blocker.
- Empty states: say what goes here and give the one action that fills it.
- Errors next to the field, saying what went wrong and how to fix it.

## Content
- Labels say what, buttons say the verb: "Save changes", not "OK".
- Realistic sample data in mockups. Names, amounts and dates that look real.
- Icons from one set, one stroke width, same size as the text cap height or 16/20px.

## Motion
- 120–200 ms, ease-out. Only colour, opacity and small transforms.
- Respect `prefers-reduced-motion`.

## Layout
- One clear primary area per screen. Secondary navigation recedes.
- Content width capped (`max-width` ~1120px for apps, ~720px for reading).
- Mobile first at 375px: 16px side gutters, 44px touch targets, no horizontal scroll.
