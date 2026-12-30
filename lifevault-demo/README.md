# LifeVault browser demo

A small Python server for the interactive Personal Vault demo. It uses Python's standard library, plain HTML/CSS/JavaScript, and isolated sample data. You do not need Docker, PostgreSQL, Node, or Ollama to start it.

## Run

From the repository root:

```bash
cd lifevault-demo
python3 server.py
```

Open **http://127.0.0.1:8765/**. Stop the server with `Ctrl+C`.

To use another port, run `PORT=8766 python3 server.py` and open **http://127.0.0.1:8766/**. The server always binds to `127.0.0.1`.

## Check

In a second terminal, from `lifevault-demo/`:

```bash
curl http://127.0.0.1:8765/health
python3 server.py --dry-run
python3 -m unittest discover -s tests -q
```

`/health` should return `{"status": "ok", "live_llm": false}` with the default configuration. `--dry-run` checks all three Gym scenarios without opening a port or calling the model.

## Offline file

```bash
python3 build_static.py
```

Open `dist/lifevault-showcase.html` in a browser. Its interactions run locally in the page; it cannot call the Python server or Ollama. The offline export is independent of the running server.

## How the demo works

`server.py` serves the page and accepts fixture-shaped edits at `POST /api/evaluate`. `rules.py` calculates metrics and six findings. `guardrail.py` checks model wording against those findings. The default Back case can show a pre-generated, checked `qwen3:1.7b` review; changed inputs use Python wording. Reading, Chess, and Knowledge display sample module data.

The optional `POST /api/llm` path stays disabled unless `ENABLE_LIVE_LLM=true` is set and a local Ollama service is available. Leave it disabled for a public demo until its CPU and memory use has been tested. Ollama's port must stay private.

For a persistent homelab service, see [deploy/README.md](deploy/README.md). The public demo must never read a personal vault or include credentials in `demo_data/`.
