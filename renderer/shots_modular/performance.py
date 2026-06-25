#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: renderer/shots/performance.py
Version: 1.0.0
Signatur: BEBRASSIE-SHOTS-MODULAR-FRANK
"""

from typing import List, Dict, Any
from .colors import RESET, BOLD, GREEN, RED, WHITE
from .utils import _color_sg


# ---------------------------------------------------------
# Hilfsfunktion: SG-Balken
# ---------------------------------------------------------

def _sg_bar(value: float, width: int = 20) -> str:
    """
    Erzeugt einen farbigen SG-Balken.
    Positive Werte → grün, negative → rot.
    """
    if value == 0:
        return WHITE + "-" * width + RESET

    half = width // 2
    if value > 0:
        filled = min(half, int(abs(value) * 2))
        return WHITE + "-" * half + GREEN + "+" * filled + RESET + WHITE + "-" * (half - filled) + RESET
    else:
        filled = min(half, int(abs(value) * 2))
        return WHITE + "-" * (half - filled) + RED + "-" * filled + RESET + WHITE + "-" * half + RESET


# ---------------------------------------------------------
# Kategorie bestimmen
# ---------------------------------------------------------

def _category_for_club(club: str) -> str:
    c = club.lower()
    if "driver" in c:
        return "Driver"
    if "wood" in c or "fw" in c or "hybrid" in c or "rescue" in c:
        return "Woods/Hybrids"
    if "iron" in c or c.startswith("i"):
        return "Irons"
    if "wedge" in c or "pw" in c or "gw" in c or "sw" in c or "lw" in c:
        return "Wedges"
    if "putter" in c:
        return "Putts"
    return "Sonstige"


# ---------------------------------------------------------
# Performance aggregieren
# ---------------------------------------------------------

def _aggregate_performance(shots: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """
    Aggregiert SG, Distanzen und Trefferquoten pro Kategorie.
    """
    categories = {
        "Driver": {"sg": 0.0, "count": 0, "dist": 0.0},
        "Woods/Hybrids": {"sg": 0.0, "count": 0, "dist": 0.0},
        "Irons": {"sg": 0.0, "count": 0, "dist": 0.0},
        "Wedges": {"sg": 0.0, "count": 0, "dist": 0.0},
        "Putts": {"sg": 0.0, "count": 0, "dist": 0.0},
        "Sonstige": {"sg": 0.0, "count": 0, "dist": 0.0},
    }

    for s in shots:
        cat = _category_for_club(s.get("club", ""))
        categories[cat]["sg"] += s.get("sg", 0.0)
        categories[cat]["count"] += 1
        categories[cat]["dist"] += s.get("distance", 0.0)

    return categories


# ---------------------------------------------------------
# Performance-Block rendern
# ---------------------------------------------------------

def render_performance(shots: List[Dict[str, Any]]) -> str:
    """
    Rendert den Premium-Block 'SCHLÄGER PERFORMANCE'.
    """
    if not shots:
        return BOLD + "Keine Performance-Daten verfügbar." + RESET

    agg = _aggregate_performance(shots)

    lines = []
    lines.append(BOLD + "SCHLÄGER PERFORMANCE" + RESET)
    lines.append("")

    for cat, data in agg.items():
        sg = data["sg"]
        count = data["count"]
        dist = data["dist"]

        avg_dist = dist / count if count > 0 else 0.0

        lines.append(f"{BOLD}{cat}{RESET}")
        lines.append(f"  Schläge: {count}")
        lines.append(f"  Distanz gesamt: {dist:.1f} m")
        lines.append(f"  Ø Distanz: {avg_dist:.1f} m")
        lines.append(f"  SG gesamt: {_color_sg(sg)}")
        lines.append(f"  SG-Balken: {_sg_bar(sg)}")
        lines.append("")

    return "\n".join(lines)


# =====================================================================
# EOF – Datei vollständig
# =====================================================================

