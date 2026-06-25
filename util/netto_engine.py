#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: util/netto_engine.py
Version: 1.0.5
Signatur: BEBRASSIE-NETTO-CEIL-FRANK
"""

from typing import List, Dict, Any
import math


def _extract_hcp(hole: Dict[str, Any]) -> int:
    """
    HCP-Feld exakt wie in der Scorecard lesen.
    """
    return (
        hole.get("hcp")
        or hole.get("handicap")
        or hole.get("strokeIndex")
        or hole.get("handicapMan")
        or hole.get("handicapWoman")
        or 18
    )


def calculate_vorgabenschlaege(course_handicap: int, handicap_list: List[int]) -> List[int]:
    """
    Verteilt Vorgabenschläge pro Loch gemäß deutschem Stableford.
    course_handicap = CH für GENAU diese Anzahl Löcher (n = len(handicap_list)).
    """
    n = len(handicap_list)
    base = course_handicap // n
    rest = course_handicap % n

    vorgabe = [base] * n

    if rest > 0:
        sorted_idx = sorted(range(n), key=lambda i: handicap_list[i])
        for i in range(rest):
            vorgabe[sorted_idx[i]] += 1

    return vorgabe


def calculate_netto_score(brutto: int, vorgabe: int) -> int:
    if brutto is None:
        return None
    return brutto - vorgabe


def calculate_netto_stableford(par: int, netto_score: int) -> int:
    if netto_score is None or par is None:
        return 0

    diff = netto_score - par

    if diff <= -4:
        return 6
    if diff == -3:
        return 5
    if diff == -2:
        return 4
    if diff == -1:
        return 3
    if diff == 0:
        return 2
    if diff == 1:
        return 1
    return 0


def calculate_netto_for_round(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Berechnet Netto pro Loch und Netto gesamt.

    Erwartet:
        data["played_round"]          → enthält courseHandicap oder hciCap.value (18-Loch-Basis)
        data["course_holes"][i]       → enthält HCP/Par
        data["scorecard"][i]["score"] → Brutto-Schläge pro Loch
    """
    pr = data["played_round"]
    holes = data["course_holes"]
    sc = data["scorecard"]

    # nur gespielte Löcher
    if len(holes) != len(sc):
        holes = holes[:len(sc)]

    n = len(holes)
    if n == 0:
        return {"netto": [], "netto_sum": 0, "vorgaben": [], "netto_scores": []}

    # 18-Loch-CH holen
    ch18 = pr.get("courseHandicap") or pr.get("hciCap", {}).get("value") or 0
    ch18 = float(ch18)

    # CH auf n Löcher skalieren – mit CEIL (wie auf deiner Karte: 25 → 13 für 9 Löcher)
    ch = int(math.ceil(ch18 * n / 18.0))

    # HCP-Liste pro Loch (wie Scorecard)
    handicap_list = [_extract_hcp(h) for h in holes]

    # Vorgaben pro Loch
    vorgaben = calculate_vorgabenschlaege(ch, handicap_list)

    netto_scores: List[int] = []
    netto_points: List[int] = []
    total = 0

    for i, hole in enumerate(holes):
        par = hole.get("parMen") or hole.get("par") or 0
        brutto = sc[i].get("score")

        vg = vorgaben[i]
        netto = calculate_netto_score(brutto, vg)
        pts = calculate_netto_stableford(par, netto)

        netto_scores.append(netto)
        netto_points.append(pts)
        total += pts

        sc[i]["netto"] = netto
        sc[i]["netto_pts"] = pts
        sc[i]["vorgabe"] = vg

    return {
        "netto": netto_points,
        "netto_sum": total,
        "vorgaben": vorgaben,
        "netto_scores": netto_scores,
    }


# EOF — util/netto_engine.py — BEBRASSIE-NETTO-CEIL-FRANK

