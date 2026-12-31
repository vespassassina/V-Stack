---
name: debug
description: Find the root cause before fixing. Use for a bug, a failing or flaky test, a crash, or behaviour nobody can explain.
---

# Debug

1. **Reproduce.** One command or a few steps that fail every time. No
   reproduction, no fix: add logging and get one.
2. **Read.** The whole error, the failing line, what changed last (`git log`).
3. **Narrow.** Halve the space: input, commit (`git bisect`), layer.
4. **State the cause** in one sentence that explains every symptom. Then prove
   it: predict something new and check it.
5. **Fix the cause**, not the symptom. First a test that fails for this bug.
6. **Verify.** The test passes, the reproduction is gone, the suite is green.
7. **Look around.** The same mistake elsewhere? Note why it slipped through.

Change one thing at a time. Two failed fixes: stop, say what you tried and saw,
and question the assumption underneath.
