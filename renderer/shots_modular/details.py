#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: renderer/shots/details.py
Version: 1.0.0
Signatur: BEBRASSIE-SHOTS-MODULAR-FRANK
"""

from typing import List, Dict, Any

from .colors import RESET, BOLD, WHITE, _pad_visible
from .utils import _color_lie, _color_shot_type, _format_elevation, _color_sg
from .club import _detect_club_type, _format_club_display


# ---------------------------------------------------------
# Shots nach Kategorien gruppieren
# ---------------------------------------------------------

def _group_by_category(shots: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    groups = {
        "Driver": [],
        "Woods/Hybrids": [],
        "Irons": [],
        "Wedges": [],
        "Putts": [],
        "Sonstige": [],
    }

    for s in shots:
        ctype = _detect_club_type(s.get("club", ""))

        if ctype == "driver":
            groups["Driver"].append(s)
        elif ctype in ("wood", "hybrid"):
            groups["Woods/Hybrids"].append(s)
        elif ctype == "iron":
            groups["Irons"].append(s)
        elif ctype == "wedge":
            groups["Wedges"].append(s)
        elif ctype == "putter":
            groups["Putts"].append(s)
        else:
            groups["Sonstige"].append(s)

    return groups


# ---------------------------------------------------------
# Einzelnen Detailblock rendern
# ---------------------------------------------------------

def _render_detail_block(title: str, shots: List[Dict[str, Any]]) -> str:
    if not shots:
        return ""

    lines = []
    lines.append(BOLD + title + RESET)
    lines.append("")

    header = (
        f"{BOLD}"
        f"{_pad_visible('Nr', 3)} "
        f"{_pad_visible('Club', 8)} "
        f"{_pad_visible('Typ', 10)} "
        f"{_pad_visible('Lie', 10)} "
        f"{_pad_visible('Dist', 6)} "
        f"{_pad_visible('Höhe', 6)} "
        f"{_pad_visible('SG', 6)} "
        f"{_pad_visible('Ziel', 10)} "
        f"{_pad_visible('Prox', 6)}"
        f"{RESET}"
    )
    lines.append(header)

    for i, s in enumerate(shots, start=1):
        club = _format_club_display(s.get("club", ""))
        stype = _color_shot_type(s.get("shot_type", ""))
        lie = _color_lie(s.get("lie", ""))
        dist = f"{s.get('distance', 0):.0f}m"
        elev = _format_elevation(s.get("elevation", 0.0))
        sg = _color_sg(s.get("sg", 0.0))
        target = s.get("target", "-")
        prox = s.get("proximity", None)
        prox_str = f"{prox:.1f}m" if prox is not None else "-"

        line = (
            f"{_pad_visible(str(i), 3)} "
            f"{_pad_visible(club, 8)} "
            f"{_pad_visible(stype, 10)} "
            f"{_pad_visible(lie, 10)} "
            f"{_pad_visible(dist, 6)} "
            f"{_pad_visible(elev, 6)} "
            f"{_pad_visible(sg, 6)} "
            f"{_pad_visible(target, 10)} "
            f"{_pad_visible(prox_str, 6)}"
        )

        lines.append(line)

    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------
# Gesamte Detailansicht rendern
# ---------------------------------------------------------

def render_details(shots: List[Dict[str, Any]]) -> str:
    """
    Rendert alle Detailblöcke (Driver, Woods/Hybrids, Irons, Wedges, Putts).
    """
    groups = _group_by_category(shots)

    blocks = []
    blocks.append(_render_detail_block("DRIVER – DETAILS", groups["Driver"]))
    blocks.append(_render_detail_block("WOODS / HYBRIDS – DETAILS", groups["Woods/Hybrids"]))
    blocks.append(_render_detail_block("IRONS – DETAILS", groups["Irons"]))
    blocks.append(_render_detail_block("WEDGES – DETAILS", groups["Wedges"]))
    blocks.append(_render_detail_block("PUTTS – DETAILS", groups["Putts"]))
    blocks.append(_render_detail_block("SONSTIGE – DETAILS", groups["Sonstige"]))

    # Nur nicht-leere Blöcke zusammenführen
    return "\n".join([b for b in blocks if b.strip()])


# =====================================================================
# EOF – Datei vollständig
# =====================================================================

