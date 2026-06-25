#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: renderer/shots/main.py
Version: 1.0.0
Signatur: BEBRASSIE-SHOTS-MODULAR-FRANK
"""

from typing import List, Dict, Any

from .table_main import render_shots_table
from .performance import render_performance
from .proximity import render_proximity
from .details import render_details


# ---------------------------------------------------------
# Hauptfunktion: Shots rendern (Ersatz für shots.py)
# ---------------------------------------------------------

def render_shots(shots: List[Dict[str, Any]]) -> str:
    """
    Orchestriert das komplette Shots-Rendering:
    - Haupttabelle
    - Performance-Analyse
    - Proximity-Analyse
    - Detailblöcke
    """

    if not shots:
        return "Keine Shot-Daten vorhanden."

    blocks = []

    # 1) Haupttabelle
    blocks.append(render_shots_table(shots))
    blocks.append("")

    # 2) Performance
    blocks.append(render_performance(shots))
    blocks.append("")

    # 3) Proximity
    blocks.append(render_proximity(shots))
    blocks.append("")

    # 4) Details
    blocks.append(render_details(shots))

    return "\n".join(blocks)


# =====================================================================
# EOF – Datei vollständig
# =====================================================================

