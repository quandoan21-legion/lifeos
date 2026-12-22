# LifeVault demo: evaluation and plan

## P0 inventory (read only, 2026-12-22)

- The repository already contains a gym evaluation script, Obsidian plugin work, and a separate LifeOS backend. The gym evaluator parses set tables, compares sessions, calls Ollama, and writes reviews; it does not implement the requested six-criterion rule schema. The demo will reuse the note schema and verified session facts, while isolating public data and avoiding imports that can read the personal vault.
- The real Gym Vault is readable. Its 2026-12-22 Back note contains 21 logged sets, 20 feedback entries, and a skipped Close-Grip Lat Pulldown. The historic workout template with an RPE field does not describe the current plugin log. The public Back fixture preserves these structural facts while transforming all exercise loads; its volume is a demo value, not the user's actual volume. The other two scenarios are synthetic fixtures.
- `.obsidian/appearance.json` only says `showRibbon: true`; it does not name the active theme. An Omarchy theme is installed, and the Personal Vault gym plugin has its own explicit dark UI tokens. For design fidelity use that plugin's near-black background `#10140b`, surface `#171c10`, borders `#2a3320`, text `#eef3e6`, muted `#9aa48c`, and lime accent. The snippets directory contains no CSS. No theme files will be changed.
- Homelab: i7-8550U 4C/8T, 7.1 GiB RAM, about 4.2 GiB available, swap in use, CPU-only qwen3:1.7b through loopback Ollama. A standard-library Python HTTP server should use tens of MiB RSS at idle; measure at P4. No React, database, or public Ollama port.
- Tailscale CLI 1.104.7 is installed. `tailscale funnel --help` confirms `tailscale funnel --bg <target>` and `tailscale funnel status`. Current Funnel/Serve config is empty. Public activation remains pending approval. The demo service will bind only to `127.0.0.1:8765`.

## Product and safety decisions

- `demo_data/` is the only input to the public app. Fixture 1 preserves anonymized structure/counts from a real Back session; fixtures 2 and 3 are expressly synthetic. No request accepts a vault path or model prompt.
- The installed `gym-app` plugin is the complete Personal Vault UI, but its bundled JavaScript calls Obsidian APIs and cannot execute as a standalone web page. The public site recreates its six navigation sections with synthetic demo fixtures. Only Gym's evaluation sandbox calls the Python API; Reading, Chess, Knowledge and Configure are browser-only samples and make no claim to sync private vault data.
- Six rules: regularity, frequency relative to the actual bro split, subjective fatigue, progression on comparable exercise/load, volume relative to comparable history, and selection/completion. Three output states are evidence, watch, and insufficient data, with a separate direction. No RIR, pain, form, or failure claim from the dropdown.
- Python owns arithmetic and decisions. Qwen can only rewrite validated findings. The guardrail rejects invented numbers and unsupported terms. Pre-generated model prose is identified by provenance; edited inputs use Python wording unless live LLM is explicitly enabled.
- Live LLM is disabled by default. When enabled, at most one model call may run; per-IP rate limiting, a short timeout, and deterministic fallback protect the homelab.
- Static HTML uses the same fixtures and a client-side mirror of the rules for offline interactivity, visibly labeled as such. The hosted API remains the authoritative Python implementation.

## Minimal files

`rules.py`, `server.py`, `guardrail.py`, `demo_data/*.json`, `index.html`, `app.css`, `app.js`, `tests/`, `deploy/`, `dist/`, and this document. P1 implements API/rules; P2 UI; P3 deploy/static; P4 local testing, security scan, measured RSS. No existing service or personal note will be modified.
