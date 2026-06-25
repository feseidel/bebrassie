#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: sg_buckets.py
Version: 1.1.0
Geändert: 2026-04-20
Signatur: BEBRASSIE-SG-BUCKETS-FRANK
"""

from typing import Dict, Any, List, Optional


SGKey = str  # z.B. "MEN18"


def _get_sg_value(shot: Dict[str, Any], sg_key: SGKey) -> Optional[float]:
    sg = shot.get("strokesGained") or {}
    val = sg.get(sg_key)
    if isinstance(val, (int, float)):
        return float(val)
    return None


def detect_direction(shot: Dict[str, Any]) -> str:
    """
    Richtungserkennung:
    1. Wenn shotTo 'right'/'left' enthält → Vorrang
    2. Sonst xDeviation:
         > 0 → rechts
         < 0 → links
         = 0 → mitte
    """
    st = (shot.get("shotTo") or "").lower()

    if "right" in st:
        return "rechts"
    if "left" in st:
        return "links"

    deviation = shot.get("deviation") or {}
    xdev = deviation.get("xDeviation")
    if isinstance(xdev, (int, float)):
        if xdev > 0:
            return "rechts"
        if xdev < 0:
            return "links"

    return "mitte"


def classify_sg_area(shot: Dict[str, Any]) -> str:
    """
    SG-Bereich:
    - tee   → Tee-Shot
    - putt  → Putt (egal welche Distanz)
    - short → Nicht-Putt, Distanz < 46
    - long  → Nicht-Putt, Distanz ≥ 46
    """
    shot_type = (shot.get("shotType") or "").lower()
    remaining = shot.get("remainingDistance")

    if shot_type == "teeshot":
        return "tee"

    if shot_type == "putt":
        return "putt"

    if not isinstance(remaining, (int, float)):
        return "long"

    if remaining < 46:
        return "short"

    return "long"


def classify_sg_tee_bucket(shot: Dict[str, Any]) -> str:
    st = (shot.get("shotTo") or "").lower()
    direction = detect_direction(shot)

    if st == "fairway":
        return "Fairway"
    if st == "bunker":
        return "Bunker"
    if st == "penalty":
        return "Penalty"

    if st.startswith("recovery"):
        return f"Recovery {direction}"

    if st.startswith("lostball") or st == "lost":
        return f"Verloren {direction}"

    if st in ("rough", "roughout", "semirough"):
        return f"Semirough {direction}"

    return "Unbekannt"


def classify_sg_long_bucket(shot: Dict[str, Any]) -> str:
    d = shot.get("remainingDistance")
    if not isinstance(d, (int, float)):
        return "Unbekannt"

    if d >= 229:
        return "229+"
    if d >= 192:
        return "192–229"
    if d >= 155:
        return "155–192"
    if d >= 119:
        return "119–155"
    if d >= 82:
        return "82–119"
    if d >= 46:
        return "46–82"
    return "Unbekannt"


def classify_sg_short_bucket(shot: Dict[str, Any]) -> str:
    d = shot.get("remainingDistance")
    if not isinstance(d, (int, float)):
        return "Unbekannt"

    if d >= 37:
        return "37–46"
    if d >= 27:
        return "27–37"
    if d >= 18:
        return "18–27"
    if d >= 9:
        return "9–18"
    if d >= 0:
        return "0–9"
    return "Unbekannt"


def classify_sg_putt_bucket(shot: Dict[str, Any]) -> str:
    d = shot.get("remainingDistance")
    if not isinstance(d, (int, float)) or d < 0:
        return "Unbekannt"

    if d > 9.14:
        return "XXL"
    if d > 4.57:
        return "XL"
    if d > 2.44:
        return "L"
    if d > 1.32:
        return "M"
    if d > 0.61:
        return "S"
    return "XS"


def accumulate_sg(shots: List[Dict[str, Any]], sg_key: SGKey = "MEN18") -> Dict[str, Any]:
    """
    Aggregiert SG nach:
    - Total
    - Tee / Long / Short / Putt
    - Buckets je Bereich + Anzahl der Schläge
    """
    result: Dict[str, Any] = {
        "total": 0.0,
        "tee": {"total": 0.0, "buckets": {}, "counts": {}},
        "long": {"total": 0.0, "buckets": {}, "counts": {}},
        "short": {"total": 0.0, "buckets": {}, "counts": {}},
        "putt": {"total": 0.0, "buckets": {}, "counts": {}},
    }

    for shot in shots:
        sg_val = _get_sg_value(shot, sg_key)
        if sg_val is None:
            continue

        area = classify_sg_area(shot)
        result["total"] += sg_val

        if area == "tee":
            area_data = result["tee"]
            bucket = classify_sg_tee_bucket(shot)
        elif area == "long":
            area_data = result["long"]
            bucket = classify_sg_long_bucket(shot)
        elif area == "short":
            area_data = result["short"]
            bucket = classify_sg_short_bucket(shot)
        elif area == "putt":
            area_data = result["putt"]
            bucket = classify_sg_putt_bucket(shot)
        else:
            continue

        buckets = area_data["buckets"]
        counts = area_data["counts"]

        if bucket not in buckets:
            buckets[bucket] = 0.0
        if bucket not in counts:
            counts[bucket] = 0

        buckets[bucket] += sg_val
        counts[bucket] += 1

        area_data["total"] += sg_val

    return result


# EOF — sg_buckets.py — BEBRASSIE-SG-BUCKETS-FRANK

