---
name: fix
description: Fix an AL bug - reproduce it, write a regression test that fails for the right reason, fix, compile, re-run. Use for "fix BCD-123", "this error happens when...", "bug in...".
---

# /fix — bug fix, regression test first

> While this skill runs, its way of working replaces any other AL workflow guidance in context
> (approval gates, task folders, plan files, agent routing). Project facts (the repo's
> `CLAUDE.md`) and the user's own instructions still apply.

1. **Read the evidence**: ticket (with all comments), error text, then the *Evidence sources* in
   `${CLAUDE_SKILL_DIR}/../../rules/al.md`: telemetry for when and how often it fails, real data
   shapes for the records involved, standard-BC source for base-app behaviour. If the ticket was
   refined in a meeting, run `/bc-lean:refinement` too.
2. **Find the cause in the code.** State it in one or two sentences with `file:line`. If you
   cannot find it with reasonable confidence, stop and show what you found before changing code.
   Then list every other path into the code you'll change (callers, event subscribers, job queue
   and API entry points, later triggers such as apply or settlement): the same bug often has a
   second way in that the report didn't mention. The fix and the test must cover each one.
2b. **Say back what you understood — then STOP**, unless the bug is trivial and obvious (step 3).
   In a few lines: the cause, the paths affected, the intended behaviour after the fix, what you
   will *not* change, and any open question or conflict between ticket, meetings and code. Wait
   for the user to confirm or correct it before writing the test or the fix.
3. **Trivial and obvious** (typo, missing filter, wrong field): fix it, compile, done. No test
   unless the user asks.
4. **Otherwise**: write the regression test first. It must fail for the reason in the bug, not
   for a setup error. Run it if the setup allows (`/bc-lean:test`); if not, say the red run is still
   owed.
5. Fix the code with the smallest correct change. Compile app, test app and dependents. If the
   app's `README.md` or reference doc describes the behaviour you changed, update it too.
6. Re-run the test (and the test app). Self-review the diff once against `${CLAUDE_SKILL_DIR}/../../rules/al.md`.
7. Summarise: cause, fix, test, whether it ran. If the final diff is large or risky (defined in
   `${CLAUDE_SKILL_DIR}/../../rules/al.md`), name the reason in one line and propose
   `/bc-lean:review`, or `/bc-lean:ship` as a draft for the PR bot;
   otherwise offer `/bc-lean:ship`. Do not commit or push unless asked.
