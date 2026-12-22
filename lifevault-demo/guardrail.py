"""Verify model wording against deterministic evidence before display."""
import re

UNSUPPORTED = re.compile(r"\bRIR\b|\bRPE\b|gần failure|tới failure|không đau|form tốt|junk volume|set vô ích|pain.free|no pain|form good|perfect form|safe joints|avoiding very.tired", re.I)
CJK = re.compile(r"[\u4e00-\u9fff]")
NUMBER = re.compile(r"\d+(?:[.,]\d+)?")


def check(text: str, evidence: str, action: str) -> tuple[bool, str]:
    if not isinstance(text, str) or not text.strip() or len(text) > 350:
        return False, "empty_or_oversized"
    if UNSUPPORTED.search(text) or CJK.search(text):
        return False, "unsupported_claim_or_language"
    allowed = {x.replace(",", ".") for x in NUMBER.findall(evidence + " " + action)}
    produced = {x.replace(",", ".") for x in NUMBER.findall(text)}
    if not produced.issubset(allowed):
        return False, "invented_number"
    return True, "verified_numbers_and_claims"


def verify_items(items: list, findings: list) -> dict:
    given = {v.get("id"): v.get("text", "") for v in items if isinstance(v, dict)}
    output = []
    for f in findings:
        candidate = given.get(f["id"], "")
        passed, reason = check(candidate, f["evidence"], f["action"])
        output.append({"id": f["id"], "text": candidate if passed else f["evidence"] + " " + f["action"], "pass": passed, "reason": reason})
    return {"items": output, "pass": all(x["pass"] for x in output)}
