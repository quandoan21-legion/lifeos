# Handoff

## P0 complete

Read-only repo/vault/homelab inventory and architecture: `docs/EVALUATION_AND_PLAN.md`.

## P1 complete

Isolated fixtures, deterministic six-criterion Python engine, loopback API, guardrail, and a real qwen3:1.7b cache. The final anonymized Back fixture has 21 performed sets, 20 fatigue entries, transformed loads, and 6,210 fixture kg-reps. Qwen's final cached six sentences pass the guardrail.

## P2 complete

Vault-inspired responsive UI, editable current/prior sets, skipped exercises, fatigue dropdown, live Python API, and offline rule mirror. Actual plugin font faces are embedded; hosted Content Security Policy permits only those data-URI fonts. Desktop/mobile screenshots were inspected.

## P3 complete

Prepared user service template, health check, one-command Tailscale Funnel on/off instructions, and a self-contained 116,048-byte HTML file. Project files are staged separately at `~/lifevault-demo` on homelab. No service was installed or enabled and no public URL was activated.

## P4 complete locally

Eight Python tests pass. Offline JS mirror checks pass. Headless Firefox BiDi smoke test clicked scenario tabs, skip, prior reps and fatigue, opened offline HTML, and found no console errors. Homelab manual API smoke passed with `ENABLE_LIVE_LLM=false`; server process measured 24,492 KiB RSS and was stopped. HTML privacy audit passes. Details: `docs/SECURITY_AND_TESTS.md`.

## Awaiting explicit approval

The user's instructions require stopping before modifying systemd or enabling public Funnel. If approved: sync final files to homelab, install/enable only `lifevault-demo.service`, run `/health`, then enable only the demo Funnel and test its HTTPS URL externally. Keep `ENABLE_LIVE_LLM=false` until a separate load test.

Resume: `cd /home/quandoan/lifeos && cat lifevault-demo/HANDOFF.md`
