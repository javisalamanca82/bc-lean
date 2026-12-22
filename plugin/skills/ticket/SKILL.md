---
name: ticket
description: Take a ticket (e.g. BCD-123) or a plain request to a working, compiled, tested AL change on a branch - no plan or spec files. Use for "do BCD-123", "implement this ticket", "build this feature".
---

# /ticket — ticket to working change

> While this skill runs, its way of working replaces any other AL workflow guidance in context
> (approval gates, task folders, plan files, agent routing). Project facts (the repo's
> `CLAUDE.md`) and the user's own instructions still apply.

The code is the source of truth. No requirement, plan or scenario files: what was decided goes
in the code, the tests and, at the end, the PR description.

## 1. Understand (minutes, not hours)
- Read the ticket: description, acceptance criteria, comments. Refinement notes if the project
  has a skill for them. Acceptance criteria win over everything else.
- Read the code it touches. Read the repo's `CLAUDE.md` and `${CLAUDE_SKILL_DIR}/../../rules/al.md`.
- Use the rules' *Evidence sources* where the ticket depends on them: standard-BC behaviour,
  real data shapes (existing values, statuses, volumes), telemetry for anything that fails today.
- Ask the user only what blocks you (a contradiction, a missing business rule). Everything else:
  pick the sensible default and say which in the final summary.

## 1b. Trace every path into the code you'll change
Before deciding on a fix, list every way execution reaches the procedures you plan to change:
callers (`Grep` the procedure name across the repo), event subscribers and publishers involved,
job queue / task entry points, API pages, and posting-time vs. later (e.g. settlement, apply,
re-run) triggers. For each path, write one line: how it gets there and what the planned change
does on it. A ticket's technical note describes the path someone saw, not necessarily all of them.
If a path changes the design, prefer the fix that is correct on every path. Keep this list in the
final summary (not in a file).

## 2. Branch
Create the branch the project's convention names (e.g. `feature/BCD-123-short-slug` off `main`),
unless the user is already on one for this ticket.

## 3. Decide how to build
- **Design is clear** (an existing pattern fits): just build it.
- **Design is genuinely open** (two or more real options, cross-company, async, data migration):
  build 2–3 small prototypes in parallel worktrees (subagents), each the thinnest version that
  compiles and shows the shape. Compare them in a short table (size, risk, fit with the app) and
  let the user pick. Then continue on the chosen one and delete the rest.

## 4. Build
- Write the change. Check object IDs are free across the whole repo before using them.
- For behaviour changes, write the tests alongside the code (rules in `${CLAUDE_SKILL_DIR}/../../rules/al.md`).
- Compile the app, its test app, and dependents if a shared base app changed. Fix until clean,
  zero new warnings.
- Run the tests if the user's setup allows it (`/bc-lean:test`); otherwise say "written, not executed".
- If behaviour, setup or a user-visible flow changed, update the app's own docs (its `README.md`
  or reference doc) in the same change. Docs describe the code as it now is; no new doc files
  unless the app has none. Confluence pages only via `/bc-lean:docs`, when the user asks.

## 5. Self-review (one pass, in this session)
Read the full diff against the base branch as a reviewer would: `${CLAUDE_SKILL_DIR}/../../rules/al.md` always-fix items,
the correctness walk, the project's review checklist if it has one (e.g. `.moxly/REVIEW.md`).
Fix what you find. Don't spawn a reviewer army.

## 6. Hand back
A short summary: what changed and why, the paths traced in 1b and how each is handled, defaults you chose, what is tested and whether it ran,
anything left for UAT. Offer `/bc-lean:ship`. Do not commit or push unless asked.
