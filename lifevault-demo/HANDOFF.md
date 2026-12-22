# Handoff

## P0–P4 complete

Read-only inventory, isolated Python six-criterion API, guarded real qwen3:1.7b cache, responsive Gym sandbox, offline HTML, service template and privacy tests are complete. Details: `docs/EVALUATION_AND_PLAN.md` and `docs/SECURITY_AND_TESTS.md`.

## Approved deployment completed

The user approved enabling the new service and Funnel. `lifevault-demo.service` is enabled on homelab, `/health` passes, and Tailscale Funnel points only at loopback port 8765. `ENABLE_LIVE_LLM=false`. Existing private services and ACL were not changed. The URL works inside the tailnet. Exact status and stop commands: `docs/DEPLOYMENT_STATUS.md`.

## Full Personal Vault demo completed

The user requested the complete Personal Vault interface. The site now has Today, Gym, Reading, Chess, Knowledge and Configure tabs, with synthetic fixtures outside Gym. Browser smoke clicks all tabs and controls, Gym API changes, and the offline HTML without console errors. This web recreation does not serve the raw Obsidian vault.

## Outstanding external blocker

Public Google and Cloudflare DNS return `NXDOMAIN` for the Funnel hostname more than 10 minutes after activation. Tailscale reports an ongoing Funnel incident. Do not claim public reachability or submit the URL to HR yet. The service and Funnel configuration are left running so DNS can provision when Tailscale recovers.

## Next

1. Poll public DNS; when it resolves, test HTTPS from outside the tailnet and click the six tabs.
2. If `NXDOMAIN` persists, pursue Tailscale support or an approved alternate public HTTPS route; do not alter private ACLs or services.
3. Keep the offline HTML as the application backup; leave live LLM disabled until a separate load test.

Resume: `cd /home/quandoan/lifeos && cat lifevault-demo/HANDOFF.md`
