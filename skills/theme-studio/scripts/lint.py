"""Find places where code leaves the theme: raw colours, off-scale sizes, stray fonts.

Add `ts-lint-ignore` on a line to skip it, with a comment saying why.
"""
import re
from dataclasses import dataclass
from pathlib import Path

import build
import theme as theme_mod

WEB = {".css", ".scss", ".sass", ".less", ".html", ".htm", ".tsx", ".jsx", ".ts", ".js",
       ".vue", ".svelte", ".astro", ".mdx"}
SWIFT = {".swift"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", ".svelte-kit", "out",
             "DerivedData", "Pods", ".build", "vendor", "coverage", ".venv", "venv"}
GENERATED = {"tokens.css", "base.css", "theme.css", "Theme.swift", "preview.html"}

NAMED = ("red|blue|green|orange|yellow|pink|purple|gray|grey|black|white|teal|indigo|"
         "violet|navy|maroon|lime|aqua|fuchsia|silver|olive|cyan|magenta|brown|gold")
TW_HUES = ("slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|"
           "cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose")

RE_HEX = re.compile(r"(?<![&\w])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b")
RE_FUNC = re.compile(r"\b(?:rgba?|hsla?|oklch|oklab|lab|lch|hwb)\(")
RE_NAMED = re.compile(rf"\b(?:color|background(?:-color)?|border(?:-\w+)?-color|fill|stroke|outline-color)\s*:\s*({NAMED})\b",
                      re.I)
RE_PX = re.compile(r"(?<![\w.-])(\d+(?:\.\d+)?)px\b")
# Only these properties must sit on a scale; widths and heights are layout.
RE_DECL = re.compile(r"\b(padding(?:-[a-z]+)?|margin(?:-[a-z]+)?|gap|row-gap|column-gap|font-size|"
                     r"border(?:-[a-z]+)*-radius|inset|top|right|bottom|left)\s*:\s*([^;{}]+)")
RE_TW_ARB = re.compile(r"\b(?:-?[pm][xytrbl]?|gap(?:-[xy])?|space-[xy]|text|rounded(?:-[a-z]+)?|"
                       r"top|left|right|bottom|inset(?:-[xy])?)-\[(\d+(?:\.\d+)?)px\]")
RE_FONT = re.compile(r"font-family\s*:\s*([^;}\"]+)", re.I)
RE_TW = re.compile(rf"\b(?:bg|text|border|ring|outline|fill|stroke|from|via|to|divide|placeholder|accent|caret|decoration|shadow)-(?:{TW_HUES})-\d{{2,3}}\b")

RE_SW_COLOR = re.compile(r"\b(?:Color|UIColor|NSColor)\((?:red|hue|white|hex|srgbRed|displayP3Red)\s*:|#colorLiteral|Color\(\s*\"")
RE_SW_NAMED = re.compile(rf"(?:\(|\s|Color)\.({NAMED}|mint)\b(?!\w)")
RE_SW_PAD = re.compile(r"\.(padding|spacing|frame|cornerRadius)\(([^)]*)\)")
RE_SW_NUM = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)(?![\w.])")
RE_SW_FONT = re.compile(r"\.font\(\s*\.system\(size|Font\.(?:custom|system)\(\s*(?:\"|size)|\.font\(\s*\.custom\(")


@dataclass
class Finding:
    path: Path
    line: int
    rule: str
    message: str

    def __str__(self):
        return f"{self.path}:{self.line}: {self.rule}: {self.message}"


def _allowed_px(tk):
    vals = set(tk["space"].values()) | set(tk["radius"].values())
    vals |= {v["size"] for v in tk["type"].values()}
    vals |= set(tk["density"].values()) | {0, 1, 2, tk["border"]}
    return vals


def _files(root):
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.name in GENERATED:
            continue
        rel = p.relative_to(root).parts
        if any(part in SKIP_DIRS or part.startswith(".") for part in rel[:-1]):
            continue
        if rel[0] == "design" and len(rel) > 1:  # theme-studio's own output
            continue
        if p.suffix in WEB | SWIFT:
            yield p


def _web(path, n, line, allowed, fonts, out):
    for m in RE_HEX.finditer(line):
        out.append(Finding(path, n, "raw-colour", f"{m.group()} is not a theme colour. Use a role, like var(--text) or bg-surface."))
    if RE_FUNC.search(line):
        out.append(Finding(path, n, "raw-colour", "colour function outside the theme. Use a role variable."))
    for m in RE_NAMED.finditer(line):
        out.append(Finding(path, n, "raw-colour", f"named colour '{m.group(1)}'. Use a role variable."))
    for m in RE_TW.finditer(line):
        out.append(Finding(path, n, "tailwind-palette", f"{m.group()} uses Tailwind's palette. Use theme roles: bg-accent, text-text-muted."))
    sizes = [px for d in RE_DECL.finditer(line) for px in RE_PX.findall(d.group(2))]
    sizes += RE_TW_ARB.findall(line)
    for px in sizes:
        v = float(px)
        if v not in allowed:
            near = min(allowed, key=lambda a: abs(a - v))
            out.append(Finding(path, n, "off-scale", f"{px}px is off the scale. Nearest: {near}px, or use a token."))
    for m in RE_FONT.finditer(line):
        value = m.group(1)
        if "var(" in value or "inherit" in value:
            continue
        first = value.split(",")[0].strip().strip("'\"")
        if first not in fonts:
            out.append(Finding(path, n, "font", f"font '{first}' is not in the theme. Use var(--font-sans), --font-display or --font-mono."))


def _swift(path, n, line, allowed, out):
    if RE_SW_COLOR.search(line):
        out.append(Finding(path, n, "raw-colour", "hard-coded colour. Use Theme.Colors.<role>."))
    if RE_SW_NAMED.search(line) and re.search(r"foreground|background|tint|fill|stroke|Color\.", line):
        out.append(Finding(path, n, "raw-colour", "system named colour. Use Theme.Colors.<role>."))
    for m in RE_SW_PAD.finditer(line):
        for num in RE_SW_NUM.findall(m.group(2)):
            if float(num) not in allowed:
                out.append(Finding(path, n, "off-scale", f".{m.group(1)}({num}) is off the scale. Use Theme.Space or Theme.Radius."))
    if RE_SW_FONT.search(line):
        out.append(Finding(path, n, "font", "font set by hand. Use Theme.Fonts or Theme.Headings."))


def lint(root, theme_path=None):
    """theme_path: audit against another theme, e.g. before adopting one."""
    root = Path(root)
    t = theme_mod.load(theme_path or root / "design" / "theme.json")
    tk = build.tokens(t)
    allowed = _allowed_px(tk)
    fonts = set(tk["font"]["names"].values())
    out = []
    for path in _files(root):
        try:
            text = path.read_text(errors="replace")
        except OSError:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if "ts-lint-ignore" in line:
                continue
            if path.suffix in SWIFT:
                _swift(path, n, line, allowed, out)
            else:
                _web(path, n, line, allowed, fonts, out)
    return out
