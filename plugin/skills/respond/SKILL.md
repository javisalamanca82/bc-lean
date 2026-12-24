---
name: respond
description: Address the review comments on your own AL pull request - check every unresolved thread against the code, fix what holds, draft replies for the rest, then commit locally, show what will go out, and push once, reply and resolve only after the user verifies it. Use for "address the PR comments", "fix the review feedback on PR 123", "respond to the reviewers".
---

# /respond — handle review comments on your PR

> While this skill runs, its way of working replaces any other AL workflow guidance in context
> (approval gates, task folders, plan files, agent routing). Project facts (the repo's
> `CLAUDE.md`) and the user's own instructions still apply.

## 1. Collect
- PR from the argument, else the current branch's PR (`gh pr view`). Check out its branch; if it is
  behind its base, say so (merge only on the user's word).
- Every **unresolved** review thread, from people and from PR bots, with file, line and the full
  thread (`gh api graphql` on `reviewThreads`). Note who wrote each.
- Findings **outside** the threads: the body of each reviewer's latest review and the general PR
  comments (`gh pr view <n> --json reviews,comments`). Skip what a thread already covers or a later
  commit fixed. They have no thread to resolve: answer them together in one PR comment.

## 2. Decide per thread (verify, don't obey)
A comment is a claim to check, like any review finding. Open the code at the line, run the search
it depends on, check standard-BC claims (see *Evidence sources* in
`${CLAUDE_SKILL_DIR}/../../rules/al.md`). Then one verdict:
- **Agree** → fix it.
- **Disagree** → draft a short, polite reply with the evidence (`file:line`, the search, the
  source). No change.
- **Unclear** → draft a question back. No change.
- **Agree, but out of scope** → draft a reply proposing a follow-up ticket.

## 3. Fix all agreed points in one pass
- Smallest correct change per point. If a point is really a bug, follow `/bc-lean:fix`'s rule:
  regression test first, and trace every path into the changed code.
- Update the app's README or reference doc if behaviour changed, and the ticket's as-built record
  (see `/bc-lean:ship`) if a decision or the way it works changed. The record isn't frozen until
  the PR merges.
- Compile app, test app and dependents; zero new warnings. Run the tests if the setup allows,
  otherwise say "written, not executed".
- Don't commit or push yet.

## 4. Show the user one table
`# | reviewer | file:line | comment (short) | verdict | change made / reply draft`, then the diff
summary. Wait for an explicit OK; the user may change verdicts or replies.

## 5. Verification before push
Commit locally (message lists the threads addressed). Then show what will leave the machine: the
files and diff summary of the commit(s) not yet on the remote, the commit message, every reply
exactly as it will be posted, and which threads will be resolved. **Stop and wait for the user to
verify.** The OK in step 4 is not this verification.

## 6. After the user verifies
1. Push **once**.
2. Post each reply in its own thread (`gh api` on the review comment's replies endpoint).
3. Resolve the threads that were fixed (`resolveReviewThread`); leave disagreements and questions
   open for the reviewer.
4. If the change altered what the PR does, update the PR description. A ticket note or Confluence
   page from `/bc-lean:ship` that is now wrong: draft the correction and post it after an OK.
5. **Draft PR waiting for the bot:** if what you pushed changes behaviour, request the bot again and
   stop there. When it has nothing left that needs a change, ask the user to mark the PR ready
   (`gh pr ready`), then run the project's post-PR steps from `/bc-lean:ship` again (reviewer, Jira).
   After two bot rounds, stop and let the user decide instead of starting a third.
6. Report: commit, threads resolved, replies posted, anything still open.
