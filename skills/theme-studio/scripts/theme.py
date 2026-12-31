"""Load and validate theme.json, the one file a person edits."""
import copy
import json
from pathlib import Path

import scale

DEFAULTS = {
    "name": "Untitled",
    "description": "",
    "mood": [],
    "fonts": {"sans": "Inter", "display": "Inter", "displayStyle": "sans", "mono": "JetBrains Mono"},
    "type": {"base": 16, "ratio": 1.2, "leading": 1.5, "headingWeight": 600, "tracking": -0.01},
    "space": {"base": 4},
    "radius": 6,
    "border": 1,
    "shadow": "soft",
    "density": "regular",
    "mode": "system",
    "color": {
        "neutral": {"hue": 250, "chroma": 0.01},
        "accent": {"hue": 255, "chroma": 0.15},
        "success": 150, "warning": 75, "danger": 25,
    },
}

MODES = ("system", "dark", "light")

# fonts the OS ships; never fetched from Google Fonts
SYSTEM_FONTS = {"system-ui", "SF Pro", "SF Pro Text", "SF Pro Display", "SF Mono", "ui-monospace"}


# faces Apple platforms bundle: named in the stack, never fetched (keeps a strict CSP intact)
LOCAL_FONTS = {"Didot", "Bodoni 72", "Futura", "Avenir Next", "Avenir", "Optima", "Baskerville",
               "Hoefler Text", "Gill Sans", "Helvetica Neue", "Menlo", "New York"}


class ThemeError(ValueError):
    pass


def _merge(base, over):
    out = copy.deepcopy(base)
    for k, v in over.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def _num(t, path, lo, hi):
    node = t
    for key in path:
        node = node[key]
    if not isinstance(node, (int, float)) or isinstance(node, bool) or not lo <= node <= hi:
        raise ThemeError(f"{'.'.join(path)} is {node!r}; it must be a number from {lo} to {hi}. "
                         f"Default: {_get(DEFAULTS, path)}.")


def _get(d, path):
    """A default, or 'unset' for an optional knob that has none."""
    for key in path:
        if key not in d:
            return "unset"
        d = d[key]
    return d


def normalise(raw):
    t = _merge(DEFAULTS, raw)
    for path, lo, hi in [
        (("radius",), 0, 32), (("border",), 0, 3),
        (("type", "base"), 12, 22), (("type", "ratio"), 1.05, 1.6), (("type", "leading"), 1.1, 2),
        (("type", "headingWeight"), 300, 900), (("type", "tracking"), -0.05, 0.05),
        (("space", "base"), 2, 8),
        (("color", "neutral", "hue"), 0, 360), (("color", "neutral", "chroma"), 0, 0.05),
        (("color", "accent", "hue"), 0, 360), (("color", "accent", "chroma"), 0, 0.37),
        *([(("color", "text", "hue"), 0, 360), (("color", "text", "chroma"), 0, 0.05)]
          if "text" in t["color"] else []),
        *([(("color", "backdrop", "hue"), 0, 360), (("color", "backdrop", "chroma"), 0, 0.08)]
          if "backdrop" in t["color"] else []),
        *([(("color", "darkLift"), 0, 0.08)] if "darkLift" in t["color"] else []),
        (("color", "success"), 0, 360), (("color", "warning"), 0, 360), (("color", "danger"), 0, 360),
    ]:
        _num(t, path, lo, hi)
    if t["shadow"] not in scale.SHADOWS:
        raise ThemeError(f"shadow is {t['shadow']!r}; use one of {', '.join(scale.SHADOWS)}. Default: soft.")
    if t["mode"] not in MODES:
        raise ThemeError(f"mode is {t['mode']!r}; use one of {', '.join(MODES)}. Default: system.")
    if t["density"] not in scale.DENSITY:
        raise ThemeError(f"density is {t['density']!r}; use one of {', '.join(scale.DENSITY)}. Default: regular.")
    if t["fonts"]["displayStyle"] not in ("sans", "serif"):
        raise ThemeError("fonts.displayStyle must be sans or serif. Default: sans.")
    for k in ("sans", "display", "mono"):
        if not isinstance(t["fonts"].get(k), str) or not t["fonts"][k].strip():
            raise ThemeError(f"fonts.{k} must be a font name. Default: {DEFAULTS['fonts'][k]}.")
    return t


def load(path):
    path = Path(path)
    if not path.exists():
        raise ThemeError(f"No theme at {path}. Run `ts.py new` to start from a preset.")
    try:
        raw = json.loads(path.read_text())
    except json.JSONDecodeError as e:
        raise ThemeError(f"{path} is not valid JSON: {e}") from None
    return normalise(raw)


def google_fonts_url(fonts, heading_weight=600):
    families = []
    weights = ";".join(str(w) for w in sorted({400, 500, 600, heading_weight}))
    for name in dict.fromkeys(fonts[k] for k in ("display", "sans", "mono")):
        if name in SYSTEM_FONTS or name in LOCAL_FONTS:
            continue
        families.append(f"family={name.replace(' ', '+')}:wght@{weights}")
    if not families:
        return ""
    return "https://fonts.googleapis.com/css2?" + "&".join(families) + "&display=swap"


def font_stack(name, kind):
    """kind: sans, serif or mono."""
    fallback = {
        "sans": "ui-sans-serif, system-ui, -apple-system, 'Segoe UI', sans-serif",
        "serif": "ui-serif, 'New York', Georgia, 'Times New Roman', serif",
        "mono": "ui-monospace, 'SF Mono', Menlo, Consolas, monospace",
    }[kind]
    if name in SYSTEM_FONTS:
        return fallback
    return f"'{name}', {fallback}"
