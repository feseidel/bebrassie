#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Tabellen-Heatmaps – SG/Schlag + Balken
Version: 1.0
Signatur: HEATMAP-TABLE-FRANK
"""

from util.colors import RESET
from renderer.heatmap_utils import color_sg, make_bar


def render_table_heatmap(title, data):
    print(title)
    print("Distanz       Anz   SG Summe   SG/Schlag   Balken")
    print("--------------------------------------------------")

    for label, count, sg_sum, avg in data:
        col = color_sg(avg)
        bar = make_bar(avg)
        print(f"{label:<12} {count:>3}   {sg_sum:+6.2f}     {col}{avg:+.2f}{RESET}      {bar}")


# EOF — HEATMAP-TABLE-FRANK

