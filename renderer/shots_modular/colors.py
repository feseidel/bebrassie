#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: renderer/shots/colors.py
Version: 1.0.0
Signatur: BEBRASSIE-SHOTS-MODULAR-FRANK
"""

# ANSI-Farben
RESET  = "\033[0m"
BOLD   = "\033[1m"

BLUE   = "\033[94m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
ORANGE = "\033[38;5;208m"
RED    = "\033[91m"
CYAN   = "\033[96m"
WHITE  = "\033[97m"

# Club-Farben
CLUB_COLOR = {
    "driver": YELLOW,
    "wood":   ORANGE,
    "hybrid": CYAN,
    "iron":   GREEN,
    "wedge":  BLUE,
    "putter": WHITE,
}

# ANSI entfernen
def _strip_ansi(s: str) -> str:
    codes = [
        RESET, BOLD, BLUE, GREEN, YELLOW, ORANGE, RED, CYAN, WHITE
    ]
    for c in codes:
        s = s.replace(c, "")
    return s

# Sichtbare Breite korrekt auffüllen
def _pad_visible(s: str, width: int) -> str:
    visible = _strip_ansi(s)
    if len(visible) > width:
        cut = visible[:width]
        return s.replace(visible, cut)
    return s + (" " * (width - len(visible)))

# =====================================================================
# EOF – Datei vollständig
# =====================================================================

