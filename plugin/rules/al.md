# What good AL looks like

Read before writing or reviewing AL. These are the "what is right" facts a model cannot infer
from the code. Project facts (ID ranges, affixes, app layout, test placement, build commands)
live in the repository's own `CLAUDE.md`: that file wins over this one.

## Always fix
- `Get`/`Find` reading only some fields → `SetLoadFields(<fields>)`. Never `SetLoadFields()` with
  no arguments (it disables partial records); never modify a field you did not load.
- `CalcFields` on every row of a loop → `SetAutoCalcFields` before the loop.
- Literal text in `Error`/`Message`/`Confirm`/`StrMenu`/`Dialog.Open` → a `Label`.
- `Message`/`Confirm`/`Dialog`/`Page.Run` in code that can run headless (job queue, web service,
  test) → guard with `GuiAllowed()`.
- No new warnings. Zero warnings on the branch if the project says so.

## Design
- Standard BC first: look for the base-app function, `TestField`, the table-centric pattern
  before writing custom logic. Facts about standard BC come from BC Observatory, bc-code-atlas
  or the base-app source, never from memory.
- Business logic in codeunits, not pages. Publish integration events where partners may extend.
- Interfaces only for external systems and real test seams. No speculative abstraction: extract
  on the second use, not the first.
- No `SingleInstance` codeunits and no writes inside a `[TryFunction]` unless justified out loud.
- `Commit()` only at a real boundary (external call, long batch, idempotency marker), with a
  one-line comment saying why.
- Cross-company actions: `TaskScheduler.CreateTask` to a worker, not `ChangeCompany` (fine for
  reads). Async workers never re-raise; they report failure in a status table.
- Errors carry identifiers (document no., line no.). Never swallow an error.

## Evidence sources (use the ones available in the session)
- **Standard BC behaviour, objects, events:** BC Observatory first, then bc-code-atlas or the
  local base-app source via `/bc-lean:source` (the source has the final word; it is also the
  fallback when Atlas is down). Never from memory.
- **Telemetry** (bugs, slowness, "why did X fail", job queue, integrations): the BC telemetry
  tools/skill, in their order (event catalog → knowledge → field samples → KQL). Read-only;
  test environment by default, production only when the user asks or the bug is production-only.
- **Real data shapes** (which values, statuses, setups exist; sizing a migration; realistic test
  fixtures): a read-only data tool such as Conduit. Test environment by default, production only
  when the user asks. Aggregates and counts only, no personal data; fixtures stay synthetic.
- Say which source a fact came from. If a source is down, say so and use the next one.

## Correctness walk (do it before calling code done)
Every path that reaches the changed code (callers, event subscribers, job queue, API, and
triggers that run later such as apply, settlement or re-export), not only the one the ticket
describes; every status a record can be in; non-unique keys; preview posting and suppressed
commits; re-runs and retries (idempotent?); empty and very large sets.

## Comments
Only for load-bearing or non-obvious logic, 1–3 lines, why not what.

## Tests
- Behaviour, not UI. No TestPages unless the page itself is under test.
- `// [SCENARIO]` line opens every test; `Initialize()` first; names read
  `<Scenario>_<ExpectedOutcome>`.
- Initialize at the start, never clean up at the end. Counts are relative, never absolute.
- Every assertion must be able to fail: check it goes red without the change. Assert the
  specific value. Expected error text comes from the production `Label`.
- One test codeunit per feature plus a library; split only for a different setup style.
- Reuse `Library - Sales`, `Library - ERM`, `Library - Utility`. Never nest `Codeunit.Run`
  (tests already run under one).
- A test is "written, not executed" until a real run (container results file or CI) says
  otherwise. Never claim a suite passed without one.
