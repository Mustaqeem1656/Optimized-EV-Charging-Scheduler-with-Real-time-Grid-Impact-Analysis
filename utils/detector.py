"""
EV Load Detection Engine
Classifies connected loads as 4-Wheeler EV, 2-Wheeler EV, or Normal Appliance
using a multi-feature confidence scoring system.
"""

import numpy as np

# ── Detection thresholds ───────────────────────────────────────────────────────
FOUR_WHEELER = {
    "power_min": 3.3,
    "power_max": 22.0,
    "energy_min": 15.0,
    "energy_max": 80.0,
    "duration_min": 2,
    "duration_max": 10,
}

TWO_WHEELER = {
    "power_min": 0.4,
    "power_max": 2.5,
    "energy_min": 1.0,
    "energy_max": 6.0,
    "duration_min": 1,
    "duration_max": 4,
}

KNOWN_CHARGER_POWERS = [0.5, 0.75, 1.0, 1.5, 2.0, 3.3, 7.4, 11.0, 22.0]

EVENING_HOURS = list(range(17, 24)) + [0, 1]

APPLIANCE_SIGNATURES = [
    {"name": "Air Conditioner",  "power_min": 1.0, "power_max": 3.0,  "duration_max": 1.0,  "energy_max": 3.0},
    {"name": "Water Heater",     "power_min": 1.5, "power_max": 3.0,  "duration_max": 0.5,  "energy_max": 1.5},
    {"name": "Washing Machine",  "power_min": 0.4, "power_max": 1.0,  "duration_max": 1.0,  "energy_max": 1.0},
    {"name": "Microwave",        "power_min": 0.8, "power_max": 1.5,  "duration_max": 0.1,  "energy_max": 0.2},
    {"name": "refrigerator",     "power_min": 0.1, "power_max": 0.4,  "duration_max": 24.0, "energy_max": 2.0},
]


def detect_load(power_kw: float, energy_kwh: float, duration_h: float,
                arrival_h: int, load_pattern: str = "flat",
                daily_repeat: bool = False) -> dict:
    """
    Classify a load and return detection result with confidence score.

    Parameters:
        power_kw     : Peak power draw in kW
        energy_kwh   : Total energy consumed in kWh
        duration_h   : Duration of charging session in hours
        arrival_h    : Hour of plug-in (0-23)
        load_pattern : 'flat', 'spiky', or 'cycling'
        daily_repeat : Whether this load repeats daily

    Returns dict with:
        classification : '4-Wheeler EV', '2-Wheeler EV', 'Normal Appliance'
        confidence_pct : 0-100 score
        breakdown      : per-feature scores
        recommendation : what to do with this load
    """

    four_score = _score_four_wheeler(power_kw, energy_kwh, duration_h,
                                      arrival_h, load_pattern, daily_repeat)
    two_score  = _score_two_wheeler(power_kw, energy_kwh, duration_h,
                                     arrival_h, load_pattern, daily_repeat)

    # Check if it matches a known appliance signature
    appliance_match = _check_appliance(power_kw, energy_kwh, duration_h)

    # Final classification
    if appliance_match and four_score["total"] < 60 and two_score["total"] < 60:
        classification = "Normal Appliance"
        confidence = max(0, 100 - max(four_score["total"], two_score["total"]))
        best_score = {"total": confidence}
        vehicle_type = None
        appliance_name = appliance_match
    elif four_score["total"] >= two_score["total"] and four_score["total"] >= 50:
        classification = "4-Wheeler EV"
        confidence = four_score["total"]
        best_score = four_score
        vehicle_type = "4W"
        appliance_name = None
    elif two_score["total"] >= 50:
        classification = "2-Wheeler EV"
        confidence = two_score["total"]
        best_score = two_score
        vehicle_type = "2W"
        appliance_name = None
    else:
        classification = "Normal Appliance"
        confidence = max(0, 100 - max(four_score["total"], two_score["total"]))
        best_score = {"total": confidence}
        vehicle_type = None
        appliance_name = "Unknown"

    # Charger power match bonus
    charger_match = _nearest_charger(power_kw)

    return {
        "classification": classification,
        "confidence_pct": min(100, confidence),
        "vehicle_type": vehicle_type,
        "appliance_name": appliance_name,
        "charger_match_kw": charger_match,
        "breakdown": best_score,
        "schedule_eligible": classification in ["4-Wheeler EV", "2-Wheeler EV"],
        "recommendation": _get_recommendation(classification, confidence, power_kw),
        "risk_level": _get_risk(power_kw, classification),
    }


def _score_four_wheeler(power_kw, energy_kwh, duration_h,
                         arrival_h, load_pattern, daily_repeat) -> dict:
    scores = {}
    t = FOUR_WHEELER

    # Power range check (25 points)
    if t["power_min"] <= power_kw <= t["power_max"]:
        scores["power"] = 25
    elif power_kw > t["power_max"]:
        scores["power"] = 10
    else:
        scores["power"] = 0

    # Energy range check (25 points)
    if t["energy_min"] <= energy_kwh <= t["energy_max"]:
        scores["energy"] = 25
    elif energy_kwh > t["energy_max"]:
        scores["energy"] = 15
    elif energy_kwh >= t["energy_min"] * 0.5:
        scores["energy"] = 10
    else:
        scores["energy"] = 0

    # Duration check (20 points)
    if t["duration_min"] <= duration_h <= t["duration_max"]:
        scores["duration"] = 20
    elif duration_h > t["duration_max"]:
        scores["duration"] = 8
    else:
        scores["duration"] = 0

    # Load pattern (15 points)
    scores["pattern"] = 15 if load_pattern == "flat" else 5 if load_pattern == "cycling" else 0

    # Evening plug-in time (10 points)
    scores["time"] = 10 if arrival_h in EVENING_HOURS else 4

    # Daily repetition (5 points)
    scores["repetition"] = 5 if daily_repeat else 0

    scores["total"] = sum(v for k, v in scores.items() if k != "total")
    return scores


def _score_two_wheeler(power_kw, energy_kwh, duration_h,
                        arrival_h, load_pattern, daily_repeat) -> dict:
    scores = {}
    t = TWO_WHEELER

    # Power range (25 points)
    if t["power_min"] <= power_kw <= t["power_max"]:
        scores["power"] = 25
    else:
        scores["power"] = 0

    # Energy range (25 points)
    if t["energy_min"] <= energy_kwh <= t["energy_max"]:
        scores["energy"] = 25
    elif energy_kwh >= t["energy_min"] * 0.5:
        scores["energy"] = 10
    else:
        scores["energy"] = 0

    # Duration (20 points)
    if t["duration_min"] <= duration_h <= t["duration_max"]:
        scores["duration"] = 20
    else:
        scores["duration"] = 0

    # Load pattern (15 points)
    scores["pattern"] = 15 if load_pattern == "flat" else 0

    # Evening time (10 points)
    scores["time"] = 10 if arrival_h in EVENING_HOURS else 4

    # Daily repetition (5 points)
    scores["repetition"] = 5 if daily_repeat else 0

    scores["total"] = sum(v for k, v in scores.items() if k != "total")
    return scores


def _check_appliance(power_kw, energy_kwh, duration_h):
    """Return appliance name if it matches a known signature, else None."""
    for sig in APPLIANCE_SIGNATURES:
        if (sig["power_min"] <= power_kw <= sig["power_max"] and
                energy_kwh <= sig["energy_max"] and
                duration_h <= sig["duration_max"]):
            return sig["name"]
    return None


def _nearest_charger(power_kw):
    """Find the nearest standard charger power rating."""
    return min(KNOWN_CHARGER_POWERS, key=lambda x: abs(x - power_kw))


def _get_recommendation(classification, confidence, power_kw):
    if classification == "4-Wheeler EV":
        if confidence >= 80:
            return "✅ High confidence EV detected. Added to smart charging schedule."
        else:
            return "⚠️ Likely EV. Added to schedule — verify charger type."
    elif classification == "2-Wheeler EV":
        if confidence >= 80:
            return "✅ 2-Wheeler EV detected. Low impact — added to schedule."
        else:
            return "⚠️ Possible 2-Wheeler EV. Monitor load pattern."
    else:
        return "ℹ️ Normal appliance detected. Not added to EV schedule."


def _get_risk(power_kw, classification):
    if classification == "Normal Appliance":
        return "low"
    if power_kw >= 11.0:
        return "high"
    if power_kw >= 7.4:
        return "medium"
    return "low"


def batch_detect(loads: list) -> list:
    """
    Run detection on a list of load dicts.
    Each dict needs: power_kw, energy_kwh, duration_h, arrival_h
    Optional: load_pattern, daily_repeat
    """
    results = []
    for load in loads:
        result = detect_load(
            power_kw=load["power_kw"],
            energy_kwh=load["energy_kwh"],
            duration_h=load.get("duration_h", load.get("departure_h", 23) - load.get("arrival_h", 18)),
            arrival_h=load.get("arrival_h", 18),
            load_pattern=load.get("load_pattern", "flat"),
            daily_repeat=load.get("daily_repeat", False),
        )
        results.append({**load, "detection": result})
    return results


def get_detection_summary(results: list) -> dict:
    """Summarise batch detection results."""
    four_wheelers = [r for r in results if r["detection"]["classification"] == "4-Wheeler EV"]
    two_wheelers  = [r for r in results if r["detection"]["classification"] == "2-Wheeler EV"]
    appliances    = [r for r in results if r["detection"]["classification"] == "Normal Appliance"]
    high_risk     = [r for r in results if r["detection"]["risk_level"] == "high"]

    return {
        "total": len(results),
        "four_wheelers": len(four_wheelers),
        "two_wheelers": len(two_wheelers),
        "appliances": len(appliances),
        "high_risk": len(high_risk),
        "schedule_eligible": len(four_wheelers) + len(two_wheelers),
        "avg_confidence": round(
            sum(r["detection"]["confidence_pct"] for r in results) / max(len(results), 1), 1
        ),
    }