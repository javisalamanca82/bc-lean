---
name: ticket
description: Take a ticket (e.g. BCD-123) or a plain request to a working, compiled, tested AL change on a branch - reads the ticket and its refinement meetings, says back what it understood and waits for confirmation, then builds; no plan or spec files. Use for "do BCD-123", "implement this ticket", "build this feature".
---

# /ticket — ticket to working change

> While this skill runs, its way of working replaces any other AL workflow guidance in context
> (approval gates, task folders, plan files, agent routing). Project facts (the repo's
> `CLAUDE.md`) and the user's own instructions still apply.

The code is the source of truth. No requirement, plan or scenario files before it: what was decided
goes in the code and the tests, and `/bc-lean:ship` writes the as-built record once the code is final.

## 1. Understand (minutes, not hours)
- Read the ticket: description, acceptance criteria, all comments.
- Read what the meetings said: run `/bc-lean:refinement` for the ticket (Jira refinement notes,
  the refinement recording, workshop transcripts, the sizing Slack channel). Precedence:
  acceptance criteria > ticket text and Jira refinement notes > transcript > Slack.
- Read the code it touches. Read the repo's `CLAUDE.md` and `${CLAUDE_SKILL_DIR}/../../rules/al.md`.
- Use the rules' *Evidence sources* where the ticket depends on them: standard-BC behaviour,
  real data shapes (existing values, statuses, volumes), telemetry for anything that fails today.

## 1b. Trace every path into the code you'll change
Before deciding on a fix, list every way execution reaches the procedures you plan to change:
callers (`Grep` the procedure name across the repo), event subscribers and publishers involved,
job queue / task entry points, API pages, and posting-time vs. later (e.g. settlement, apply,
re-run) triggers. For each path, write one line: how it gets there and what the planned change
does on it. A ticket's technical note describes the path someone saw, not necessarily all of them.
If a path changes the design, prefer the fix that is correct on every path. Keep this list in the
final summary (not in a file).

## 1c. Say back what you understood — then STOP
Before any branch or code, show the user (in chat, ~8–12 lines, a few more when the design is
open, no file):
- **What changes for the user**, in business terms (who does what, what they'll see).
- **One worked example** when there is a business rule (amounts, dates, statuses, who is included):
  real-looking values in, expected result out ("invoice 1,000 EUR, credit memo 200 → the customer
  sees 800"). Pick the case most likely to be misread, not the obvious one. It becomes a test.
- **In scope / out of scope**, including anything refinement cut, split or deferred.
- **Approach** in 1–3 lines, and where it differs from the ticket's technical note and why
  (paths from 1b). **Design genuinely open** (two or more real options, cross-company, async, data
  migration): 2–3 options instead, each with its main pro and con, and your pick. Never invent
  options to fill the list; if one pattern clearly fits, say which and move on.
- **Hard to undo**, only if there is any: new tables and keys, field types and lengths, data
  upgrades, public APIs and events, object or field IDs others will depend on. One line each with
  what you'd choose, for the user to confirm.
- **Conflicts between sources** (ticket vs. AC vs. meeting vs. code), each with both sides and
  which one you'll follow.
- **Tests**, one line on the approach and one on where they'll run:
  - *Test first* when the business rule is clear (posting, amounts, statuses): one test per
    acceptance criterion.
  - *Build first, then prove* when the design is still open: run the tests once with the change
    switched off.
  - *No automated test* for layouts, captions or setup data: name the UAT step instead.
  - Where: the result of `/bc-lean:test`'s container check (read-only). If running them would
    replace another build, give the options here so the user decides now, not mid-build.
- **Defaults you'd choose** and **open questions**.

**Wait for the user** to confirm or correct it. Apply their corrections and show the changed lines
again if the scope or approach moved. Only build once they confirm. This is the one stop before
building; after it, ask only when something new blocks you.

## 2. Branch
Create the branch the project's convention names (e.g. `feature/BCD-123-short-slug` off `main`),
unless the user is already on one for this ticket.

## 3. Decide how to build
- **Design is clear, or the user picked an option in 1c:** just build it.
- **Words couldn't settle it** (the user wants to see the options in code, or the choice depends on
  something only code can show): build 2–3 small prototypes in parallel worktrees (subagents), each
  the thinnest version that compiles and shows the shape. Compare them in a short table (size, risk, fit with the app) and
  let the user pick. Then continue on the chosen one and delete the rest.

## 4. Build
Check object IDs are free across the whole repo before using them. Follow the test approach
confirmed in 1c (test rules in `${CLAUDE_SKILL_DIR}/../../rules/al.md`):
- **Test first:** write the acceptance tests, plus only the empty objects or procedures they need
  to compile. Run them (`/bc-lean:test`, red run) and check each fails for the right reason. Then
  write the change and run them green.
- **Build first, then prove:** write the change and its tests, run them green, then switch the
  change off, run them red, and restore it. Check `git diff` is the same as before.
- A test that passes without the change pins nothing: rewrite or delete it.
- Can't run them (no container, or the user chose CI)? Carry on, and report every test as "written,
  not executed, red run owed".

Then, in every case:
- Compile the app, its test app, and dependents if a shared base app changed. Fix until clean,
  zero new warnings.
- If behaviour, setup or a user-visible flow changed, update the app's own docs (its `README.md`
  or reference doc) in the same change. Docs describe the code as it now is; no new doc files
  unless the app has none. Confluence pages only via `/bc-lean:docs`, when the user asks.

## 5. Self-review (one pass, in this session)
Read the full diff against the base branch as a reviewer would: `${CLAUDE_SKILL_DIR}/../../rules/al.md` always-fix items,
the correctness walk, the project's review checklist if it has one (e.g. `.moxly/REVIEW.md`).
Fix what you find. Don't spawn a reviewer army.

## 6. Hand back
A short summary: what changed and why, the paths traced in 1b and how each is handled, anything
that changed from the understanding confirmed in 1c and why, defaults you chose, each test with its red and green result (or "owed"),
anything left for UAT. Then the next step, judged on the final diff:
- **Large or risky** (defined in `${CLAUDE_SKILL_DIR}/../../rules/al.md`): name the reason in one line ("it changes posting
  and an API page") and propose `/bc-lean:review` as a second reader before `/bc-lean:ship`. The user decides.
- Otherwise: offer `/bc-lean:ship`.
- Either way, `ship` pushes, asks the PR bot in chat, fixes, and then opens the PR: say so in one line
  when the project has that chat.

Do not commit or push unless asked.
