"""Loopback-only stdlib API. No filesystem path or arbitrary prompt endpoint."""
from __future__ import annotations

import json
import os
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from guardrail import verify_items
from rules import evaluate

ROOT = Path(__file__).resolve().parent
FIXTURES = {p.stem: json.loads(p.read_text()) for p in (ROOT / "demo_data").glob("*.json")}
LIVE = os.getenv("ENABLE_LIVE_LLM", "false").lower() == "true"
LOCK = threading.BoundedSemaphore(1)
LAST_CALL: dict[str, float] = {}
RATE_LOCK = threading.Lock()
MAX_BODY = 65536


def cached_text(result: dict) -> dict:
    path = ROOT / "demo_data" / "qwen-cache.json"
    if result["scenario"] != "back" or not path.exists():
        return {"source": "Python rule wording", "guardrail": "PASS", "items": [{"id": f["id"], "text": f["evidence"] + " " + f["action"], "pass": True} for f in result["findings"]]}
    cache = json.loads(path.read_text())
    verified = verify_items(cache["items"], result["findings"])
    return {"source": cache["source"], "generated_at": cache["generated_at"], "guardrail": "PASS" if verified["pass"] else "FALLBACK", "items": verified["items"]}


def python_review(result: dict) -> dict:
    return {"source": "Python fallback for edited input", "guardrail": "PASS", "items": [{"id": f["id"], "text": f["evidence"] + " " + f["action"], "pass": True} for f in result["findings"]]}


def call_model(result: dict) -> dict:
    schema = {"type": "object", "properties": {"items": {"type": "array", "items": {"type": "object", "properties": {"id": {"type": "string"}, "text": {"type": "string"}}, "required": ["id", "text"], "additionalProperties": False}}}, "required": ["items"], "additionalProperties": False}
    facts = [{k: f[k] for k in ("id", "evidence", "action")} for f in result["findings"]]
    payload = {"model": "qwen3:1.7b", "stream": False, "think": False, "keep_alive": "0s", "format": schema, "options": {"temperature": .1, "num_ctx": 2048, "num_predict": 300}, "messages": [{"role": "system", "content": "Rewrite each fact into a concise English coach sentence. Keep all numbers exactly. No new claims or advice. Return one item per ID. Do not mention RIR, pain, form, or failure."}, {"role": "user", "content": json.dumps(facts)}]}
    request = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=20) as response:
        raw = json.load(response)
    items = json.loads(raw["message"]["content"])["items"]
    checked = verify_items(items, result["findings"])
    return {"source": "Live qwen3:1.7b via local Ollama", "guardrail": "PASS" if checked["pass"] else "FALLBACK", "items": checked["items"]}


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status: int, obj: dict):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            return self.send_json(200, {"status": "ok", "live_llm": LIVE})
        if self.path == "/api/scenarios":
            return self.send_json(200, {"scenarios": FIXTURES})
        path = {"/": "index.html", "/app.css": "app.css", "/app.js": "app.js"}.get(self.path)
        if path:
            content = (ROOT / path).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", {"index.html":"text/html; charset=utf-8", "app.css":"text/css; charset=utf-8", "app.js":"text/javascript; charset=utf-8"}[path])
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; object-src 'none'; frame-ancestors 'none'")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            return self.wfile.write(content)
        self.send_json(404, {"error": "not found"})

    def do_POST(self):
        if self.path not in ("/api/evaluate", "/api/llm"):
            return self.send_json(404, {"error": "not found"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= MAX_BODY:
                return self.send_json(413, {"error": "invalid body size"})
            raw = json.loads(self.rfile.read(size))
            scenario = raw["scenario"]
            if scenario not in FIXTURES:
                raise ValueError("Unknown fixture")
            # The client can edit numeric values and dropdowns, but not the fixture identity or labels.
            baseline = FIXTURES[scenario]
            edited = raw["data"]
            if edited["id"] != scenario or edited["label"] != baseline["label"] or edited["origin"] != baseline["origin"] or edited["date"] != baseline["date"] or edited["day"] != baseline["day"]:
                raise ValueError("Fixture identity changed")
            if len(edited["exercises"]) != len(baseline["exercises"]):
                raise ValueError("Fixture exercise list changed")
            for ex, base in zip(edited["exercises"], baseline["exercises"]):
                if ex["name"] != base["name"] or ex["muscle"] != base["muscle"]:
                    raise ValueError("Fixture exercise changed")
            result = evaluate(edited)
            if self.path == "/api/evaluate":
                # Cache is valid only for the exact baseline.
                result["review"] = cached_text(result) if edited == baseline else {"source": "Python rule wording for edited input", "guardrail": "PASS", "items": [{"id": f["id"], "text": f["evidence"] + " " + f["action"], "pass": True} for f in result["findings"]]}
                return self.send_json(200, result)
            if not LIVE:
                return self.send_json(200, {"status": "disabled", "review": cached_text(result) if edited == baseline else {"source": "Python fallback", "guardrail": "PASS", "items": [{"id": f["id"], "text": f["evidence"] + " " + f["action"], "pass": True} for f in result["findings"]]}})
            ip = self.client_address[0]
            with RATE_LOCK:
                if time.monotonic() - LAST_CALL.get(ip, 0) < 60:
                    return self.send_json(200, {"status": "rate_limited", "review": cached_text(result) if edited == baseline else python_review(result)})
                LAST_CALL[ip] = time.monotonic()
            if not LOCK.acquire(blocking=False):
                return self.send_json(200, {"status": "busy", "review": cached_text(result) if edited == baseline else python_review(result)})
            try:
                try:
                    review = call_model(result)
                    return self.send_json(200, {"status": "generated", "review": review})
                except (urllib.error.URLError, TimeoutError, KeyError, ValueError, json.JSONDecodeError):
                    return self.send_json(200, {"status": "model_unavailable", "review": cached_text(result) if edited == baseline else python_review(result)})
            finally:
                LOCK.release()
        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
            return self.send_json(400, {"error": str(error)[:100]})


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8765"))
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
