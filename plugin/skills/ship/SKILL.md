---
name: ship
description: Prepare and open (or update) the pull request for the current AL branch - ready checks, a one-page as-built record of what was done and why, a short description written from the diff, commit locally, show what will go out, then push and gh pr create only after the user verifies it. Use for "open the PR", "ship it", "update the PR description".
---

# /ship — branch to pull request

> While this skill runs, its way of working replaces any other AL workflow guidance in context
> (approval gates, task folders, plan files, agent routing). Project facts (the repo's
> `CLAUDE.md`) and the user's own instructions still apply.

1. **Ready checks**: compiles clean (app, test app, dependents), no new warnings, new apps
   registered where the project builds them (e.g. `.AL-Go/settings.json`), object IDs still free,
   tests written and their run status known, the app's `README.md`/reference doc updated if
   behaviour changed (stop and fix it if not). Behind the base branch? Fetch and merge it; stop on
   conflicts.
2. **As-built record**, written now because the code is final. Skip it for trivial changes
   (captions, one-line fixes, layouts) and say you skipped it.
   - Where: the project's folder for them (e.g. `<app>/Documentation/specs/BCD-123-<slug>.md`), in
     the app that holds most of the change. The ticket already has a file → bring that one in line
     with the code instead of adding another.
   - One page, 80 lines at most:
     - Heading and ticket link, `As built on <date>`, app and version.
     - **What changed** for the user, and why.
     - **Decisions**: a table `decision | why`, with defaults chosen, what refinement cut or
       deferred, and where the result differs from the ticket.
     - **How it works**: main objects, and the paths into the code with how each is handled.
     - **Tests and UAT**: what the tests pin and whether they ran, manual steps, known gaps.
   - Left out: rejected alternatives, step-by-step history, code listings, a separate
     test-scenario file.
   - Decisions come from this session's confirmed understanding, the ticket and its comments. A
     reason you can't find → ask the user, never invent one.
   - Check every object, field and caption in it against the final code.
   - It's a record: later tickets don't update it. How the app works today belongs in its README.
3. **Description from the diff**, ~10–15 lines, in the project's format (e.g. title
   `BCD-123: <summary>`, body opening `## BCD-123: <title>`): problem, fix, tests (ran or not),
   UAT steps, and a link to the as-built record if there is one. No essay.
4. **Commit locally** (if the user asked to commit), record included, nothing pushed yet.
5. **Verification before push.** Show the user exactly what will leave the machine: the files and
   a diff summary of every commit not yet on the remote (`git log @{u}..` / `git diff --stat`),
   the commit message(s), the as-built record (link to the file, its decisions quoted), the PR title
   and body, and the steps that will follow (push, PR, Jira, reviewer). For a large or risky change
   (`${CLAUDE_SKILL_DIR}/../../rules/al.md`) that no second reader has seen, and only when the repo
   has a PR bot, offer here: **draft for the bot first**, or a normal PR. Never a draft by default.
   **Stop and wait for the user to verify.** Their earlier "ship it" or "commit and push" is not this
   verification; a reply that only answers a question is not either.
6. Only after the user verifies: push, `gh pr create` (or `gh pr edit` for an existing PR). Then
   run the project's post-PR steps (e.g. a reviewer-assignment skill; Jira transition only if the
   user approved it in the same verification).
   **Draft for the bot:** `gh pr create --draft`, then request the bot as reviewer (Moxly:
   `gh pr edit <n> --add-reviewer moxly`; it doesn't pick up drafts by itself). No colleague, no
   Jira move yet. Next: `/bc-lean:respond <n>` once it has reviewed, which ends with marking the PR
   ready and running the post-PR steps.
7. Report the PR link.
