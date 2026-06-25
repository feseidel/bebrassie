#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: renderer/shots/utils.py
Version: 1.0.0
Signatur: BEBRASSIE-SHOTS-MODULAR-FRANK
"""

from .colors import (
    RESET, BOLD,
    BLUE, GREEN, YELLOW, ORANGE, RED, CYAN, WHITE
)

# ---------------------------------------------------------
# Lie-Farbgebung
# ---------------------------------------------------------

def _color_lie(lie: str) -> str:
    """
    Färbt den Lie-Typ ein (Fairway, Rough, Sand, Recovery, Tee, Green).
    """
    if not lie:
        return lie

    l = lie.lower()

    if "fairway" in l:
        return GREEN + lie + RESET
    if "rough" in l:
        return YELLOW + lie + RESET
    if "sand" in l or "bunker" in l:
        return ORANGE + lie + RESET
    if "recovery" in l:
        return RED + lie + RESET
    if "tee" in l:
        return CYAN + lie + RESET
    if "green" in l:
        return BLUE + lie + RESET

    return lie


# ---------------------------------------------------------
# Shot-Type-Farbgebung
# ---------------------------------------------------------

def _color_shot_type(st: str) -> str:
    """
    Färbt den Shot-Type ein (Drive, Putt, Chip, Pitch, Recovery etc.).
    """
    if not st:
        return st

    s = st.lower()

    if "drive" in s:
        return YELLOW + st + RESET
    if "putt" in s:
        return WHITE + st + RESET
    if "chip" in s or "pitch" in s:
        return BLUE + st + RESET
    if "recovery" in s:
        return RED + st + RESET

    return st


# ---------------------------------------------------------
# Höhenunterschied formatieren
# ---------------------------------------------------------

def _format_elevation(elev: float) -> str:
    """
    Formatiert den Höhenunterschied mit +/– Zeichen.
    """
    if elev > 0:
        return f"+{elev:.1f}m"
    if elev < 0:
        return f"{elev:.1f}m"
    return "0.0m"


# ---------------------------------------------------------
# SG-Farbgebung
# ---------------------------------------------------------

def _color_sg(sg: float) -> str:
    """
    Färbt Strokes Gained Werte ein.
    """
    if sg > 0:
        return GREEN + f"{sg:+.2f}" + RESET
    if sg < 0:
        return RED + f"{sg:+.2f}" + RESET
    return WHITE + f"{sg:+.2f}" + RESET


# =====================================================================
# EOF – Datei vollständig
# =====================================================================

