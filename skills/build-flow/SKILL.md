---
name: build-flow
description: Build anything non-trivial - short design interview, spec, plan, then test-first sprints to a usable MVP. Use for a new project, a major feature, or a design, spec or plan request. Not for small changes.
---

# Build flow

Make it possible, then beautiful, then fast. Every sprint ends in something a
user can try. Harden (limits, hostile input, auth) when real users, real data
or the network arrive.

## 1. Design

Ask a few questions at a time, each with a default: goal, audience, scope,
non-goals, constraints, risks. Propose an approach and one alternative. Push
back where it is weak. If it rests on an uncertain assumption, test that first
with the smallest probe.

## 2. Spec and plan

- `docs/SPEC.md`: what it does, and how we know it works.
- `docs/PLAN.md`: sprints of small tasks, ordered by value. Sprint 1 ends in an
  MVP. A task is one outcome and one test.
- UI: run `theme-studio` and write `DESIGN.md` before the first screen.

Get a yes on both, then commit them.

## 3. Build, one sprint at a time

For each task: failing test, simplest code that passes, run it for real, tick,
commit. Read the exit code before committing: a pipe hides failures.

Do it yourself by default. Use agents when it pays:

| Agent | When |
|---|---|
| `v-stack:tester` | long test runs, a test written without knowing the code |
| `v-stack:coder` | a task over about 250 lines, or tasks that can run apart |
| `v-stack:reviewer` | user data, money, security, file formats, releases |
| `v-stack:architect` | a design call or a blocked task |

Give each agent the whole task, the files and the done check. Verify what it
returns. Two agents never write the same files.

## 4. Land

Review the diff (`/code-review`). One question: does it break the spec or lose
data? Style goes to the backlog. Merge when green. Ask before push or deploy.
Re-plan, then start the next sprint.
