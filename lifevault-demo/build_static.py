"""Build one offline HTML from the hosted UI and verified demo fixtures."""
import json
from pathlib import Path

from server import FIXTURES, MODULES, cached_text
from rules import evaluate

ROOT = Path(__file__).resolve().parent
html = (ROOT / "index.html").read_text()
css = (ROOT / "app.css").read_text()
js = (ROOT / "app.js").read_text()
muscle_patch = (ROOT / "muscle_map_patch.js").read_text()
initial = evaluate(FIXTURES["back"])
cache = cached_text(initial)
initial["review"] = cache
data = "<script>window.__SCENARIOS__=" + json.dumps(FIXTURES, ensure_ascii=False).replace("<", "\\u003c") + ";window.__MODULES__=" + json.dumps(MODULES, ensure_ascii=False).replace("<", "\\u003c") + ";window.__CACHE__=" + json.dumps(cache, ensure_ascii=False).replace("<", "\\u003c") + ";window.__INITIAL__=" + json.dumps(initial, ensure_ascii=False).replace("<", "\\u003c") + ";</script>"
html = html.replace('<link rel="stylesheet" href="/app.css">', "<style>" + css + "</style>")
html = html.replace('<script src="/app.js"></script>', data + "<script>" + js + "</script><script>" + muscle_patch + "</script>")
html = html.replace("http://www.w3.org/2000/svg", "http'+':'+'//'+'www.w3.org/2000/svg")
out = ROOT / "dist" / "lifevault-showcase.html"
out.write_text(html)
print(f"{out}: {out.stat().st_size} bytes")
