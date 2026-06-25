#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: renderer/shots/club.py
Version: 1.0.0
Signatur: BEBRASSIE-SHOTS-MODULAR-FRANK
"""

from .colors import (
    RESET, BOLD,
    BLUE, GREEN, YELLOW, ORANGE, RED, CYAN, WHITE,
    CLUB_COLOR
)

# ---------------------------------------------------------
# Club-Typ erkennen
# ---------------------------------------------------------

def _detect_club_type(club_full: str) -> str:
    """
    Ermittelt den Schlägertyp aus dem vollständigen Clubnamen.
    """
    if not club_full:
        return "unknown"

    c = club_full.lower()

    if "driver" in c:
        return "driver"
    if "wood" in c or "fw" in c:
        return "wood"
    if "hybrid" in c or "rescue" in c or "h" == c.strip():
        return "hybrid"
    if "iron" in c or c.startswith("i") or "eisen" in c:
        return "iron"
    if "wedge" in c or "gw" in c or "sw" in c or "lw" in c or "pw" in c:
        return "wedge"
    if "putter" in c:
        return "putter"

    return "unknown"


# ---------------------------------------------------------
# Clubnamen normalisieren
# ---------------------------------------------------------

def _normalize_club_prefix(club_full: str) -> str:
    """
    Entfernt Herstellerpräfixe und vereinheitlicht die Darstellung.
    Beispiel: 'Titleist T100 PW' → 'PW'
    """
    if not club_full:
        return club_full

    parts = club_full.split()
    # Letztes Element ist fast immer der eigentliche Schläger
    return parts[-1]


# ---------------------------------------------------------
# Club farbig darstellen
# ---------------------------------------------------------

def _format_club_display(club_full: str) -> str:
    """
    Gibt den Schläger farbig formatiert zurück.
    """
    ctype = _detect_club_type(club_full)
    color = CLUB_COLOR.get(ctype, WHITE)
    short = _normalize_club_prefix(club_full)
    return f"{color}{short}{RESET}"


# =====================================================================
# EOF – Datei vollständig
# =====================================================================

