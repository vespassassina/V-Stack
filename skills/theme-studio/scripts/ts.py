#!/usr/bin/env python3
"""theme-studio: one entry point.

  ts.py presets                         list presets and saved themes
  ts.py new [DIR] --from NAME           start design/theme.json from a preset or saved theme
  ts.py build [DIR]                     write tokens, CSS, Tailwind, Swift, DESIGN.md
  ts.py check [DIR]                     contrast of every colour pair, light and dark
  ts.py preview [DIR] [--vs NAME ...]   specimen page; compare with presets or saved themes
  ts.py lint [DIR] [--theme NAME]       find raw colours, off-scale sizes, stray fonts
  ts.py save [DIR] [--as NAME]          store the project's theme in the library
  ts.py hex '#2563eb'                   hue and chroma of a brand colour, for theme.json
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build  # noqa: E402
from color import contrast  # noqa: E402
import palette  # noqa: E402
import theme  # noqa: E402

SKILL = Path(__file__).resolve().parent.parent
PRESETS = SKILL / "presets"
# Outside the plugin folder, which an update replaces.
LIBRARY = Path.home() / ".claude" / "theme-studio" / "library"


def slug(name):
    return "".join(c if c.isalnum() else "-" for c in name.lower()).strip("-")


def find_theme(name):
    """A preset or library theme by name, or a path to a theme.json."""
    p = Path(name)
    if p.suffix == ".json" and p.exists():
        return p
    if p.is_dir() and (p / "design" / "theme.json").exists():
        return p / "design" / "theme.json"
    for folder in (LIBRARY, PRESETS):
        candidate = folder / f"{slug(name)}.json"
        if candidate.exists():
            return candidate
    known = ", ".join(sorted(f.stem for f in [*PRESETS.glob("*.json"), *LIBRARY.glob("*.json")]))
    raise theme.ThemeError(f"No theme called {name!r}. Known: {known}.")


def cmd_presets(a):
    for label, folder in (("Presets", PRESETS), ("Library", LIBRARY)):
        files = sorted(folder.glob("*.json"))
        print(f"{label}:" + ("" if files else " none yet"))
        for f in files:
            t = json.loads(f.read_text())
            print(f"  {f.stem:<14} {t.get('description', '')}")


def cmd_new(a):
    target = Path(a.dir) / "design" / "theme.json"
    if target.exists() and not a.force:
        raise theme.ThemeError(f"{target} exists. Use --force to replace it.")
    src = find_theme(a.source)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(src, target)
    print(f"Wrote {target} from {src.stem}.")
    cmd_build(a)


def cmd_build(a):
    for p in build.build(a.dir):
        print(f"  wrote {p}")
    failing = _check(Path(a.dir) / "design" / "theme.json", quiet=True)
    if failing:
        print(f"Warning: {failing} contrast pairs fail. Run `ts.py check`.")


def _check(path, quiet=False):
    t = theme.load(path)
    bad = 0
    for mode in ("light", "dark"):
        roles = palette.roles(t["color"], mode)
        fails = palette.check(roles)
        bad += len(fails)
        if quiet:
            continue
        print(f"{mode}:")
        for fg, bg, minimum in palette._pairs(roles):
            ratio = contrast(roles[fg], roles[bg])
            mark = "ok  " if ratio >= minimum else "FAIL"
            print(f"  {mark} {fg:<14} on {bg:<14} {ratio:5.2f}  (min {minimum})")
    return bad


def cmd_check(a):
    sys.exit(1 if _check(Path(a.dir) / "design" / "theme.json") else 0)


def cmd_preview(a):
    import preview
    out = preview.write(Path(a.dir), [find_theme(v) for v in a.vs], a.out)
    print(out)


def cmd_lint(a):
    import lint
    findings = lint.lint(Path(a.dir), find_theme(a.theme) if a.theme else None)
    for f in findings:
        print(f)
    print(f"{len(findings)} finding(s).")
    sys.exit(1 if findings else 0)


def cmd_save(a):
    src = Path(a.dir) / "design" / "theme.json"
    t = theme.load(src)
    name = a.name or t["name"]
    LIBRARY.mkdir(parents=True, exist_ok=True)
    dest = LIBRARY / f"{slug(name)}.json"
    if dest.exists() and not a.force:
        raise theme.ThemeError(f"{dest.stem} is already in the library. Use --force to replace it.")
    raw = json.loads(src.read_text())
    raw["name"] = name
    dest.write_text(json.dumps(raw, indent=2) + "\n")
    print(f"Saved {name} to {dest}.")


def cmd_hex(a):
    from color import hex_to_oklch
    L, C, H = hex_to_oklch(a.value)
    print(f'{a.value}: lightness {L:.2f}, "hue": {H:.0f}, "chroma": {min(C, 0.37):.3f}')


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ts.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("presets").set_defaults(fn=cmd_presets)
    p = sub.add_parser("new")
    p.add_argument("dir", nargs="?", default=".")
    p.add_argument("--from", dest="source", default="quiet")
    p.add_argument("--force", action="store_true")
    p.set_defaults(fn=cmd_new)
    for name, fn in (("build", cmd_build), ("check", cmd_check), ("lint", cmd_lint)):
        p = sub.add_parser(name)
        p.add_argument("dir", nargs="?", default=".")
        if name == "lint":
            p.add_argument("--theme", help="audit against a preset or saved theme instead")
        p.set_defaults(fn=fn)
    p = sub.add_parser("preview")
    p.add_argument("dir", nargs="?", default=".")
    p.add_argument("--vs", nargs="*", default=[], help="presets, saved themes or theme.json paths")
    p.add_argument("--out", default=None, help="output file; default design/preview.html")
    p.set_defaults(fn=cmd_preview)
    p = sub.add_parser("save")
    p.add_argument("dir", nargs="?", default=".")
    p.add_argument("--as", dest="name")
    p.add_argument("--force", action="store_true")
    p.set_defaults(fn=cmd_save)
    p = sub.add_parser("hex")
    p.add_argument("value")
    p.set_defaults(fn=cmd_hex)
    a = ap.parse_args(argv)
    try:
        a.fn(a)
    except theme.ThemeError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
