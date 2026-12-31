#!/bin/sh
# Add the V-Stack files to a project. Adds what is missing, overwrites nothing.
# Usage: start.sh [project-dir]
set -eu
T="$(cd "$(dirname "$0")/../templates" && pwd)"
ROOT="${1:-.}"
mkdir -p "$ROOT"
cd "$ROOT"
git rev-parse --git-dir >/dev/null 2>&1 || git init -q

add() { # template target
  if [ -e "$2" ]; then echo "kept   $2"; return; fi
  mkdir -p "$(dirname "$2")"
  cp "$T/$1" "$2"
  echo "added  $2"
}

add CLAUDE.md    CLAUDE.md
add PLAN.md      docs/PLAN.md
add DECISIONS.md docs/DECISIONS.md

# A repo with hooks of its own keeps them.
hooks="$(git config core.hooksPath || true)"
if [ -n "$hooks" ] && [ "$hooks" != .githooks ]; then
  echo "kept   hooks in $hooks (not changed)"
elif [ -z "$hooks" ] && [ -e "$(git rev-parse --git-path hooks/pre-commit)" ]; then
  echo "kept   existing pre-commit hook (not changed)"
else
  add pre-commit .githooks/pre-commit
  chmod +x .githooks/pre-commit
  git config core.hooksPath .githooks
fi
