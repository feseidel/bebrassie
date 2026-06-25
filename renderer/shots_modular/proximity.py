#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: renderer/shots/proximity.py
Version: 1.0.0
Signatur: BEBRASSIE-SHOTS-MODULAR-FRANK
"""

from typing import List, Dict, Any
from .colors import RESET, BOLD, WHITE, GREEN, RED
from .utils import _color_sg
from .performance import _sg_bar


# ---------------------------------------------------------
# Distanz-Buckets definieren
# ---------------------------------------------------------

BUCKETS = [
    (0, 30),
    (30, 60),
    (60, 90),
    (90, 120),
]


def _bucket_label(lo: int, hi: int) -> str:
    return f"{lo}-{hi}m"


# ---------------------------------------------------------
# Wedge-Shots filtern
# ---------------------------------------------------------

def _is_wedge(club: str) -> bool:
    if not club:
        return False
    c = club.lower()
    return (
        "wedge" in c or
        "pw" in c or
        "gw" in c or
        "sw" in c or
        "lw" in c
    )


# ---------------------------------------------------------
# Proximity aggregieren
# ---------------------------------------------------------

def _aggregate_proximity(shots: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """
    Aggregiert Proximity und SG pro Distanz-Bucket.
    """
    data = {
        _bucket_label(lo, hi): {"count": 0, "prox_sum": 0.0, "sg_sum": 0.0}
        for lo, hi in BUCKETS
    }

    for s in shots:
        if not _is_wedge(s.get("club", "")):
            continue

        dist = s.get("distance", 0.0)
        prox = s.get("proximity", None)
        sg = s.get("sg", 0.0)

        if prox is None:
            continue

        for lo, hi in BUCKETS:
            if lo <= dist < hi:
                key = _bucket_label(lo, hi)
                data[key]["count"] += 1
                data[key]["prox_sum"] += prox
                data[key]["sg_sum"] += sg
                break

    return data


# ---------------------------------------------------------
# Proximity-Block rendern
# ---------------------------------------------------------

def render_proximity(shots: List[Dict[str, Any]]) -> str:
    """
    Rendert den Block 'WEDGE PROXIMITY ANALYSE'.
    """
    agg = _aggregate_proximity(shots)

    lines = []
    lines.append(BOLD + "WEDGE PROXIMITY ANALYSE" + RESET)
    lines.append("")

    for label, d in agg.items():
        count = d["count"]
        if count == 0:
            avg_prox = None
            sg = 0.0
        else:
            avg_prox = d["prox_sum"] / count
            sg = d["sg_sum"]

        lines.append(f"{BOLD}{label}{RESET}")
        lines.append(f"  Schläge: {count}")

        if avg_prox is None:
            lines.append("  Proximity: –")
        else:
            lines.append(f"  Proximity Ø: {avg_prox:.1f} m")

        lines.append(f"  SG gesamt: {_color_sg(sg)}")
        lines.append(f"  SG-Balken: {_sg_bar(sg)}")
        lines.append("")

    return "\n".join(lines)


# =====================================================================
# EOF – Datei vollständig
# =====================================================================

