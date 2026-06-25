#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: logic/stableford.py
Version: 1.2.0
Geändert: 2026-04-18 23:05
Signatur: BEBRASSIE-FINAL-FRANK
"""

from typing import Dict, Any, List


def compute_stableford(
    data: Dict[str, Any],
    shots_by_hole: Dict[int, List[Dict[str, Any]]],
    course_holes: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Berechnet Stableford pro Loch und Gesamt.

    Rückgabe:
    {
        "holes": {
            loch_nr: {
                "gross_points": int,
                "net_points": int,
            },
            ...
        },
        "total_gross": int,
        "total_net": int,
    }
    """

    stableford_per_hole: Dict[int, Dict[str, int]] = {}
    total_gross = 0
    total_net = 0

    # course_holes ist eine Liste aus Dicts
    # wir iterieren über die Lochdefinitionen
    for hole in course_holes:
        hn = hole.get("holeNumber")
        if hn is None:
            continue

        par = (
            hole.get("parMen")
            or hole.get("parWomen")
            or hole.get("par")
            or hole.get("parValue")
            or 4
        )

        # Shots für dieses Loch
        hole_shots = shots_by_hole.get(hn, [])

        if not hole_shots:
            gross_points = 0
            net_points = 0
        else:
            strokes = len(hole_shots)

            # Standard-Stableford
            gross_points = 2 + (par - strokes)
            if gross_points < 0:
                gross_points = 0

            # Netto = Brutto (kein Vorgabenmodell)
            net_points = gross_points

        stableford_per_hole[hn] = {
            "gross_points": gross_points,
            "net_points": net_points,
        }

        total_gross += gross_points
        total_net += net_points

    return {
        "holes": stableford_per_hole,
        "total_gross": total_gross,
        "total_net": total_net,
    }


# EOF — logic/stableford.py — BEBRASSIE-FINAL-FRANK

