#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: renderer/shots/table_main.py
Version: 1.0.0
Signatur: BEBRASSIE-SHOTS-MODULAR-FRANK
"""

from typing import List, Dict, Any

from .colors import RESET, BOLD, WHITE, _pad_visible
from .utils import _color_lie, _color_shot_type, _format_elevation, _color_sg
from .club import _format_club_display


# ---------------------------------------------------------
# Haupttabelle: SCHLÄGE – DETAILS
# ---------------------------------------------------------

def render_shots_table(shots: List[Dict[str, Any]]) -> str:
    """
    Rendert die Haupttabelle aller Schläge eines Lochs.
    """

    if not shots:
        return BOLD + "Keine Schläge vorhanden." + RESET

    # Tabellenkopf
    header = (
        f"{BOLD}"
        f"{_pad_visible('Nr', 3)} "
        f"{_pad_visible('Schläger', 8)} "
        f"{_pad_visible('Typ', 10)} "
        f"{_pad_visible('Lie', 10)} "
        f"{_pad_visible('Dist', 6)} "
        f"{_pad_visible('Höhe', 6)} "
        f"{_pad_visible('SG', 6)} "
        f"{_pad_visible('Ziel', 10)}"
        f"{RESET}"
    )

    lines = [header]

    # Tabellenzeilen
    for i, s in enumerate(shots, start=1):
        club = _format_club_display(s.get("club", ""))
        stype = _color_shot_type(s.get("shot_type", ""))
        lie = _color_lie(s.get("lie", ""))
        dist = f"{s.get('distance', 0):.0f}m"
        elev = _format_elevation(s.get("elevation", 0.0))
        sg = _color_sg(s.get("sg", 0.0))
        target = s.get("target", "-")

        line = (
            f"{_pad_visible(str(i), 3)} "
            f"{_pad_visible(club, 8)} "
            f"{_pad_visible(stype, 10)} "
            f"{_pad_visible(lie, 10)} "
            f"{_pad_visible(dist, 6)} "
            f"{_pad_visible(elev, 6)} "
            f"{_pad_visible(sg, 6)} "
            f"{_pad_visible(target, 10)}"
        )

        lines.append(line)

    return "\n".join(lines)


# =====================================================================
# EOF – Datei vollständig
# =====================================================================

