# Handoff — LifeVault demo

## Current objective

Match the hosted `lifevault-demo` to the installed Obsidian Personal Vault plugin across all six tabs. Public DNS work is explicitly deferred by the user. The public web app remains isolated from the raw vault and uses anonymized or synthetic fixtures only.

## Completed in this pass

- Inspected the installed plugin visually and its appearance files read-only. Captured Today, Gym detail, Reading, Chess, Knowledge, and Configure reference screenshots under `/tmp/lifevault-obsidian-*.png`.
- Reworked the web layout: Personal Vault branding; Gym session detail with front/back muscle coverage diagram and live set counts; Today level/XP, rest-day hero, week strip, weekly quest; Reading and Chess striped hero, four metrics and activity heatmap; Knowledge category cards, search and tags; Configure setup rows and demo-only preview.
- The Gym Back scenario now opens the back view by default. The figure uses an independently drawn SVG and public fixture counts; no upstream plugin code or private artwork was copied.
- Added synthetic module fixture values in `demo_data/modules.json` and rebuilt `dist/lifevault-showcase.html` (159,227 bytes).
- Verified with `python -m unittest discover -s lifevault-demo/tests -q` (8 tests), `node lifevault-demo/tests/browser_smoke.cjs` (six tabs and controls, no console errors), `node lifevault-demo/tests/check_mirror.cjs`, and `python lifevault-demo/tests/audit_public.py` (privacy checks pass). Viewed desktop and 390px mobile screenshots in Firefox.

## Deployment and verification

- Synced only `lifevault-demo/` to homelab and restarted only the user `lifevault-demo.service`. It is active, `/health` returns `{"status":"ok","live_llm":false}`, and the process used 11.2 MB RSS after restart.
- Remote hashes match the local `index.html`, `app.css`, `app.js`, module fixture and offline HTML. HTTP response contains the new Personal Vault, muscle coverage, weekly quest, Reading and Configure sections.
- UI work was committed as `feat(demo): mirror Personal Vault tab layouts`. The unrelated untracked `obsidian/gym-evaluation/` directory was not included.
- Public DNS remains deferred at the user's request. Tailnet access is available through the previously configured Funnel URL; public reachability is not established.

## Still to do

1. Review the site visually with the user and refine any tab or interaction they identify. Current implementation mirrors the plugin layout but uses only public fixtures; it is not a hosted Obsidian process.
2. If the user resumes public link work later, verify public DNS and external HTTPS from outside Tailscale before submitting the URL. Do not infer public access from a tailnet test.
3. Keep `ENABLE_LIVE_LLM=false` until a separate load test and explicit decision to enable live generation.

## Operational constraints

- `ENABLE_LIVE_LLM=false` remains in effect. The Gym evaluation calls the Python API and shows guarded cached Qwen wording.
- The user asked to ignore DNS for now. Do not spend time on Funnel or public DNS until asked again.
- Current laptop dev server was started on port 8765 for browser checks; Firefox BiDi on port 9222. These are temporary and need not persist.
- If SSH asks for a password, use an interactive tty and `write_stdin`; never put the password in command text or logs.

## Resume

`cd /home/quandoan/lifeos && cat lifevault-demo/HANDOFF.md && git status --short`
