---
name: review
description: Review AL changes - your own branch before opening a PR, or a colleague's PR by number - verify every finding against the code, draft comments, post only after an explicit OK. Use for "review my branch", "pre-review", "review PR 123".
---

# /review — review with verified findings

> While this skill runs, its way of working replaces any other AL workflow guidance in context
> (approval gates, task folders, plan files, agent routing). Project facts (the repo's
> `CLAUDE.md`) and the user's own instructions still apply.

## Target
- No argument: everything on the current branch that isn't on its base, **uncommitted work included**
  (`/bc-lean:ticket` and `/bc-lean:fix` don't commit): `git diff $(git merge-base <base> HEAD)` plus
  the untracked files from `git status --short`, read in full. Empty → say so, don't report a clean
  review.
- A PR number or URL: `gh pr view` / `gh pr diff`, plus existing review comments (including a PR
  bot's) so you don't repeat them.

## Review (one pass, in this session)
Read the whole diff and the surrounding code it touches (full procedures, callers). Then go
through every lens below. Skip a lens only when the change can't touch it, and say which you
skipped.
1. **Correctness:** the walk in `${CLAUDE_SKILL_DIR}/../../rules/al.md` (statuses, keys,
   preview posting, retries, empty and large sets, cross-company effects).
2. **Project rules:** the repo's `CLAUDE.md` (ID ranges, placement, naming, app registration,
   warnings) and the PR bot's guidelines, see *PR bot's guidelines* below.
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

## PR bot's guidelines (when the repo has them, e.g. `.moxly/REVIEW.md`)
The bot applies this file to every PR, so find its points first. Read it **in full, live from the
repo**, never from memory.
- **Answer every rule the diff triggers** (a new object, a queue processor, an API page, a changed
  `app.json`, a new guard on one path…): a finding, or "checked, fine" with what you checked. Apply
  the whole rule, not the easy part.
- Sources it tells a CI runner to clone already exist locally: standard BC via `/bc-lean:source`,
  BCQuality at `$BCQUALITY_PATH`. Search only the folders it names; never write into them.
- Keep its severities next to yours: critical = blocker, warning = should fix, nit = nit.
- A risk that rests on code you can't see (Artex, other symbol-only apps) is still a finding, marked
  **unverified**, with what would settle it.
- Own branch: for each point left as it is on purpose, write a one-line **ready reply** with the
  evidence, for when the bot raises it.

This predicts most of what the bot will say, not all: it runs another model with its own base
instructions, and it reads the PR description.

## Second opinion (large or risky changes only)
**One second reader, not two.** Skip the agent when the PR bot has already reviewed this code, or
the user plans to ship it as a draft for the bot (`/bc-lean:ship`).

When the change is **large or risky** (defined in `${CLAUDE_SKILL_DIR}/../../rules/al.md`), also start the
`al-reviewer` agent from this plugin, **in parallel with your own pass**. It's read-only. Give it
only the target (PR number, or the base commit and whether there is uncommitted or untracked work),
the repo path, the path of
`${CLAUDE_SKILL_DIR}/../../rules/al.md`, and the ticket text if you have it. Never give it your
own findings or reasoning, so it isn't anchored on them. One agent, not one per lens. For a PR
across several big apps, one agent per big app is fine.

Merge its findings with yours. Keep one entry for duplicates, noting both sources.

## Verify every finding
A finding is a hypothesis until checked, yours and the agent's alike. For each: open the code at
`file:line`, run the search it depends on, check the standard-BC claim in BC Observatory,
bc-code-atlas or the base-app source. A claim about real data ("this status never occurs", "only
a few rows") is checked with the data tool per *Evidence sources* in the rules, when available. Also check that the suggested fix fits the adjacent code.
Drop what doesn't hold (what you can't settle stays, marked unverified); mention dropped agent findings in one line each so the user sees the
review was checked. Report only findings you verified, each with evidence and a severity
(blocker / should fix / nit), plus the lenses you skipped and whether the second opinion ran.

## Output
- Own branch: list the findings, the bot rules checked and the ready replies, then fix the real
  findings on request. When that is done, offer the bot's opinion below, if the project has one.
- Colleague's PR: draft the comments in chat. Post to GitHub only after the user says so, as one
  review (`gh pr review` or `gh api`), and say what was posted.

## Extra opinion from the bot in chat (optional, own branch only)
Only when the repo's `CLAUDE.md` says how to reach the PR bot in chat, and no PR is open yet. Offer
it in one line at the end; the user picks yes or no. Say if you'd recommend it (large or risky
change) and never start it yourself. It's another point of view, **not a review**: it doesn't
replace the bot's review on the PR and doesn't count as the second reader.
1. **The bot only reads what is on the remote.** Prepare the commit (if there is uncommitted work),
   the push of the branch and the message, show all three, and wait for one OK that covers them.
   No PR.
2. **The message** (one, in a new thread): repo, branch and commit; read-only (no code changes, no
   push, no branch, no PR); the repo's review guidelines file; the base to compare with; and 2–3
   questions about the riskiest points of this diff ("can undo change the wrong record?", "what
   happens to this data after a sandbox copy?") before "anything else you find". Ask for `file:line`,
   how it fails, and what it did not read. No customer data, no secrets.
3. **Read the reply.** No answer after ~10 minutes → say so and go on; the user can come back to it.
4. **Verify each finding** like any other (above). Show: confirmed / not confirmed / unverified, with
   the evidence, and what the bot didn't read. "No issues found" is not evidence of anything; don't
   report it as a clean review.
5. The user picks what to fix. Fix, compile, re-run the tests it touches. One round only, no second
   message. The fixes stay local; `/bc-lean:ship` pushes them.
