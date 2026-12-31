# V-Stack

A small dev stack for Claude Code. One loop: set up, plan, build test-first, check.

It is for one person, or a few, building software with an agent. It keeps the
agent honest: a test before the code, a real run before "done", a question
before anything you cannot undo.

## Install

```bash
claude plugin marketplace add vespassassina/V-Stack
```

```bash
claude plugin install v-stack@v-stack
```

Then open a project and say **"set up this project"**.

## What you get

| Skill | Use it to |
|---|---|
| `start` | add CLAUDE.md, plan, decision log and a test hook to a project |
| `build-flow` | take a new project or big feature from idea to MVP |
| `debug` | find the cause before fixing |
| `theme-studio` | define a UI theme and lint against it, web and SwiftUI |
| `project-map` | one visual page: what the project is and where it stands |

Four agents, used only when they pay: `tester` (Haiku), `coder` (Sonnet),
`reviewer` (Sonnet), `architect` (Opus).

## Needs

Claude Code, git, Python 3. Chrome only for project-map screenshots.

## Works well with

Not included. Get them from their authors.

- [gstack](https://github.com/garrytan/gstack): browser QA and more
- [artifactkit](https://github.com/vespassassina/artifactkit): single-file HTML pages
- [Anthropic skills](https://github.com/anthropics/skills): documents and design

## Change it

Edit the files, then check:

```bash
claude plugin validate .
```

```bash
(cd skills/theme-studio && python3 -m unittest discover -s tests)
```

Secret check on commit: `git config core.hooksPath .githooks`.
