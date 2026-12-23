# LifeVault responsive demo

This folder contains the browser-first Personal Vault showcase used for the
public HR link. It is a small Python standard-library server and a plain
HTML/CSS/JavaScript frontend—no Node build, CDN, database, or public Ollama
endpoint is required.

## What is included

- Six Personal Vault modules: Today, Gym, Reading, Chess, Knowledge, Configure.
- Gym sandbox with three anonymized fixtures and editable sets.
- Deterministic Python evaluation (`rules.py`) before any model wording.
- Guardrail verification (`guardrail.py`) for numbers and forbidden claims.
- Cached `qwen3:1.7b` wording by default; live generation remains opt-in through
  `ENABLE_LIVE_LLM=true`.
- Mobile breakpoints for narrow screens and an offline single-file export.

## Run locally

```bash
cd lifevault-demo
python3 server.py
```

Open <http://127.0.0.1:8765/>. The server binds to loopback by default.

Useful checks:

```bash
python3 server.py --dry-run
curl http://127.0.0.1:8765/health
python3 -m unittest discover -s tests -q
```

To test live Ollama wording, use a local Ollama instance and explicitly opt in:

```bash
ENABLE_LIVE_LLM=true python3 server.py
```

The live endpoint is rate-limited, serialized to one request, and falls back to
Python wording when the model is unavailable. Do not expose port `11434`.

## Build the offline fallback

```bash
python3 build_static.py
```

This writes `lifevault-demo/dist/lifevault-showcase.html`, which can be opened without a
server. It contains the fixtures and frontend logic but cannot call a live
backend or Ollama.

## Deploy as a user service

`deploy/lifevault-demo.service` is a template for a Linux `systemd --user`
service. Review the paths and bind address before installing it:

```bash
mkdir -p ~/.config/systemd/user
cp deploy/lifevault-demo.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now lifevault-demo.service
curl http://127.0.0.1:8765/health
```

Only expose the frontend through an approved reverse proxy or Tailscale Funnel.
Keep it loopback-bound; never publish the Python server or Ollama directly to
the internet.

## Public-link model

Use the responsive web demo as the HR link on both desktop and mobile. The
LinuxServer Obsidian container is a separate, full desktop runtime: it can be
useful for a deeper inspection on a laptop, but it streams a desktop session
and is not the mobile-first experience.

```mermaid
flowchart TD
    HR[HR browser\nphone or laptop] --> WEB[Responsive LifeVault demo]
    WEB --> API[Python rules + guardrails]
    API --> CACHE[Verified cached wording]
    LAPTOP[Optional laptop deep dive] --> OBS[Obsidian desktop container]
    OBS --> VAULT[Sanitized or user-controlled vault]
```

## Privacy boundary

`demo_data/` is the only data served by this application. Do not point the
server at a personal Obsidian vault, mount `/home`, or add secrets to fixtures.
Run the public audit before publishing:

```bash
python3 tests/audit_public.py
```
