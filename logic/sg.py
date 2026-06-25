#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: logic/sg.py
Version: 1.3.0
Geändert: 2026-04-18 22:45
Signatur: BEBRASSIE-FINAL-FRANK
"""

from typing import Dict, Any, List


def classify_shot_type(shot: Dict[str, Any]) -> str:
    shot_from = (shot.get("shotFrom") or "").lower()
    remaining = shot.get("remainingDistance") or 0.0

    if shot_from == "tee":
        return "tee"
    if shot_from == "green":
        return "putt"
    if remaining > 100:
        return "long"
    return "short"


def compute_sg_per_hole(data: Dict[str, Any]) -> Dict[int, Dict[str, float]]:
    shots = data.get("shots", [])
    course_holes = data.get("course_holes", [])

    # Mapping courseHole._id → holeNumber
    id_to_no = {}
    for h in course_holes:
        hid = str(h.get("_id"))
        hn = h.get("holeNumber")
        if hid and hn is not None:
            id_to_no[hid] = int(hn)

    # Shots pro Loch gruppieren
    shots_by_hole_no = {}
    for s in shots:
        ch = s.get("courseHole")
        ch = str(ch)  # WICHTIG: immer String
        hn = id_to_no.get(ch)
        if hn is None:
            continue
        shots_by_hole_no.setdefault(hn, []).append(s)

    result = {}

    for hn, hole_shots in shots_by_hole_no.items():
        sg_tee = sg_long = sg_short = sg_putt = 0.0

        for s in hole_shots:
            sg_val = float((s.get("strokesGained") or {}).get("MEN18", 0.0))
            cat = classify_shot_type(s)

            if cat == "tee":
                sg_tee += sg_val
            elif cat == "long":
                sg_long += sg_val
            elif cat == "short":
                sg_short += sg_val
            elif cat == "putt":
                sg_putt += sg_val

        result[hn] = {
            "tee": sg_tee,
            "long": sg_long,
            "short": sg_short,
            "putt": sg_putt,
            "total": sg_tee + sg_long + sg_short + sg_putt,
        }

    return result


def compute_sg_sums(data: Dict[str, Any]) -> Dict[str, float]:
    sg_per_hole = compute_sg_per_hole(data)

    sg_tee = sg_long = sg_short = sg_putt = 0.0

    for sg in sg_per_hole.values():
        sg_tee += sg["tee"]
        sg_long += sg["long"]
        sg_short += sg["short"]
        sg_putt += sg["putt"]

    return {
        "tee": sg_tee,
        "long": sg_long,
        "short": sg_short,
        "putt": sg_putt,
        "total": sg_tee + sg_long + sg_short + sg_putt,
    }


# EOF — logic/sg.py — BEBRASSIE-FINAL-FRANK

