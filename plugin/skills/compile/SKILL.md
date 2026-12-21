---
name: compile
description: Compile one or more AL apps with alc.exe and the app's code analyzers, report errors and warnings, and refresh dependents' symbols. Use for "compile", "does it build", or after changing a shared base app.
---

# /compile

```powershell
python3 "${CLAUDE_SKILL_DIR}/../../hooks/al_hook.py" build [APP_PATH ...] [--no-analyzers] [--log FILE]
```

If `${CLAUDE_SKILL_DIR}` is not expanded, find `hooks/al_hook.py` inside the bc-lean plugin folder.

- No path: the app at or above the current folder. Compile the app before its test app, and a
  shared base app before its dependents (the output lists dependents it did not compile).
- Analyzers come from the app's `.vscode/settings.json` (`al.codeAnalyzers`).
- Missing packages (AL1022) → `/bc-lean:symbols`.
- The repo's `CLAUDE.md` may give a different working command; prefer it if this one fails.
