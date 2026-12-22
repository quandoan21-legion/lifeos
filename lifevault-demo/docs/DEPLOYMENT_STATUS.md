# Deployment status — 2026-12-23 (Asia/Ho_Chi_Minh)

## Running

- `lifevault-demo.service` is enabled as a **user** unit on the homelab. It binds `127.0.0.1:8765`; `/health` returns `{"status":"ok","live_llm":false}`. User linger was already enabled. No other unit was modified or restarted.
- Tailscale Funnel is configured only for `https://homelab.tail6ff204.ts.net/` → `http://127.0.0.1:8765`. The link returns HTTP 200 from a device inside the tailnet. `AllowFunnel` is true for this hostname and port. Pi-hole, Wallabag, Syncthing, Kindle pipeline, Ollama service and Tailscale ACL were not changed.
- The site now includes the full six-tab Personal Vault web demo. This is an isolated web recreation of the Obsidian plugin UI, not an Obsidian process exposed to the internet. Its sample modules cannot read the personal vault.
- The 2026-12-23 UI pass now follows the installed plugin's six-tab layout: Gym session detail and muscle map; Today level, week strip and quest; Reading/Chess activity; Knowledge buckets; Configure setup rows. The Back fixture opens its back muscle view. Local browser smoke, offline mirror, privacy audit and eight Python tests passed. After syncing, remote file hashes matched local files and the demo service used 11.2 MB RSS. `ENABLE_LIVE_LLM` remains false.

## External availability: pending DNS

- Google and Cloudflare public DNS returned `NXDOMAIN` for the Funnel hostname more than 10 minutes after activation. A tailnet device resolves the same name to its private Tailscale address, which explains why a local HTTP 200 does not establish public access.
- [Tailscale's status page](https://status.tailscale.com/) reported an ongoing Funnel degradation on 2026-12-22. This may be related; a DNS provisioning issue is also possible. Do not submit this URL to the job form until public DNS resolves and an outside-tailnet browser test passes.
- Once a public A/AAAA record appears, test `/health` and the six-tab UI from an external network or browser outside Tailscale. If the hostname remains `NXDOMAIN`, investigate with Tailscale support. No ACL or other private-service configuration should be changed as a workaround without a separate review.

## Control commands on homelab

- Stop only this public route: `sudo tailscale funnel --https=443 off`
- Restore only this route: `sudo tailscale funnel --bg --https=443 127.0.0.1:8765`
- Stop the demo service if needed: `systemctl --user disable --now lifevault-demo.service`
