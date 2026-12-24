---
name: ship
description: Prepare and open (or update) the pull request for the current AL branch - ready checks, a one-page as-built record of what was done and why, a short description written from the diff, commit locally, show what will go out, then after the user verifies it push, ask the PR bot in chat, fix what holds, and only then gh pr create. Use for "open the PR", "ship it", "update the PR description".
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
   and body, and the steps that will follow, in order. When the repo's `CLAUDE.md` says how to reach
   the PR bot in chat and the branch has no PR yet, that order is **push → bot in chat → fix → PR**
   (step 6), and the chat message is shown here too; suggest skipping the chat only for a trivial
   change. Never propose a draft PR as the way to get the bot's opinion. Large or risky
   (`${CLAUDE_SKILL_DIR}/../../rules/al.md`) and no second reader yet → say so and offer
   `/bc-lean:review` first.
   Offer the **optional extras** in the same message, each with a one-line view on whether this
   change needs it; the user picks none, one or both:
   - **Ticket note:** a comment on the ticket, drafted here in full. 5–8 plain lines for people who
     don't read code: what was delivered, decisions and differences from the ticket, what to test in
     UAT, what is not included. Never edit the ticket's description.
   - **Confluence page:** new or updated, when users or admins do something differently (setup, a new
     page, a changed flow). Only the choice is made here; the page has its own draft and OK.
   **Stop and wait for the user to verify.** Their earlier "ship it" or "commit and push" is not this
   verification; a reply that only answers a question is not either.
6. **After the user verifies: ask the PR bot in chat, before the PR exists.** Skip to 7 when the
   repo has no such chat, the branch already has a PR, or the user said to skip it.
   - Push the branch, no PR: the bot only reads what is on the remote.
   - Send one message, in a new thread: repo, branch and commit; read-only (no code changes, no push,
     no branch, no PR); the repo's review guidelines file; the base to compare with; 2–3 questions
     about the riskiest points of this diff ("can undo change the wrong record?"), then "anything else
     you find". Ask for `file:line`, how it fails, and what it did not read. No customer data, no
     secrets.
   - Read the reply. Nothing after ~10 minutes → say so and ask whether to wait or go on.
   - Verify each finding against the code as in `/bc-lean:review`. Show: confirmed / not confirmed /
     unverified, the evidence, and what the bot didn't read.
   - **Every finding refuted, or none:** go on to 7, the OK in step 5 covers it.
     **Otherwise** the user picks what to fix: fix, compile, re-run the tests it touches, bring the
     record and the description in line, commit locally. Show the new commit(s) and what changed in the
     PR text, and wait for the OK before 7. One round only, no second message.
   - It's an extra point of view, **not a review**: "no issues found" proves nothing, and the bot's
     review on the PR and the colleague's still follow.
7. **Open the PR:** push what is left, `gh pr create` (or `gh pr edit` for an existing PR). After every
   `gh pr create`, drafts included, run the project's post-PR steps: the reviewer-assignment skill
   always (it decides itself what to do with a draft); the Jira transition only if the user approved
   it in the same verification. Post the ticket note if it was picked, with the PR link.
   **Draft, only if the user asked for one:** `gh pr create --draft`, then request the bot as reviewer
   (Moxly: `gh pr edit <n> --add-reviewer moxly`; it doesn't pick up drafts by itself). No Jira move
   and no ticket note yet. Next: `/bc-lean:respond <n>` once it has reviewed, which ends with marking
   the PR ready and running the post-PR steps again.
8. Report the PR link. If the Confluence page was picked, go on with `/bc-lean:docs`: draft it now,
   and suggest publishing once the PR's review is settled, since comments can still change it.
