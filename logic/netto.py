#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: logic/netto.py
Version: 1.0.0
Signatur: BEBRASSIE-FINAL-FRANK
"""

from typing import Dict, Any, List


def compute_vorgaben(course_handicap: int, holes_by_no: Dict[int, Dict[str, Any]]) -> List[int]:
    """
    Verteilung der Vorgabenschläge nach HCP-Reihenfolge.
    Beispiel: CH = 13 → jeder bekommt 1, und die 4 schwersten Löcher bekommen +1.
    """

    # Hole → HCP
    hcp_list = []
    for hn, hole in holes_by_no.items():
        hcp = hole.get("hcpMen") or hole.get("hcp") or 1
        hcp_list.append((hn, int(hcp)))

    # Nach HCP sortieren (1 = schwerstes Loch)
    hcp_list.sort(key=lambda x: x[1])

    vorgaben = [0] * len(holes_by_no)

    # Jeder bekommt mindestens floor(CH / 18)
    base = course_handicap // 18
    rest = course_handicap % 18

    for hn, _ in hcp_list:
        vorgaben[hn - 1] = base

    # Die schwersten "rest" Löcher bekommen +1
    for i in range(rest):
        hn, _ = hcp_list[i]
        vorgaben[hn - 1] += 1

    return vorgaben


def compute_netto_per_hole(
    played_round: Dict[str, Any],
    holes_by_no: Dict[int, Dict[str, Any]],
    shots_by_hole: Dict[int, List[Dict[str, Any]]],
) -> Dict[str, Any]:
    """
    Berechnet Netto-Schläge, Netto-Stableford und Vorgaben.
    """

    course_handicap = played_round.get("courseHandicap", 0)
    total_holes = len(holes_by_no)

    # Vorgaben berechnen
    vorgaben = compute_vorgaben(course_handicap, holes_by_no)

    netto_scores: List[int] = []
    netto_points: List[int] = []

    for hn in range(1, total_holes + 1):
        hole = holes_by_no[hn]
        par = hole.get("parMen") or hole.get("par") or 4

        strokes = len(shots_by_hole.get(hn, []))
        vg = vorgaben[hn - 1]

        # Netto-Schläge
        netto_score = strokes - vg
        netto_scores.append(netto_score)

        # Netto-Stableford
        points = 2 + (par - netto_score)
        if points < 0:
            points = 0
        netto_points.append(points)

    netto_sum = sum(netto_points)

    return {
        "vorgaben": vorgaben,
        "netto_scores": netto_scores,
        "netto_points": netto_points,
        "netto_sum": netto_sum,
    }


# EOF — logic/netto.py — BEBRASSIE-FINAL-FRANK

