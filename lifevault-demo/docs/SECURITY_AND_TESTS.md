# Verification and privacy audit

Checked 2026-12-23. This document is for review; it is not part of the public HTML.

## What actually ran

- Eight Python tests cover fixture facts, skipped exercise accounting, missing data, prior-rep changes, insufficient long-term history, guardrail checks, API edit/fallback, path rejection, and oversized body rejection. The Node offline mirror test matches all three Python fixture results and a skip edit.
- Headless Firefox BiDi clicked all six Personal Vault tabs; logged sample reading minutes; changed chess opening, knowledge note and demo accent; switched Gym scenarios; toggled a skipped exercise; edited prior reps and fatigue; opened the offline file. No browser console errors were captured.
- Homelab `/health` returned `status: ok`, `live_llm: false`; three API evaluations returned six findings each. The demo user service is enabled and Funnel is configured for only loopback port 8765. The first manual server smoke test measured 24,492 KiB RSS; the service remains under its 128 MiB memory limit.
- A real qwen3:1.7b CPU call on the homelab produced the cached six sentences for the final anonymized Back fixture. They pass numeric and forbidden-claim checks. Live per-visitor generation remains disabled and has not been load tested.

## Public data and exclusions

- The Back fixture keeps the logged session structure: 21 performed sets, 20 fatigue selections, and one skipped planned exercise. **All exercise loads were transformed before publication.** Its displayed 6,210 kg-reps is calculated from the fixture, not the user's actual volume.
- The two additional Gym scenarios and all Today, Reading, Chess, Knowledge and Configure data are synthetic demo fixtures. The browser-only modules are not connected to private Obsidian, Kindle, chess or Zettelkasten data. The Gym sandbox alone calls the Python API.
- No name, email, personal vault path, host name, note body, body weight, medical note, token, or API key is in the public HTML. The public API accepts neither a file path nor an arbitrary LLM prompt.
- `tests/audit_public.py` passed checks for external URLs/resources, local paths, LAN/tailnet addresses, email, secret markers, body weight/health notes and size under 2 MB. The 131,796-byte HTML uses inline CSS, JavaScript, data-URI font faces and fixture data; it opens offline.
- The served page's Content Security Policy limits scripts/connect to same origin and permits only embedded local fonts. Ollama remains on loopback and is never proxied by Funnel.

## Product and deployment limits

- The six rules are a demo MVP. Regularity uses fixture weekly history, frequency uses the last same-day gap, and volume reports totals without claiming an optimal load absent a personal baseline. Fatigue dropdown values do not measure RIR, pain, technique, or proximity to failure.
- `ENABLE_LIVE_LLM=false` is intentional. The live endpoint's one-call lock, per-IP one-minute limit, 20-second timeout and fallback are implemented, but a public concurrency/load test has not been performed.
- The public hostname is configured in Funnel and works inside the tailnet. Public DNS remains `NXDOMAIN` at the time of this audit, so outside-tailnet availability is **not yet verified**. See `DEPLOYMENT_STATUS.md`.
