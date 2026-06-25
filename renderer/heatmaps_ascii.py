#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ASCII Heatmaps – kompakte farbige Darstellung
Version: 1.0
Signatur: HEATMAP-ASCII-FRANK
"""

from util.colors import RESET
from renderer.heatmap_utils import color_sg, make_bar


def render_tee_heatmap_ascii(tee_stats):
    print("TEE-SHOT HEATMAP (SG/Schlag)\n")

    rows = [
        ("L-Rough", tee_stats.get("l_rough", 0.0)),
        ("R-Rough", tee_stats.get("r_rough", 0.0)),
        ("L-Bunker", tee_stats.get("l_bunker", 0.0)),
        ("R-Bunker", tee_stats.get("r_bunker", 0.0)),
    ]

    print("                FAIRWAY")
    print("   L-Rough    |    R-Rough")
    print("   L-Bunker   |    R-Bunker\n")

    for label, value in rows:
        col = color_sg(value)
        print(f"{label:<12} {col}{value:+.2f}{RESET}")


def render_approach_heatmap_ascii(data):
    print("APPROACH HEATMAP (SG/Schlag)\n")
    for label, count, sg_sum, avg in data:
        col = color_sg(avg)
        bar = make_bar(avg)
        print(f"{label:<12} {col}{avg:+.2f}{RESET}   {bar}")


def render_short_heatmap_ascii(data):
    print("SHORT GAME HEATMAP (SG/Schlag)\n")
    for label, count, sg_sum, avg in data:
        col = color_sg(avg)
        bar = make_bar(avg)
        print(f"{label:<12} {col}{avg:+.2f}{RESET}   {bar}")


def render_putt_heatmap_ascii(data):
    print("PUTT HEATMAP (SG/Schlag)\n")
    for label, count, sg_sum, avg in data:
        col = color_sg(avg)
        bar = make_bar(avg)
        print(f"{label:<12} {col}{avg:+.2f}{RESET}   {bar}")


# EOF — HEATMAP-ASCII-FRANK

