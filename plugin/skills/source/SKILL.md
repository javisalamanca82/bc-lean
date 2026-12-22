---
name: source
description: Read Business Central base-app, system-app and localization source (tables, fields, procedures, event publishers and who raises them) from the local MSDyn365BC.Code.History clone, pinned to the project's version. Use to check standard BC behaviour instead of recalling it, and as the fallback when bc-code-atlas is unavailable.
---

# /source — read the real BC source

The source has the final word on standard BC. Use BC Observatory to find the object or event and
what changed between versions; use bc-code-atlas for search and call graphs when it is up; read the
code here to confirm, or when Atlas is down.

## 1. Pin the clone to the project's version
- Clone: `$BC_SOURCE_PATH` (a clone of `StefanMaron/MSDyn365BC.Code.History`; one branch per
  `<country>-<major>`, one commit per release). Unset or missing → ask the user where it is; never
  clone into a temp folder.
- Project version: `application` in the target app's `app.json` (`<major>.<minor>`). Country:
  `.AL-Go/settings.json` → `country`, else `w1`.
- `version.txt` in the clone says what it holds. If it doesn't match:
  ```powershell
  git -C $env:BC_SOURCE_PATH fetch origin <country>-<major>
  git -C $env:BC_SOURCE_PATH log --format='%h %s' origin/<country>-<major> | Select-String ' <country>-<major>\.<minor>\.' | Select -First 1
  git -C $env:BC_SOURCE_PATH switch -C pinned-<country>-<major>.<minor> <sha>
  ```
  The branch head is the newest minor, which may be ahead of the project; pin the project's minor.

## 2. Search with Grep, read only what you need
Layout: `<App>/Source/<App Name>/...` (e.g. `BaseApp/Source/Base Application/Sales/...`),
`<App>/Test/...` (Microsoft's own tests), localization apps alongside, `System Application/Source/...`.
Files are `<ObjectName>.<Type>.al`. Search one app folder, not the whole clone.

| Goal | Grep pattern (path) |
|---|---|
| Object by name | `^table \d+ "Sales Header"` (`BaseApp/Source`, glob `*.Table.al`) |
| Object by ID | `^(table\|page\|codeunit) 36 ` |
| Events a codeunit publishes | `\[IntegrationEvent` with `-A 2`, in that file |
| Who raises an event | `OnAfterPostSalesDoc\(` across `BaseApp/Source` |
| Field definition | `field\(\d+; "Payment Method Code"` in the table file |
| Localization changes to a table | `tableextension \d+ .* extends "Sales Header"` in the localization apps |
| How Microsoft tests a flow | the same pattern under `<App>/Test` |

Large objects run to thousands of lines: read the procedure, not the file.

## 3. Report
Cite `file:line` in the clone and the version from `version.txt`. Code of apps you only have
symbols for (third-party, source-locked) isn't here: use `al-mcp-server` for their definitions and
say plainly when an answer depends on code you can't see.
