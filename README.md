# LifeVault

LifeVault is an Obsidian-first personal feedback loop: **capture → review → decide → learn**. It brings Gym, Reading, Chess, and Knowledge into one interface. The working public example is Gym: change an anonymized workout, run deterministic Python checks, and inspect a guarded review.

> **Start here:** the browser demo is self-contained. It does **not** need Obsidian, PostgreSQL, Docker, Ollama, or access to a personal vault.

## What is in this repository?

| Part | Purpose | Status |
| --- | --- | --- |
| [`lifevault-demo/`](lifevault-demo/) | Responsive six-tab browser demo; editable Gym scenarios and Python evaluation API | Runnable locally |
| [`lifevault-demo/dist/`](lifevault-demo/dist/) | One-file offline copy of the browser demo | Generated from the demo source |
| [`obsidian/Templates/`](obsidian/Templates/) | Markdown templates for an Obsidian vault | Available; the private Personal Vault plugin is **not** included |
| [`backend/`](backend/) | Separate FastAPI/PostgreSQL analytics backend and connectors | Optional; not used by the browser demo |

Reading, Chess, and Knowledge in the browser demo use sample data. They are not connected to a visitor's accounts or notes. The public Gym scenarios are anonymized or synthetic; they are not a live view of a personal vault.

## Quick start: browser demo

**Requirements:** Git and Python 3.9+.

```bash
git clone https://github.com/quandoan21-legion/lifeos.git
cd lifeos/lifevault-demo
python3 server.py
```

Open **http://127.0.0.1:8765/** on the same computer. Keep the terminal open while using the demo; press `Ctrl+C` to stop it. The server binds to `127.0.0.1`, so another device cannot open this local URL directly.

If port 8765 is busy, choose another one:

```bash
PORT=8766 python3 server.py
```

Then open **http://127.0.0.1:8766/**.

### Check that it works

In another terminal, from `lifeos/lifevault-demo/`:

```bash
curl http://127.0.0.1:8765/health
python3 server.py --dry-run
python3 -m unittest discover -s tests -q
```

With the default settings, `/health` returns `{"status": "ok", "live_llm": false}`. Change the URL's port if you used `PORT=8766`. The dry run evaluates all three Gym scenarios without opening a port or calling a model.

### Try the product loop

1. Open **Gym** and select a sample scenario.
2. Change a set's reps, load, or fatigue dropdown, or mark a planned exercise as skipped.
3. Run the evaluation and compare the six evidence findings with the input.
4. Open the other tabs to explore the sample Today, Reading, Chess, and Knowledge views.

Python calculates the numbers and findings in `rules.py`. `guardrail.py` checks model wording for invented numbers and unsupported claims. The default Back case can show a pre-generated `qwen3:1.7b` review; edited data uses Python wording. Live Ollama calls are **off by default**.

## Open the demo without a server

From `lifeos/lifevault-demo/`:

```bash
python3 build_static.py
```

Open `dist/lifevault-showcase.html` in a browser. It contains the assets and sample data in one file. Its offline interactions run in the browser and do not call the Python API or Ollama.

## Optional: Obsidian templates

Open the repository's `obsidian/` directory as a vault in Obsidian to inspect the Markdown templates. This does **not** install the private Personal Vault plugin shown in the screenshots or reproduce the full plugin UI. See the [template guide](obsidian/README.md) for the note formats.

## Optional: analytics backend

The separate `backend/` service needs PostgreSQL and Python dependencies. It is **not** needed for the browser demo.

1. Create a PostgreSQL database (the project includes a [schema migration](supabase/migrations/20260818025224_create_activities_events_metrics.sql); apply it to the intended database).
2. Copy `.env.example` to `.env` at the **repository root**. Set `DATABASE_URL` to a working `postgresql+psycopg://...` connection string and replace `SECRET_KEY` with a random secret. Do not commit `.env`.
3. Install dependencies and run the API:

   ```bash
   cd backend
   uv sync
   uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```

4. Check **http://127.0.0.1:8000/api/v1/health**. The API exits at startup if it cannot connect to the database.

See the [backend guide](backend/README.md) for account creation, authentication, and connector commands. This backend and the browser demo are separate applications.

## Run the demo continuously on a homelab

Use the [Linux user-service guide](lifevault-demo/deploy/README.md). Its service listens on loopback port 8765. A public HTTPS link requires a separately configured proxy or Tailscale Funnel; starting `server.py` alone does not publish it. Do not expose Ollama's port `11434` or mount a personal vault into the public demo.

## Project layout

```text
lifevault-demo/       Browser UI, fixture-only Python API, rules, tests, offline export
backend/              Optional FastAPI/PostgreSQL API and connectors
obsidian/Templates/    Markdown note templates
supabase/migrations/   Database schema migration for the optional backend
```

For implementation details and server controls, continue with the [demo README](lifevault-demo/README.md).
