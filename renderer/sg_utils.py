#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: renderer/sg_utils.py
Version: 3.1.7-split
Signatur: BEBRASSIE-SG-UTILS
"""

from typing import Dict, Any, List

from util.colors import (
    BOLD, RESET, color_bool,
    BRIGHT_RED, BRIGHT_GREEN, BRIGHT_WHITE
)


# ------------------------------------------------------------
# Vorgabe-Striche
# ------------------------------------------------------------
def format_vorgabe(vg: int) -> str:
    if vg <= 0:
        return "-"
    if vg == 1:
        return "/"
    if vg == 2:
        return "//"
    if vg == 3:
        return "///"
    return "////"


# ------------------------------------------------------------
# SG-Farbwerte (für Scorecard, nicht für Detailblock)
# ------------------------------------------------------------
def colorize_sg_bright(val: float) -> str:
    if val > 0:
        return f"{BRIGHT_GREEN}{val:+.2f}{RESET}"
    elif val < 0:
        return f"{BRIGHT_RED}{val:+.2f}{RESET}"
    return f"{BRIGHT_WHITE}{val:+.2f}{RESET}"


def colorize_sg_ps_bright(total: float, count: int) -> str:
    if count == 0:
        return ""
    v = total / count
    return colorize_sg_bright(v)


# ------------------------------------------------------------
# Ausrichtung ohne Farbe
# ------------------------------------------------------------
def format_sg_value_plain(val: float, width: int) -> str:
    raw = f"{val:+.2f}"
    return raw.rjust(width)


def format_sg_per_shot_plain(total: float, count: int, width: int) -> str:
    if count == 0:
        return " " * width
    v = total / count
    raw = f"{v:+.2f}"
    return raw.rjust(width)


# ------------------------------------------------------------
# Kategoriezeile (für SG-Buckets)
# ------------------------------------------------------------
def format_bucket_line(name: str, count: int, val: float) -> str:
    NAME_WIDTH = 26
    SG_WIDTH = 10
    SGPS_WIDTH = 10

    if count == 0:
        return (
            f"{name:<{NAME_WIDTH}}"
            f"{'-':>2}   "
            f"{'':>{SG_WIDTH}} "
            f"{'':>{SGPS_WIDTH}}"
        )

    sg_plain = format_sg_value_plain(val, SG_WIDTH)
    sgps_plain = format_sg_per_shot_plain(val, count, SGPS_WIDTH)

    sg_col = colorize_sg_bright(val)
    sgps_col = colorize_sg_ps_bright(val, count)

    sg = sg_plain.replace(f"{val:+.2f}", sg_col)
    sgps = sgps_plain.replace(f"{(val/count):+.2f}", sgps_col)

    return (
        f"{name:<{NAME_WIDTH}}"
        f"{count:>2}   "
        f"{sg} "
        f"{sgps}"
    )


# ------------------------------------------------------------
# SG-Headerzeile
# ------------------------------------------------------------
def format_sg_header(title: str, count: int, total: float) -> str:
    NAME_WIDTH = 26
    SG_WIDTH = 10
    SGPS_WIDTH = 10

    sg_plain = format_sg_value_plain(total, SG_WIDTH)
    sgps_plain = format_sg_per_shot_plain(total, count, SGPS_WIDTH)

    sg_col = colorize_sg_bright(total)
    sgps_col = colorize_sg_ps_bright(total, count)

    sg = sg_plain.replace(f"{total:+.2f}", sg_col)
    sgps = sgps_plain.replace(f"{(total/count):+.2f}", sgps_col) if count > 0 else sgps_plain

    return (
        f"{BOLD}{BRIGHT_WHITE}"
        f"{title:<{NAME_WIDTH}}"
        f"{count:>2}   "
        f"{sg} "
        f"{sgps}"
        f"{RESET}"
    )


# ------------------------------------------------------------
# GIR & Scrambling
# ------------------------------------------------------------
def compute_gir_and_scrambling(
    holes_by_no: Dict[int, Dict[str, Any]],
    shots_by_hole: Dict[int, List[Dict[str, Any]]],
    stableford_per_hole: Dict[int, Dict[str, Any]],
):
    gir_per_hole: Dict[int, bool] = {}
    gir_hits = 0
    total_holes = 0
    scrambling_made = 0
    scrambling_chances = 0

    for hn in sorted(shots_by_hole.keys()):
        shots = sorted(shots_by_hole[hn], key=lambda s: s.get("number", 0))
        hole = holes_by_no.get(hn, {})
        par = (
            hole.get("parMen")
            or hole.get("parWomen")
            or hole.get("par")
            or hole.get("parValue")
            or 0
        ) or 0

        total_holes += 1
        required_shot = max(1, par - 2)

        gir = False
        for idx, shot in enumerate(shots, start=1):
            if idx == required_shot and shot.get("shotTo") == "green":
                gir = True
                break

        gir_per_hole[hn] = gir
        if gir:
            gir_hits += 1

        score = len(shots)
        if not gir:
            scrambling_chances += 1
            if score <= par:
                scrambling_made += 1

    return gir_per_hole, gir_hits, total_holes, (scrambling_made, scrambling_chances)


# EOF — renderer/sg_utils.py — BEBRASSIE-SG-UTILS

