#!/bin/sh
# One command: refresh the roadmap facts, draw both pages, check them, screenshot.
# Usage: map.sh <project-root>
set -e
ROOT="${1:-.}"
S="$(cd "$(dirname "$0")" && pwd)"
python3 "$S/extract.py" "$ROOT"
if [ ! -f "$ROOT/docs/map/content.json" ]; then
  echo "NO_CONTENT: write docs/map/content.json first (references/content-schema.md, Haiku)."
  exit 2
fi
python3 "$S/render.py" "$ROOT"
python3 "$S/render.py" "$ROOT" --fragment
python3 "$S/check.py" "$ROOT"
"$S/shot.sh" "$ROOT" || echo "SHOT: skipped (no Chrome found)"
