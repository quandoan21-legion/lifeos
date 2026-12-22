"""Exit nonzero unless the loopback demo API responds correctly."""
import json
import urllib.request

with urllib.request.urlopen("http://127.0.0.1:8765/health", timeout=3) as response:
    data = json.load(response)
if data.get("status") != "ok":
    raise SystemExit("Unexpected health response")
print("LifeVault demo health: OK; live LLM:", data.get("live_llm"))
