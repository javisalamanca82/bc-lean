---
name: ship
description: Prepare and open (or update) the pull request for the current AL branch - ready checks, a short description written from the diff, commit locally, show what will go out, then push and gh pr create only after the user verifies it. Use for "open the PR", "ship it", "update the PR description".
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
2. **Description from the diff**, ~10–15 lines, in the project's format (e.g. title
   `BCD-123: <summary>`, body opening `## BCD-123: <title>`): problem, fix, tests (ran or not),
   UAT steps. No essay.
3. **Commit locally** (if the user asked to commit), nothing pushed yet.
4. **Verification before push.** Show the user exactly what will leave the machine: the files and
   a diff summary of every commit not yet on the remote (`git log @{u}..` / `git diff --stat`),
   the commit message(s), the PR title and body, and the steps that will follow (push, PR, Jira,
   reviewer). **Stop and wait for the user to verify.** Their earlier "ship it" or "commit and
   push" is not this verification; a reply that only answers a question is not either.
5. Only after the user verifies: push, `gh pr create` (or `gh pr edit` for an existing PR). Then
   run the project's post-PR steps (e.g. a reviewer-assignment skill; Jira transition only if the
   user approved it in the same verification).
6. Report the PR link.
