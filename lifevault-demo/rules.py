"""Deterministic demo rules. Only accepts isolated, anonymized fixture-shaped data."""
from __future__ import annotations

import copy

EFFORTS = {"", "normal", "tired_end", "tired_mid", "very_end", "very_mid", "very_start"}
STATES = ("có bằng chứng", "cần theo dõi", "thiếu dữ liệu")


def validate(data: dict) -> dict:
    if not isinstance(data, dict) or set(data) != {"id", "label", "origin", "date", "day", "schedule", "previous", "exercises"}:
        raise ValueError("Invalid scenario fields")
    if not isinstance(data["exercises"], list) or not 1 <= len(data["exercises"]) <= 12:
        raise ValueError("Exercise count out of range")
    if not isinstance(data["previous"], dict) or len(data["previous"]) > 12:
        raise ValueError("Invalid comparison")
    for ex in data["exercises"]:
        if set(ex) != {"name", "muscle", "skipped", "sets"} or not isinstance(ex["skipped"], bool):
            raise ValueError("Invalid exercise")
        if not isinstance(ex["name"], str) or len(ex["name"]) > 70 or not isinstance(ex["muscle"], str) or len(ex["muscle"]) > 40:
            raise ValueError("Invalid exercise label")
        if not isinstance(ex["sets"], list) or len(ex["sets"]) > 12:
            raise ValueError("Set count out of range")
        for row in ex["sets"]:
            if set(row) != {"reps", "weight", "effort"} or row["effort"] not in EFFORTS:
                raise ValueError("Invalid set")
            for key, limit in (("reps", 100), ("weight", 500)):
                value = row[key]
                if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= limit):
                    raise ValueError(f"Invalid {key}")
    schedule = data["schedule"]
    if set(schedule) != {"planned_week", "rest_days", "completed_week", "history_weeks", "same_day_gap", "prior_weeks"}:
        raise ValueError("Invalid schedule")
    for key, limit in (("planned_week", 7), ("completed_week", 14), ("history_weeks", 104), ("same_day_gap", 365)):
        val = schedule[key]
        if val is not None and (type(val) is not int or not 0 <= val <= limit):
            raise ValueError("Invalid schedule number")
    if not isinstance(schedule["prior_weeks"], list) or len(schedule["prior_weeks"]) > 12 or any(type(n) is not int or not 0 <= n <= 14 for n in schedule["prior_weeks"]):
        raise ValueError("Invalid prior weeks")
    if schedule["history_weeks"] != len(schedule["prior_weeks"]) + (schedule["completed_week"] is not None):
        raise ValueError("Inconsistent history length")
    for name, rows in data["previous"].items():
        if not isinstance(name, str) or len(name) > 70 or not isinstance(rows, list) or len(rows) > 12:
            raise ValueError("Invalid prior sets")
        for row in rows:
            if set(row) != {"reps", "weight"}:
                raise ValueError("Invalid prior set")
            for key, limit in (("reps", 100), ("weight", 500)):
                val = row[key]
                if val is not None and (isinstance(val, bool) or not isinstance(val, (int, float)) or not 0 <= val <= limit):
                    raise ValueError("Invalid prior value")
    return copy.deepcopy(data)


def finding(id: str, state: str, direction: str, evidence: str, action: str) -> dict:
    return {"id": id, "state": state, "direction": direction, "evidence": evidence, "action": action}


def evaluate(raw: dict) -> dict:
    data = validate(raw)
    active = [e for e in data["exercises"] if not e["skipped"]]
    skipped = [e["name"] for e in data["exercises"] if e["skipped"]]
    rows = [(e, row, i) for e in active for i, row in enumerate(e["sets"])]
    valid = [(e, row, i) for e, row, i in rows if row["reps"] is not None and row["weight"] is not None]
    volume = sum(row["reps"] * row["weight"] for _, row, _ in valid)
    feedback = sum(bool(row["effort"]) for _, row, _ in rows)
    metrics = {"logged_sets": len(rows), "complete_sets": len(valid), "feedback_sets": feedback, "skipped_exercises": skipped,
               "volume_kg_reps": round(volume, 1), "reps": sum(row["reps"] for _, row, _ in valid),
               "muscles": {m: sum(len(e["sets"]) for e in active if e["muscle"] == m) for m in sorted({e["muscle"] for e in active})}}
    schedule = data["schedule"]
    findings = []
    done, planned, weeks = schedule["completed_week"], schedule["planned_week"], schedule["history_weeks"]
    prior_weeks = schedule["prior_weeks"]
    if done is None or len(prior_weeks) < 3 or not planned:
        detail = f"Current week: {done}/{planned} sessions; " if done is not None else ""
        findings.append(finding("regularity", STATES[2], "unknown", detail + f"only {weeks} week(s) of history, below the 4-week baseline.", "Log more weeks before assessing schedule consistency."))
    else:
        total = sum(prior_weeks) + done
        target = planned * weeks
        ratio = total / target
        evidence = f"{total}/{target} planned sessions logged across {weeks} weeks; current week {done}/{planned}."
        if ratio < .8 or done < planned - 1:
            findings.append(finding("regularity", STATES[1], "watch", evidence, "Review the missed training days in the weekly plan."))
        else:
            findings.append(finding("regularity", STATES[0], "positive", evidence, "Keep the current schedule."))
    gap = schedule["same_day_gap"]
    if gap is None:
        findings.append(finding("frequency", STATES[2], "unknown", "No prior same-day interval was supplied.", "Log the next cycle to compare the bro split cadence."))
    elif gap > 10:
        findings.append(finding("frequency", STATES[1], "watch", f"{gap} days between this day and the previous same-day session; bro split target is about 7 days.", "Check whether this training day was missed in the prior cycle."))
    else:
        findings.append(finding("frequency", STATES[0], "neutral", f"{gap} days between same-day sessions in the bro split.", "Track this cadence; one session per muscle group is the current plan."))
    coverage = feedback / len(rows) if rows else 0
    early = sum(row["effort"] in ("very_start", "very_mid") for _, row, _ in rows[:max(1, len(rows)//3)])
    if not rows or coverage < .7:
        findings.append(finding("intensity", STATES[2], "unknown", f"{feedback}/{len(rows)} sets have a post-set fatigue selection.", "Record fatigue after each set; this is a subjective proxy only."))
    elif early:
        findings.append(finding("intensity", STATES[1], "watch", f"{feedback}/{len(rows)} sets have fatigue feedback; very tired appears in {early} early set(s).", "Check the next session's opening sets and rest interval."))
    else:
        findings.append(finding("intensity", STATES[0], "neutral", f"{feedback}/{len(rows)} sets have fatigue feedback; no very-tired selection in the opening third.", "Keep recording fatigue timing after sets."))
    comparisons = []
    for ex in active:
        prev = data["previous"].get(ex["name"], [])
        for index, row in enumerate(ex["sets"]):
            if index < len(prev) and row["reps"] is not None and row["weight"] is not None and prev[index]["reps"] is not None and prev[index]["weight"] is not None and row["weight"] == prev[index]["weight"]:
                comparisons.append({"exercise": ex["name"], "set": index + 1, "weight": row["weight"], "before": prev[index]["reps"], "now": row["reps"], "delta": row["reps"]-prev[index]["reps"]})
    metrics["set_comparisons"] = comparisons
    if not comparisons:
        findings.append(finding("progression", STATES[2], "unknown", "No set matches both exercise, set position, and load in the prior session.", "Collect a comparable session before claiming progression."))
    else:
        ups = sum(c["delta"] > 0 for c in comparisons)
        downs = sum(c["delta"] < 0 for c in comparisons)
        state = STATES[1] if downs else STATES[0]
        findings.append(finding("progression", state, "watch" if downs else "positive", f"{len(comparisons)} comparable sets at the same load: {ups} higher reps, {downs} lower reps.", "Review the changed sets individually before adjusting next-session targets."))
    if not valid:
        findings.append(finding("volume", STATES[2], "unknown", "No complete reps-and-load set can be counted.", "Fill the missing set fields."))
    elif len(valid) < len(rows):
        findings.append(finding("volume", STATES[1], "watch", f"{len(valid)}/{len(rows)} performed sets have complete reps and load; counted volume is {metrics['volume_kg_reps']:g} kg-reps.", "Complete missing entries before comparing volume."))
    else:
        findings.append(finding("volume", STATES[0], "neutral", f"{len(valid)} performed sets, {metrics['volume_kg_reps']:g} kg-reps recorded; no comparable personal baseline supplied for volume judgment.", "Compare with multiple same-day sessions before changing set count."))
    if skipped:
        findings.append(finding("selection", STATES[1], "watch", f"{len(skipped)} planned exercise(s) were skipped: {', '.join(skipped)}.", "Review whether the skip repeats; its reason was not recorded."))
    else:
        findings.append(finding("selection", STATES[0], "neutral", f"{len(active)} planned exercise(s) were logged; none marked skipped.", "Keep recording skipped exercises explicitly."))
    return {"scenario": data["id"], "origin": data["origin"], "metrics": metrics, "findings": findings,
            "scope_note": "Fatigue dropdown records perceived level and timing only. It does not measure RIR, joint pain, technique, or proximity to failure."}
