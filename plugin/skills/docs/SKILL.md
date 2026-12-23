---
name: docs
description: Write or update a Confluence page for an AL feature or project, with BC screenshots from the local container and diagrams, every identifier checked against the code, published only after an explicit OK. Use for "document this in Confluence", "write the Confluence page for X", "update the setup page".
---

# /docs — Confluence page with images

For a page people read outside the repo: big features, or a ticket that changes what users or admins
do. `/bc-lean:ship` offers it as an option; it also runs alone. Everything else stays in the app's
`README.md` (see `/bc-lean:ticket`). Coming from `ship`, start from the as-built record and the diff,
and prefer updating an existing page over a new one.

## 1. Scope
Ask only what you can't infer: audience (users, admins/setup, developers), space and parent page,
new page or update of an existing one (then read it first and keep unrelated content).

## 2. Draft from the code
- Read the code, the app's README and the merged PRs or tickets of the feature. The code wins when
  they disagree.
- Default outline, trimmed to what the audience needs: **What it does** (2–3 sentences) → **Setup**
  (pages, fields, values) → **How it works** (flow, job queue, integrations) → **How to use it** →
  **Troubleshooting** (errors a user can hit, with what to do) → **Technical reference**
  (objects, events, for developers).
- Mark where images go: `[screenshot: <name> — <what it shows>]` and
  `[diagram: <name> — <what it shows>]`.
- Draft in `.dev/<slug>/confluence/<page>.md` (local, gitignored).

## 3. Check every identifier
Every object name and ID, field caption, action, setup value and error text in the draft is checked
against the code (`Grep`), and standard-BC pages against BC Observatory or the base-app source.
Fix or remove what doesn't match.

## 4. Screenshots (local container only)
- Never a shared, test, UAT or production environment: their data is real. The change must be
  published in the local container with the records the shots need; if a record is missing, say
  which and ask.
- Spec `.dev/<slug>/confluence/screenshots/shots.json`: `baseUrl` (`http://<container>/BC/`),
  `company`, and per shot `name`, `page` (ID), optional `filter`, `waitMs`, `steps` (clicks). Format
  in the header of `bc_screenshots.py` (this folder).
- Run `& "${CLAUDE_SKILL_DIR}\bc_screenshots.ps1" -Spec <shots.json> -Out <folder>`. It signs in with
  the user's container credential file (`$env:BC_CONTAINER_CRED`, else
  `~/.bcContainerCred/<container>.xml`, created once by the user with
  `Get-Credential | Export-Clixml`). **Never read, print or ask for the password.** Exit 2 = setup
  missing (Playwright, credential file, container down): tell the user what to set up.
  `-Check -BaseUrl <url>` tests the setup on the sign-in page only.
- **Look at every image**: it shows what its caption says, fully loaded, no error dialog, only test
  data. Retake or drop bad ones.

## 5. Diagrams
- Flows and relations (posting → queue → export, app dependencies, cross-company dispatch): draw
  with the Excalidraw tool if available and export a PNG; otherwise write Mermaid and render it to
  PNG. Keep each diagram to one idea, labels in the page's words.
- Look at every rendered diagram before using it.

## 6. Publish (only after an explicit OK)
Show the user: space, parent, title, the checked draft, and the image files. Then:
1. Create or update the page with the Atlassian connector (`createConfluenceContent` /
   `updateConfluenceContent`).
2. Attach each image: `createConfluenceAttachment` (via the connector's `discover` /
   `executeWrite`) returns an upload command; run it per file.
3. Replace each `[screenshot: …]` / `[diagram: …]` marker with the image and its caption in the
   connector's body format.
4. Re-read the page: every image renders, no marker left. Report the page URL.
