# Run the demo continuously on a Linux homelab

The demo service is separate from the Obsidian plugin, Ollama, Kindle, and the FastAPI backend. It reads only `lifevault-demo/demo_data/` and listens on `127.0.0.1:8765`.

## 1. Put the demo on the homelab

Copy the repository's `lifevault-demo/` directory to `~/lifevault-demo/` on the homelab. For example, from the repository root on your laptop:

```bash
rsync -a --exclude '__pycache__' lifevault-demo/ quandoan@homelab:~/lifevault-demo/
```

On the homelab, check it before enabling the service:

```bash
cd ~/lifevault-demo
python3 server.py --dry-run
python3 -m unittest discover -s tests -q
```

## 2. Install the user service

Run these commands **on the homelab**:

```bash
mkdir -p ~/.config/systemd/user
cp ~/lifevault-demo/deploy/lifevault-demo.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now lifevault-demo.service
curl http://127.0.0.1:8765/health
```

The expected health response is `{"status": "ok", "live_llm": false}`. The service file assumes the demo is at `~/lifevault-demo/`; edit that template first if you chose a different location. If the service does not survive logout, check whether user lingering is enabled before changing any system settings.

## Check or stop the service

```bash
systemctl --user status lifevault-demo.service --no-pager
journalctl --user -u lifevault-demo.service -n 50 --no-pager
systemctl --user disable --now lifevault-demo.service
```

Starting the service only opens a **loopback** listener. A public URL requires a separately configured HTTPS proxy or Tailscale Funnel. Check existing routes with `tailscale funnel status` before changing them. Do not use `tailscale funnel reset` or turn off the whole port 443 route if another site, such as `/landing`, shares that port. Never expose Ollama's port `11434` or the personal vault through this demo.
