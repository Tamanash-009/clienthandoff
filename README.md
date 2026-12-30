# ClientHandoff

**Hand over the work. Keep the context.**

ClientHandoff is a local-first handover desk for web-development projects. It combines release inventory, role-based access/setup placeholders, manual acceptance checks, open issues and support boundaries into an explicit deliverable.

**Live demo:** pending publication after GitHub's repository-creation cooldown. Run the tested production build locally using the commands below.

## Purpose and audience

| Who | Problem | Practical outcome |
|---|---|---|
| Freelance developers | A finished site still needs a clear transfer of ownership | Export the site/repo inventory, setup placeholders, review checklist and support boundaries |
| Client-side technical owners | Handoff details are dispersed in chats and documents | Review unresolved items by stage; coordinate actual access separately |
| Small teams and campus web projects | New maintainers inherit incomplete context | Reopen the local project backup and record the status and next owner of each item |

ClientHandoff is for **post-delivery handover**, not a proposal or quote generator, evidence claim ledger, invoice tracker, credentials vault, legal acceptance instrument, or software deployment platform. It connects human review and portable delivery notes instead of falsely certifying completion.

## Workflow

1. Start a new workspace or load the explicitly fictional Northline Studio example.
2. Record release version and assets. Each record has a label, relevant detail, and owner role.
3. List access placeholders such as `PUBLIC_SITE_URL`. Never enter a real credential or account identifier. Access transfer itself happens through an approved separate channel.
4. Mark acceptance criteria passed, failed or pending; record issues and support boundaries independently.
5. Review counts, preview sanitized Markdown and download the README or a structured JSON checklist.
6. Export a local backup. The restore validates inputs before replacing the workspace, and confirms replacement.
   
## Actual application preview

Desktop, fictional demo workspace (1440 × 1000):

![ClientHandoff desktop showing delivery inventory and progress](docs/preview-desktop.png)

Mobile, verified after offline edits (390 × 844):

![ClientHandoff mobile showing the expanded menu and status](docs/preview-mobile.png)

## Architecture

```mermaid
flowchart LR
   A["Five-stage workbench"] --> B["Versioned normalized domain model"]
   B --> C["Manual status counts"]
   B --> D["Local storage / validated backup"]
   B --> E["Constrained placeholder values + basic obvious-secret redaction"]
   E --> F["Markdown and JSON export"]
   G["Service worker: fixed local shell"] --> A
```

- `model.mjs`: deterministic validation, checklist projection, status summary and Markdown generation.
- `app.mjs`: semantic DOM rendering, interaction state, safe text rendering and explicit downloads.
- `styles.css`: warm editorial delivery desk, mobile layout, contrast and reduced-motion treatment.
- `sw.js`, `manifest.webmanifest`: fixed app shell cache and install metadata.
- `build.mjs`: syntax checks and explicit asset staging to `dist/`.
- `vercel.json`: static configuration and content-security headers.

## Local development

Node.js 20+, Python 3, no npm dependencies:

```sh
npm test
npm run build
npm start
```

Open http://127.0.0.1:4198/ . Serve the production assets from `dist/` over HTTPS for deployment.

Browser QA uses optional Python Playwright and a compatible Chromium executable. The test harness serves the production assets with CSP. Run `python tests/browser.py` when that browser is available.

## Privacy and limits

No server, payment processing, authentication, credential field or third-party requests are required. The backup contains the complete locally stored checklist and **must remain private** unless reviewed. Heuristic redaction masks some obvious secret-like patterns, but it does not guarantee removal of every identifier or secret. Avoid entering real personal data, access URLs, passwords, tokens and financial information. Uppercase access placeholders are constrained to identifiers only. Exports remain manual review, never proof of acceptance. Local storage is unencrypted and can be cleared by browser settings; no server sync or account recovery. Offline reopen depends on successful cache installation. Browser testing and physical-device installation are separate checks.

## Verification

18/18 Node model tests passed. Production static build succeeded and staged eight app assets. 20/20 real Chromium 158 browser checks passed against the built app and CSP: blank/demo flow, adding and editing records, persistence, downloading Markdown and structured JSON, backup restoration and rejected invalid import, service worker activation, offline reload/write, 320/390/768 px viewport overflow checks, expanded mobile menu, no page errors and same-origin-only observed page requests. Both previews are real browser screenshots. Physical-device installation, formal accessibility and independent security audit were not performed. Publication remains pending.
