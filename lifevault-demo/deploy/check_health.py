"""Exit nonzero unless the loopback demo API responds correctly."""
import json
import time
import urllib.error
import urllib.request

for attempt in range(10):
    try:
        with urllib.request.urlopen("http://127.0.0.1:8765/health", timeout=3) as response:
            data = json.load(response)
        break
    except urllib.error.URLError:
        if attempt == 9:
            raise
        time.sleep(0.25)
if data.get("status") != "ok":
    raise SystemExit("Unexpected health response")
print("LifeVault demo health: OK; live LLM:", data.get("live_llm"))
