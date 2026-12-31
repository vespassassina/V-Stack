"""Ramps and semantic colour roles from a few hue/chroma knobs.

Twelve steps per ramp, Radix-style: 1-2 backgrounds, 3-5 component fills,
6-8 borders, 9-10 solid fills, 11-12 text. Roles are picked from the steps,
then nudged in lightness until every pair in PAIRS passes.
"""
import color

LIGHT_L = [0.993, 0.978, 0.955, 0.932, 0.905, 0.872, 0.825, 0.745, 0.60, 0.555, 0.47, 0.24]
DARK_L = [0.165, 0.195, 0.235, 0.265, 0.295, 0.335, 0.395, 0.48, 0.60, 0.65, 0.80, 0.955]
# Backgrounds carry less chroma than solids; text keeps a little.
CHROMA_F = [0.12, 0.2, 0.35, 0.45, 0.55, 0.62, 0.72, 0.85, 1.0, 1.0, 0.8, 0.35]

# (foreground role, background role, minimum ratio). 4.5 text, 3 UI parts.
PAIRS = [
    ("text", "bg", 7.0), ("text", "surface", 7.0),
    ("text-muted", "bg", 4.5), ("text-muted", "surface", 4.5),
    ("text-subtle", "bg", 3.0),
    ("border-strong", "bg", 3.0),
    ("accent-text", "bg", 4.5), ("accent-text", "accent-subtle", 4.5),
    ("accent-fg", "accent", 4.5), ("accent-fg", "accent-hover", 4.5),
    ("focus", "bg", 3.0),
    ("success-text", "bg", 4.5), ("warning-text", "bg", 4.5), ("danger-text", "bg", 4.5),
    ("danger-fg", "danger", 4.5),
]


LIFTED_STEPS = 8  # steps 1-8 (backgrounds, fills, borders); text steps stay put


def ramp(hue, chroma, mode, lift=0.0):
    """lift raises the dark-mode background and border steps, so a dark UI
    reads as layered grey rather than near-black. Light mode ignores it."""
    Ls = LIGHT_L if mode == "light" else [
        L + (lift if i < LIFTED_STEPS else 0) for i, L in enumerate(DARK_L)]
    return [color.oklch_to_hex(L, chroma * f, hue) for L, f in zip(Ls, CHROMA_F)]


def _push(fg, bg, minimum, mode, keep_hue=True):
    """Move fg lightness away from bg until the pair passes."""
    L, C, H = color.hex_to_oklch(fg)
    step = -0.01 if color.luminance(bg) > 0.18 else 0.01
    for _ in range(100):
        if color.contrast(fg, bg) >= minimum:
            return fg
        L = min(max(L + step, 0), 1)
        fg = color.oklch_to_hex(L, C, H)
    return fg


def _solid_and_fg(solid, minimum=4.5):
    """Pick white or near-black text for a solid fill; darken the fill if neither passes."""
    white, ink = "#ffffff", "#111111"
    for _ in range(60):
        best = max((white, ink), key=lambda t: color.contrast(t, solid))
        if color.contrast(best, solid) >= minimum:
            return solid, best
        L, C, H = color.hex_to_oklch(solid)
        solid = color.oklch_to_hex(L - 0.01, C, H)
    return solid, white


def roles(c, mode):
    lift = c.get("darkLift", 0.0) if mode == "dark" else 0.0
    n = ramp(c["neutral"]["hue"], c["neutral"]["chroma"], mode, lift)
    a = ramp(c["accent"]["hue"], c["accent"]["chroma"], mode, lift)
    r = {
        "bg": n[0], "surface": n[1], "surface-hover": n[2], "surface-active": n[3],
        "border-subtle": n[4], "border": n[5], "border-strong": n[7],
        "text-subtle": n[8], "text-muted": n[10], "text": n[11],
        "accent-subtle": a[2], "accent-subtle-hover": a[3], "accent-border": a[6],
        "focus": a[7], "accent-text": a[10],
    }
    if mode == "light":
        r["surface"] = "#ffffff"  # cards sit on a slightly tinted page
    r["accent"], r["accent-fg"] = _solid_and_fg(a[8])
    # hover moves away from its text colour, so it never loses contrast
    L, C, H = color.hex_to_oklch(r["accent"])
    r["accent-hover"] = color.oklch_to_hex(L + (-0.04 if r["accent-fg"] == "#ffffff" else 0.04), C, H)

    for name in ("success", "warning", "danger"):
        s = ramp(c[name], 0.15, mode, lift)
        r[f"{name}-subtle"], r[f"{name}-text"] = s[2], s[10]
        r[name], r[f"{name}-fg"] = _solid_and_fg(s[8])

    # Optional separate text ramp: cool backgrounds with warm text, or the reverse.
    if "text" in c:
        t = ramp(c["text"]["hue"], c["text"]["chroma"], mode)
        r.update({"text-subtle": t[8], "text-muted": t[10], "text": t[11]})
    # Optional backdrop: a two-tone page gradient with real colour, which bg
    # cannot carry (backgrounds get little chroma). Grey at the top, hue below.
    if "backdrop" in c:
        h, ch = c["backdrop"]["hue"], c["backdrop"]["chroma"]
        top, bottom = (0.25, 0.20) if mode == "dark" else (0.97, 0.93)
        r["backdrop-top"] = color.oklch_to_hex(top, 0.006, h)
        r["backdrop-bottom"] = color.oklch_to_hex(bottom, ch, h)

    for fg, bg, minimum in _pairs(r):
        if fg.endswith("-fg"):
            continue
        r[fg] = _push(r[fg], r[bg], minimum, mode)
    return r


def _pairs(r):
    extra = [(fg, b, m) for b in ("backdrop-top", "backdrop-bottom") if b in r
             for fg, m in (("text", 7.0), ("text-muted", 4.5), ("accent-text", 4.5))]
    return PAIRS + extra


def check(roles_):
    """List of (fg, bg, ratio, minimum) for every failing pair."""
    out = []
    for fg, bg, minimum in _pairs(roles_):
        ratio = color.contrast(roles_[fg], roles_[bg])
        if ratio < minimum:
            out.append((fg, bg, round(ratio, 2), minimum))
    return out
