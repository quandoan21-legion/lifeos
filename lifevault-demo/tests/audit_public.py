"""Fail if the upload artifact contains external resources or private data markers."""
from pathlib import Path
import re

page = Path(__file__).resolve().parents[1] / "dist" / "lifevault-showcase.html"
text = page.read_text()
patterns = {
    "external URL": r"https?://|<\s*(?:script|link|img)[^>]+(?:src|href)\s*=\s*['\"](?:https?:)?//",
    "local path": r"/home/|/Users/|C:\\\\",
    "LAN or tailnet address": r"\b(?:10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|172\.(?:1[6-9]|2\d|3[01])\.\d+\.\d+|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d+\.\d+)\b|[\w.-]+\.ts\.net",
    "email": r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
    "secret": r"(?i)api[_ -]?key|bearer\s+[A-Za-z0-9]+|token\s*[:=]\s*[A-Za-z0-9]+",
    "body weight or health note": r"(?i)body\s*weight|cân\s*nặng|bệnh\s*lý",
}
for name, pattern in patterns.items():
    match = re.search(pattern, text)
    if match:
        raise SystemExit(f"FAIL {name}: {match.group(0)[:80]}")
    print(f"PASS {name}")
if page.stat().st_size >= 2_000_000:
    raise SystemExit("FAIL size >= 2 MB")
print(f"PASS size: {page.stat().st_size} bytes")
