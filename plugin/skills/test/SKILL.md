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
2. Make sure the app and then the test app are published to the container.
3. Command (results file named for the branch and run):

```powershell
Run-TestsInBcContainer -containerName <container> -credential $cred `
    -companyName '<company>' -extensionId '<test-app-id>' `
    [-testCodeunit <id>] [-testFunction '<Name>'] -detailed `
    -XUnitResultFileName 'C:\ProgramData\BcContainerHelper\Extensions\<container>\my\<branch>-<run>.xml'
```

   Red run: only the new tests; they must fail for the reason in the bug or criterion. Green run:
   the new tests, then the whole test app.
4. Check the file's write time is after this run, then read the `<test result="Fail">` elements
   and report codeunit, procedure and message. A new test that passes before the fix pins
   nothing: say so. Nothing ran → check `Subtype = Test`, `[Test]`, extension id, publish.

CI (the PR pipeline) is the authoritative run. Until a run, tests are "written, not executed".
