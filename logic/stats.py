#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: logic/stats.py
Version: 1.1.0
Geändert: 2026-04-18 22:30
Signatur: BEBRASSIE-FINAL-FRANK
"""

from typing import Dict, Any, List, Tuple


def _build_hole_maps(course_holes: List[Dict[str, Any]]) -> Tuple[Dict[str, int], Dict[int, int]]:
    """
    Baut:
    - courseHole._id -> holeNumber
    - holeNumber -> par
    """
    id_to_no: Dict[str, int] = {}
    no_to_par: Dict[int, int] = {}

    for h in course_holes:
        hid = h.get("_id")
        hn = h.get("holeNumber")
        par = h.get("parMen") or h.get("par") or 4
        if hid and hn is not None:
            id_to_no[str(hid)] = int(hn)
        if hn is not None:
            no_to_par[int(hn)] = int(par)

    return id_to_no, no_to_par


def compute_stats(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Berechnet grundlegende Rundenstatistiken:
    - FIR %
    - GIR %
    - Scrambling %

    Basis:
    - shotFrom: "tee", "fairway", "rough", "green", ...
    - shotTo:   "fairway", "rough", "green", "holed", ...
    - number:   Schlagnummer pro Loch (0-basiert)
    """

    course_holes = data.get("course_holes", [])
    shots: List[Dict[str, Any]] = data.get("shots", [])

    hole_id_to_no, hole_no_to_par = _build_hole_maps(course_holes)

    # Shots pro Lochnummer gruppieren
    shots_by_hole_no: Dict[int, List[Dict[str, Any]]] = {}
    for s in shots:
        ch = s.get("courseHole")
        if isinstance(ch, dict):
            ch = ch.get("_id")
        if not ch:
            continue
        hn = hole_id_to_no.get(str(ch))
        if hn is None:
            continue
        shots_by_hole_no.setdefault(hn, []).append(s)

    fir_hits = 0
    fir_possible = 0

    gir_hits = 0
    gir_possible = 0

    scrambling_success = 0
    scrambling_chances = 0

    for hn, hole_shots in shots_by_hole_no.items():
        par = hole_no_to_par.get(hn, 4)

        # nach Schlagnummer sortieren
        hole_shots_sorted = sorted(hole_shots, key=lambda s: s.get("number", 0))
        if not hole_shots_sorted:
            continue

        score = len(hole_shots_sorted)
        first = hole_shots_sorted[0]
        last = hole_shots_sorted[-1]

        # ------------------------------------------------------------
        # FIR
        # ------------------------------------------------------------
        if par >= 4:
            fir_possible += 1
            if (first.get("shotFrom", "").lower() == "tee" and
                    first.get("shotTo", "").lower() == "fairway"):
                fir_hits += 1

        # ------------------------------------------------------------
        # GIR
        # ------------------------------------------------------------
        if par > 2:
            gir_possible += 1

            # letzter Nicht-Putt-Schlag (shotFrom != "green")
            non_putts = [s for s in hole_shots_sorted if s.get("shotFrom", "").lower() != "green"]
            last_approach = non_putts[-1] if non_putts else None

            gir_hit = False
            if last_approach is not None:
                if last_approach.get("shotTo", "").lower() == "green":
                    # GIR: auf dem Grün mit Par-2 oder besser
                    if score <= par - 2:
                        gir_hit = True

            if gir_hit:
                gir_hits += 1

            # --------------------------------------------------------
            # Scrambling
            # --------------------------------------------------------
            if not gir_hit:
                # Chance: Par oder besser trotz verfehltem GIR
                scrambling_chances += 1
                if last.get("shotTo", "").lower() == "holed" and score <= par:
                    scrambling_success += 1

    fir_pct = (fir_hits / fir_possible * 100) if fir_possible else 0.0
    gir_pct = (gir_hits / gir_possible * 100) if gir_possible else 0.0
    scrambling_pct = (
        (scrambling_success / scrambling_chances * 100)
        if scrambling_chances
        else 0.0
    )

    return {
        "fir": fir_pct,
        "gir": gir_pct,
        "scrambling": scrambling_pct,
        "fir_hits": fir_hits,
        "fir_possible": fir_possible,
        "gir_hits": gir_hits,
        "gir_possible": gir_possible,
        "scrambling_success": scrambling_success,
        "scrambling_chances": scrambling_chances,
    }


# EOF — logic/stats.py — BEBRASSIE-FINAL-FRANK — do not edit below this line

