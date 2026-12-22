---
name: review
description: Review AL changes - your own branch before opening a PR, or a colleague's PR by number - verify every finding against the code, draft comments, post only after an explicit OK. Use for "review my branch", "pre-review", "review PR 123".
---

# /review — review with verified findings

> While this skill runs, its way of working replaces any other AL workflow guidance in context
> (approval gates, task folders, plan files, agent routing). Project facts (the repo's
> `CLAUDE.md`) and the user's own instructions still apply.

## Target
- No argument: the current branch's diff against its base (`git diff <base>...HEAD`).
- A PR number or URL: `gh pr view` / `gh pr diff`, plus existing review comments (including a PR
  bot's) so you don't repeat them.

## Review (one pass, in this session)
Read the whole diff and the surrounding code it touches (full procedures, callers). Then go
through every lens below. Skip a lens only when the change can't touch it, and say which you
skipped.
1. **Correctness:** the walk in `${CLAUDE_SKILL_DIR}/../../rules/al.md` (statuses, keys,
   preview posting, retries, empty and large sets, cross-company effects).
2. **Project rules:** the project's review checklist if it has one (e.g. `.moxly/REVIEW.md`) and
   the repo's `CLAUDE.md` (ID ranges, placement, naming, app registration, warnings).
3. **AL quality:** `${CLAUDE_SKILL_DIR}/../../rules/al.md` always-fix items and design rules.
   If `$BCQUALITY_PATH` is set, also read the BCQuality articles that match the kinds of objects
   changed (tables, API pages, reports, events…) and check the diff against them.
4. **Security and permissions:** permission sets cover new objects and stay narrow; no secrets
   or tokens in code, logs or stored request bodies; API pages expose only what's needed; data
   classification on new fields.
5. **Performance:** partial records, `SetAutoCalcFields`, filters on an existing key, no N+1
   lookups, no `Commit()`/locking inside loops.
6. **Upgrade and public surface:** changed events, procedures, tables or fields others depend
   on; upgrade code where data moves; obsoleting done properly.
7. **Tests:** present where behaviour changed; every assertion able to fail; no tenant data;
   no cleanup at the end.

## Second opinion (large or risky changes only)
When the change is **large** (more than ~15 files or several apps) or **risky** (API pages,
permissions, cross-company, async/job queue, data migration or upgrade code), also start the
`al-reviewer` agent from this plugin, **in parallel with your own pass**. It's read-only. Give it
only the target (base and head ref or PR number), the repo path, the path of
`${CLAUDE_SKILL_DIR}/../../rules/al.md`, and the ticket text if you have it. Never give it your
own findings or reasoning, so it isn't anchored on them. One agent, not one per lens. For a PR
across several big apps, one agent per big app is fine.

Merge its findings with yours. Keep one entry for duplicates, noting both sources.

## Verify every finding
A finding is a hypothesis until checked, yours and the agent's alike. For each: open the code at
`file:line`, run the search it depends on, check the standard-BC claim in BC Observatory,
bc-code-atlas or the base-app source. A claim about real data ("this status never occurs", "only
a few rows") is checked with the data tool per *Evidence sources* in the rules, when available. Also check that the suggested fix fits the adjacent code.
Drop what doesn't hold; mention dropped agent findings in one line each so the user sees the
review was checked. Report only findings you verified, each with evidence and a severity
(blocker / should fix / nit), plus the lenses you skipped and whether the second opinion ran.

## Output
- Own branch: list the findings, then fix the real ones on request.
- Colleague's PR: draft the comments in chat. Post to GitHub only after the user says so, as one
  review (`gh pr review` or `gh api`), and say what was posted.
