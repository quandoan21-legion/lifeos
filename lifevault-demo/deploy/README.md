# LifeVault demo deployment (approval required)

The server reads only its three `demo_data/` JSON fixtures. It binds `127.0.0.1:8765`; Ollama stays on loopback. No router port, Wallabag ACL, Pi-hole, Syncthing, Kindle timer, or existing Ollama unit is changed. The service and Funnel were activated after user approval; see `../docs/DEPLOYMENT_STATUS.md` for current reachability. The commands below document the setup and controls.

## Stage the isolated project

From the laptop repo, after final checks:

```sh
rsync -a --exclude '__pycache__' /home/quandoan/lifeos/lifevault-demo/ quandoan@homelab:~/lifevault-demo/
```

The demo has no third-party Python dependency. Check on the homelab:

```sh
ssh quandoan@homelab 'cd ~/lifevault-demo && python3 -m unittest discover -s tests -q && python3 build_static.py'
```

## Run as a user service (requires approval)

```sh
ssh quandoan@homelab 'mkdir -p ~/.config/systemd/user && cp ~/lifevault-demo/deploy/lifevault-demo.service ~/.config/systemd/user/ && systemctl --user daemon-reload && systemctl --user enable --now lifevault-demo.service && python3 ~/lifevault-demo/deploy/check_health.py'
```

If the user manager is not kept alive after logout, review `loginctl enable-linger` separately; it needs administrator privileges. Do not enable it without approval. Keep `ENABLE_LIVE_LLM=false` for the public demo initially. If live mode is later approved, edit only this new demo unit, then restart it; the API allows one model request at a time, at most one per client IP per minute, and falls back after 20 seconds.

## One command each for public Funnel (requires approval)

On homelab, after `/health` passes:

```sh
tailscale funnel --bg --https=443 127.0.0.1:8765
```

To disable that Funnel, preserving other Serve/Funnel paths:

```sh
tailscale funnel --bg --https=443 off
```

Installed Tailscale is 1.104.7. Its `funnel --help` confirms `--bg` and `--https`; [Tailscale CLI documentation](https://tailscale.com/docs/reference/tailscale-cli/funnel) says `off` with the same flags removes the specific Funnel. Do not use `tailscale funnel reset` because it clears the entire Funnel configuration. The expected public URL is the homelab's `https://<hostname>.<tailnet>.ts.net/` URL shown by `tailscale funnel status`, not a port-forwarded router URL. First enablement may require a Tailscale admin to allow Funnel; stop for review rather than changing ACLs.

## Public smoke test

1. Run `tailscale funnel status` and copy the printed HTTPS URL (under 250 characters) into a private browser/incognito window on a device outside the tailnet.
2. Check the three tabs, change a rep and a fatigue dropdown, toggle a skipped exercise, and confirm the six findings change.
3. Confirm `/health` returns JSON `status: ok`; verify neither `/api/scenarios` nor page source contains a vault path, token, private IP, or hostname.
4. Keep live model generation disabled unless CPU/RAM and rate-limit tests pass. The pre-generated Qwen review remains visible.
5. After the application deadline, run the one Funnel off command above; optionally stop this **new** user service with `systemctl --user disable --now lifevault-demo.service`.
