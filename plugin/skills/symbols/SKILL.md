---
name: symbols
description: Fill an AL app's .alpackages from its app.json when compile fails with missing packages (AL1022) or after a fresh clone.
---

# /symbols

1. Try the AL Dev Tools MCP `al_downloadsymbols` if it is available.
2. Otherwise:

```powershell
& "${CLAUDE_SKILL_DIR}\download-symbols.ps1" -AppPath <app folder> [-Country <code>] [-Target <folder>]
```

If `${CLAUDE_SKILL_DIR}` is not expanded, find `skills/symbols/download-symbols.ps1` in the
bc-lean plugin folder. Third-party packages the project ships in the repo (e.g. a
`dependent-apps/` folder) are copied, not downloaded. Then re-run `/bc-lean:compile`.
