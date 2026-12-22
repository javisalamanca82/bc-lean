---
name: test
description: Run AL test codeunits in the local BC container and report failures from the XUnit results file. Use for "run the tests", a red run before a fix, or a green run after.
---

# /test

Credentials never enter the chat. Either the user runs the command, or the project documents a
way for Claude to run it with a stored credential (a secret vault, a DPAPI file passed by path):
use that if the repo's instructions or memory say so; never print or read the secret itself.

1. Find the container and test company from the repo's instructions (default: the container's
   demo company), the test app `id` from its `app.json`, and the codeunit IDs to run.
2. **Container check (read-only, before publishing anything).** List what is there with
   `Get-BcContainerAppInfo -containerName <container> -tenant default -tenantSpecificProperties -sort DependenciesFirst`
   and compare name, version, scope and installed state with the apps you'd publish. Old builds pile
   up as published but not installed: compare with the **highest** version there, and say which one
   is installed.
   - **App not there, or an older version:** safe to publish.
   - **Same version already there:** it may be another branch's build, and publishing means removing
     it. **Newer version there:** the publish fails and can leave the app and its dependents
     uninstalled.
   - **Installed dependents** (beyond its own test app): they get recompiled on publish, and a stale
     one can make it fail. Name them to the user before publishing a shared base app.

   Same or newer version there → don't publish, and don't silently skip the run. Tell the user what is there
   and offer: (a) build with a temporary higher version from a scratch copy, so the repo's
   `app.json` stays untouched (the container can't go back to the lower version afterwards);
   (b) a separate container; (c) leave the run to CI. Called from `/bc-lean:ticket`, put this in its
   step 1c.
3. Publish the app, then the test app, in the scope the container already uses (tenant-scoped apps
   need `-scope Tenant -tenant default`). Afterwards check that everything that was installed
   before still is; if not, restore it and say so.
4. Command (results file named for the branch and run):

```powershell
Run-TestsInBcContainer -containerName <container> -credential $cred `
    -companyName '<company>' -extensionId '<test-app-id>' `
    [-testCodeunit <id>] [-testFunction '<Name>'] -detailed `
    -XUnitResultFileName 'C:\ProgramData\BcContainerHelper\Extensions\<container>\my\<branch>-<run>.xml'
```

   Red run: only the new tests; they must fail for the reason in the bug or criterion. Green run:
   the new tests, then the whole test app.
5. Check the file's write time is after this run, then read the `<test result="Fail">` elements
   and report codeunit, procedure and message. A new test that passes before the change pins
   nothing: say so. Nothing ran → check `Subtype = Test`, `[Test]`, extension id, publish.

CI (the PR pipeline) is the authoritative run. Until a run, tests are "written, not executed".
