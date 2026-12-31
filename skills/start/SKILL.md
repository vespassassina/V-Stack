---
name: start
description: Set up a project for the V-Stack loop. Use when the user asks to start a new project, set up or onboard a repo, or add V-Stack to one.
---

# Start

1. Run the script. It only adds what is missing and overwrites nothing.

```bash
sh "${CLAUDE_SKILL_DIR}/scripts/start.sh" .
```

2. Fill the blanks in `CLAUDE.md`: what the project is, and the build, test and
   run commands. Read them from the repo. Ask only what you cannot find.
3. Put the fast test command in `TEST=` in `.githooks/pre-commit`.
4. Prove the hook: break a test, try a commit, see it refused, restore.
5. Report what was added, what already existed, and whether the hook works.

Then: a new project or large feature goes to `build-flow`. Anything small, just
do it, test first.
