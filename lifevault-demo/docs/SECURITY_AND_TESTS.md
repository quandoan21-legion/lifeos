# Local verification and privacy audit

Checked 2026-12-23. This document is for review; it is not part of the public HTML.

## What actually ran

- The laptop and homelab both ran the Python fixture tests and `server.py --dry-run`. The homelab served the demo manually on loopback for a smoke test, then that manual process was stopped. No systemd unit was installed or enabled; Tailscale Funnel still reports `No serve config`.
- Homelab `/health` returned `status: ok`, `live_llm: false`. Three API evaluations returned six findings each. Browser automation in headless Firefox clicked the scenario tabs, toggled the skipped exercise, edited a prior set and the fatigue dropdown, opened the offline HTML, and captured no browser console errors.
- Eight Python tests cover the real-structure fixture, skipped exercise accounting, missing data, altered prior reps, insufficient long-term history, guardrail, API edit/fallback, path rejection, and oversized body rejection. The Node offline mirror test matches all three Python fixture results and a skip edit.
- A real qwen3:1.7b CPU call on the homelab produced the cached six sentences for the final anonymized Back fixture. The final cache passes numeric and forbidden-claim checks. Live per-visitor generation remains disabled and has not been load tested.
- Manual homelab demo RSS: 24,492 KiB (~24 MiB). This is the Python server process only, not Ollama's memory. The static HTML is 116,048 bytes.

## Public data and exclusions

- The Back fixture keeps the logged session structure: 21 performed sets, 20 fatigue selections, and one skipped planned exercise. **All exercise loads were transformed before publication.** Its displayed 6,210 kg-reps is the fixture's calculated volume and must not be presented as the user's actual volume.
- The other two scenarios are synthetic fixtures, labeled as such in the interface. No name, email, personal vault path, host name, note body, body weight, medical note, token, or API key is in the public HTML. No request to the public API accepts a file path or arbitrary LLM prompt.
- `tests/audit_public.py` passed checks for external URLs/resources, local paths, LAN/tailnet addresses, email, secret markers, body weight/health notes, and size under 2 MB. The HTML uses inline CSS, JavaScript, data-URI font faces and fixture data; it opens offline.
- The served HTML uses a Content Security Policy limited to same-origin scripts/connect and embedded local fonts. Ollama remains bound to loopback and is never exposed by Funnel.

## Limits before public activation

- The six rules are a demo MVP. Regularity uses a short fixture weekly history, frequency uses the last same-day gap, and volume reports totals without claiming an optimal load absent a personal baseline. The fatigue dropdown does not measure RIR, pain, technique, or proximity to failure.
- `ENABLE_LIVE_LLM=false` is intentional. The live endpoint's one-call lock, per-IP one-minute limit, 20-second timeout, and fallback are implemented, but a public concurrency/load test has not been performed.
- External HTTPS and public reachability have not been tested because activating the user service and Funnel requires the requested approval checkpoint. No public URL exists yet.
