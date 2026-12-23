# bc-lean

Lean Claude Code plugin for Business Central AL development. It does the same jobs as
`al-dev` + `al-dev-mews` from [bc-claude-configs](https://github.com/javisalamanca82/bc-claude-configs)
with as little process as possible.

## Principles
- **The code is the source of truth.** No requirement, plan or spec files to keep in sync. What was
  built and why is recorded once, at the end, from the final code.
- **Build, don't argue on paper.** When the options can't be settled in a few lines of chat, build 2–3 thin prototypes
  and pick one; otherwise just build.
- **One session does the work.** Subagents only for parallel prototypes or a second-opinion
  review of large or risky changes.
- **Rules say what is right, not how to work.** One short AL rules file; project facts stay in
  each repo's own `CLAUDE.md`.
- **One hard gate:** nothing leaves the machine (push, PR, GitHub comment, Jira, Confluence, Slack) without an
  explicit go-ahead, enforced by a hook.
- **No test counts until it has been seen failing.**

## Limits (what keeps it lean)
Check every change to this plugin against these:
1. **No files before code.** A step that wants to write a plan, spec or scenario document doesn't
   belong here. Tests are code, so they do.
2. **One stop before building, one before pushing.** A new stop has to replace an existing one.
3. **Every new step answers a real failure.** Name it in the commit message (path tracing: BCD-883;
   tests seen failing: PR #471).

## Skills
| Skill | What |
|---|---|
| `/bc-lean:ticket` | Ticket + refinement meetings → "here is what I understood" (you confirm) → working, compiled, tested change |
| `/bc-lean:fix` | Bug → regression test → fix |
| `/bc-lean:review` | Own branch (uncommitted work included) or a colleague's PR, every finding verified, the PR bot's guidelines checked rule by rule; optional extra opinion from the bot in chat before the PR |
| `/bc-lean:ship` | Ready checks, one-page as-built record, short PR description, push + PR after go-ahead; optional ticket note and Confluence page |
| `/bc-lean:respond` | Review comments on your PR: verify each, fix, draft replies; push once, reply and resolve after OK |
| `/bc-lean:docs` | Confluence page with BC screenshots and diagrams, identifiers checked, published after OK |
| `/bc-lean:compile`, `test`, `symbols` | Compile, run container tests, fill `.alpackages` |
| `/bc-lean:refinement` | What the meetings said: Jira refinement notes, Loom recording, workshop transcripts, sizing Slack; conflicts with the AC |
| `/bc-lean:source` | Read base-app/localization source from the local clone, pinned to the project version (fallback when bc-code-atlas is down) |

One agent: `al-reviewer`, a read-only second opinion that `review` starts only for large or
risky changes. It gets the diff, never the session's reasoning.
Instead of it, `ship` can open the PR as a draft so the PR bot (Moxly) is the second reader: one or
the other, never both. The bot's opinion in chat (`review`, optional) is an extra point of view and
doesn't count as either: in a test on BCD-841 it found none of the 8 issues of the bot's PR review.

Other files: `plugin/rules/al.md` (the AL quality bar), `plugin/hooks/` (compile at turn end,
outbound gate), `plugin/.mcp.json` (BC Observatory, bc-code-atlas, al-mcp-server).

## Running next to al-dev
Both plugins can be enabled at the same time, and neither references the other:
- **No shared files.** bc-lean carries its own copies of the compile hook and symbols script.
- **No session-start context.** bc-lean injects nothing until one of its skills is invoked; while
  a bc-lean workflow skill runs, its way of working overrides other AL workflow guidance.
  Outside its skills, al-dev's routing applies as before.
- **Namespaced skills.** Some names match al-dev's (`fix`, `compile`); plugin skills are always
  called with their prefix (`/bc-lean:fix` vs `/al-dev:fix`), so there is no clash.
- **One compile per turn.** Both plugins ship the same compile hook; it takes an exclusive
  per-session lock, so whichever starts first compiles and the other exits.
- Known overlap: the three MCP servers start twice (once per plugin) and their tools appear under
  both plugin names. Harmless, just extra processes.
- The outbound gate applies to the whole session, also when al-dev is driving.

## What it replaces
| al-dev / al-dev-mews | bc-lean |
|---|---|
| interview, plan, scaffold, develop, test, verify-tests, document, autopilot, init-context | `ticket` |
| fix | `fix` |
| al-review, pre-review, pr-review, review-checklists | `review` |
| open-pr, document (ticket spec) | `ship` |
| document (Confluence mode); PR-comment handling (was manual) | `docs`; `respond` |
| refinement-notes (al-dev-mews) | `refinement` |
| compile, run-tests, al-symbols, bc-source | `compile`, `test`, `symbols`, `source` |
| rules (7 + 3 files), context digests | `rules/al.md` + the repo's `CLAUDE.md` |

Not covered on purpose: releases, reviewer assignment, telemetry (separate team plugins).

## Install
```
/plugin marketplace add javisalamanca82/bc-lean
/plugin install bc-lean@bc-lean
```
