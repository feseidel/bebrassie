#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: renderer/scorecard_core.py
Version: 3.1.8-split-final-bebrassie-header-v3
Signatur: BEBRASSIE-SCORECARD-CORE
"""

from typing import Dict, Any, List

from util.colors import (
    BOLD, RESET, color_bool,
    BRIGHT_RED, BRIGHT_GREEN, BRIGHT_WHITE
)

from util.netto_engine import calculate_netto_for_round

from renderer.sg_utils import (
    format_vorgabe,
    colorize_sg_bright,
    compute_gir_and_scrambling
)

from renderer.sg_detail import render_sg_detailblock


# ------------------------------------------------------------
# Hilfsfunktionen für saubere Spalten (ohne Regex, ohne wcwidth)
# ------------------------------------------------------------

_COLOR_CODES = [BOLD, RESET, BRIGHT_RED, BRIGHT_GREEN, BRIGHT_WHITE]

def strip_ansi(s: str) -> str:
    if not isinstance(s, str):
        s = str(s)
    for code in _COLOR_CODES:
        if code:
            s = s.replace(code, "")
    return s

def pad(s: str, width: int) -> str:
    raw = strip_ansi(s)
    return s + " " * max(0, width - len(raw))


# ------------------------------------------------------------
# SG‑Shot‑Zählung nach BeBrassie‑Modell
# ------------------------------------------------------------
def count_sg_shots_bebrassie(shots: List[Dict[str, Any]]) -> Dict[str, int]:
    c = {"tee": 0, "long": 0, "short": 0, "putt": 0}

    for s in shots:
        shot_from = (s.get("shotFrom") or "").lower()
        dist = s.get("remainingDistance") or 9999

        if shot_from == "tee":
            c["tee"] += 1
        elif shot_from == "green":
            c["putt"] += 1
        elif dist <= 46:
            c["short"] += 1
        else:
            c["long"] += 1

    return c


# ------------------------------------------------------------
# SG‑Formatierung: +X.XX (ANZ/MW)
# ------------------------------------------------------------
def format_sg_display(value: float, count: int) -> str:
    if count == 0:
        return ""

    avg = value / count

    colored_value = colorize_sg_bright(value)
    colored_avg = colorize_sg_bright(avg)

    return f"{colored_value} ({count}/{colored_avg})"



# ------------------------------------------------------------
# Hauptfunktion
# ------------------------------------------------------------
def render_scorecard(
    played_round: Dict[str, Any],
    holes_by_no: Dict[int, Dict[str, Any]],
    shots_by_hole: Dict[int, List[Dict[str, Any]]],
    sg_per_hole: Dict[int, Dict[str, float]],
    fir_per_hole: Dict[int, str],
    gir_per_hole: Dict[int, bool],
    stableford: Dict[str, Any],
    sg_sums: Dict[str, float],
    sg_total_round_men18: float,
    fir_hits: int,
    fir_possible: int,
    gir_hits: int,
    total_holes: int,
    scrambling_made: int,
    scrambling_chances: int,
) -> None:

    stableford_per_hole = stableford["holes"]
    hole_numbers = sorted(shots_by_hole.keys())

    scorecard = [{"score": len(shots_by_hole[hn])} for hn in hole_numbers]
    course_holes = [holes_by_no[hn] for hn in hole_numbers]

    netto_result = calculate_netto_for_round({
        "played_round": played_round,
        "course_holes": course_holes,
        "scorecard": scorecard
    })

    vorgaben = netto_result["vorgaben"]
    netto_scores = netto_result["netto_scores"]
    netto_points = netto_result["netto"]
    netto_sum = netto_result["netto_sum"]

    total_gross = stableford["total_gross"]
    total_shots = played_round.get("totalShots", 0)

    # Par-Summe
    par_sum = 0
    for hn, hole in holes_by_no.items():
        if hn not in shots_by_hole:
            continue
        par = (
            hole.get("parMen")
            or hole.get("parWomen")
            or hole.get("par")
            or hole.get("parValue")
            or 0
        ) or 0
        par_sum += par

    over_par = total_shots - par_sum

    # GIR & Scrambling
    gir_local, gir_hits_local, total_holes_local, scr_tuple = compute_gir_and_scrambling(
        holes_by_no, shots_by_hole, stableford_per_hole
    )
    scrambling_made_local, scrambling_chances_local = scr_tuple

    fir_pct = (fir_hits / fir_possible * 100) if fir_possible else 0
    gir_pct = (gir_hits_local / total_holes_local * 100) if total_holes_local else 0
    scrambling_pct = (
        (scrambling_made_local / scrambling_chances_local * 100)
        if scrambling_chances_local else 0
    )

#    print(f"Schläge: {total_shots}   ({over_par:+d})")
    # --------------------------------------------------------
    # NETTO-SCHLÄGE GESAMT (Summe der NS-Spalte)
    # --------------------------------------------------------
    netto_total_strokes = sum(netto_scores)  # Summe der Netto-Schläge pro Loch
    netto_par_sum = par_sum                  # Par-Summe bleibt gleich
    netto_over_par = netto_total_strokes - netto_par_sum

    print(
        f"Schläge: {total_shots}   ({over_par:+d})   "
        f"Netto-Schläge: {netto_total_strokes}   ({netto_over_par:+d})"
    )


    print(f"Brutto: {total_gross}   Netto: {netto_sum}")
    print(
        f"FIR: {fir_pct:.0f}% ({fir_hits}/{fir_possible})   "
        f"GIR: {gir_pct:.0f}% ({gir_hits_local}/{total_holes_local})   "
        f"Scrambling: {scrambling_pct:.0f}% ({scrambling_made_local}/{total_holes_local})"
    )

    # ------------------------------------------------------------
    # SCORE-VERTEILUNG (A+B+C+D)
    # ------------------------------------------------------------
    cat_order = ["Eagle", "Birdie", "Par", "Bogey", "Doppelbogey", "Triplebogey", "+"]
    cat_stats = {k: {"count": 0, "sg_sum": 0.0} for k in cat_order}

    for hn in hole_numbers:
        hole = holes_by_no[hn]
        par = (
            hole.get("parMen")
            or hole.get("parWomen")
            or hole.get("par")
            or hole.get("parValue")
            or 0
        ) or 0

        score = len(shots_by_hole.get(hn, []))
        diff = score - par

        if diff <= -2:
            cat = "Eagle"
        elif diff == -1:
            cat = "Birdie"
        elif diff == 0:
            cat = "Par"
        elif diff == 1:
            cat = "Bogey"
        elif diff == 2:
            cat = "Doppelbogey"
        elif diff == 3:
            cat = "Triplebogey"
        else:
            cat = "+"

        sg_h = sg_per_hole.get(
            hn,
            {"tee": 0.0, "long": 0.0, "short": 0.0, "putt": 0.0, "total": 0.0},
        )
        cat_stats[cat]["count"] += 1
        cat_stats[cat]["sg_sum"] += sg_h["total"]

    total_holes_played = sum(v["count"] for v in cat_stats.values()) or 1
    max_count = max(v["count"] for v in cat_stats.values()) or 1

    print()
    print("Score-Verteilung (Anzahl / % / ASCII-Bar / SG ges / SG Ø):")

    for name in cat_order:
        c = cat_stats[name]["count"]
        sg_sum = cat_stats[name]["sg_sum"]
        pct = c / total_holes_played * 100
        avg_sg = sg_sum / c if c else 0.0

        if avg_sg > 0.01:
            bar_char = "+"
        elif avg_sg < -0.01:
            bar_char = "-"
        else:
            bar_char = "="

        bar_len = int(c / max_count * 30)
        bar = bar_char * bar_len

        print(
            f"{name:<13}: {c:2d} ({pct:5.1f}%) {bar:<30}  "
            f"SG {sg_sum:+5.2f}  Ø {avg_sg:+5.2f}"
        )

    print()

    # ------------------------------------------------------------
    # HEADER — perfekt zu SG‑Spalten (+2 Leerzeichen)
    # ------------------------------------------------------------
    header = (
        f"{'Loch':>4} {'Par':>3} {'HCP':>3} {'Sc':>3} {'Br':>3} {'NP':>3} "
        f"{'VG':>6} {'NS':>3} {'FIR':>3} {'GIR':>3} {'Scr':>3} "
        f"{'SG Tee':>16}  {'SG Long':>16}  {'SG Short':>16}  "
        f"{'SG Putt':>16}  {'SG Total':>16}"
    )

    print(header)
    print("-" * (len(header) + 4))

    # ------------------------------------------------------------
    # Scorecard‑Zeilen
    # ------------------------------------------------------------
    for idx, hn in enumerate(hole_numbers):

        hole = holes_by_no[hn]
        par = (
            hole.get("parMen")
            or hole.get("parWomen")
            or hole.get("par")
            or hole.get("parValue")
            or 0
        ) or 0

        hcp = (
            hole.get("hcp")
            or hole.get("handicap")
            or hole.get("strokeIndex")
            or hole.get("handicapMan")
            or hole.get("handicapWoman")
            or 0
        )

        score = len(shots_by_hole.get(hn, []))

        fir_raw = fir_per_hole.get(hn, "-")
        fir_symbol = "✓" if fir_raw is True else ("✗" if fir_raw is False else "-")
        fir_print = f"{fir_symbol:>3}".replace(fir_symbol, color_bool(fir_symbol))

        gir_symbol = "✓" if gir_local.get(hn, False) else "✗"
        gir_print = f"{gir_symbol:>3}".replace(gir_symbol, color_bool(gir_symbol))

        if gir_local.get(hn, False):
            scr_symbol = "-"
        else:
            scr_symbol = "✓" if score <= par else "✗"

        scr_print = f"{scr_symbol:>3}".replace(scr_symbol, color_bool(scr_symbol))

        sg_h = sg_per_hole.get(
            hn,
            {"tee": 0.0, "long": 0.0, "short": 0.0, "putt": 0.0, "total": 0.0},
        )

        pt_br = stableford_per_hole.get(hn, {}).get("gross_points", 0)

        pt_net = netto_points[idx]
        vg = vorgaben[idx]
        ns = netto_scores[idx]

        counts = count_sg_shots_bebrassie(shots_by_hole[hn])

        sg_tee_raw = format_sg_display(sg_h["tee"], counts["tee"])
        sg_long_raw = format_sg_display(sg_h["long"], counts["long"])
        sg_short_raw = format_sg_display(sg_h["short"], counts["short"])
        sg_putt_raw = format_sg_display(sg_h["putt"], counts["putt"])
        sg_total_raw = format_sg_display(
            sg_h["total"],
            counts["tee"] + counts["long"] + counts["short"] + counts["putt"]
        )

        sg_tee = " " * 5 + pad(sg_tee_raw, 16) + "  "
        sg_long = pad(sg_long_raw, 16) + "  "
        sg_short = pad(sg_short_raw, 16) + "  "
        sg_putt = pad(sg_putt_raw, 16) + "  "
        sg_total_h = pad(sg_total_raw, 16)

        print(
            f"{hn:>4} {par:>3} {hcp:>3} {score:>3} {pt_br:>3} {pt_net:>3} "
            f"{format_vorgabe(vg):>6} {ns:>3} "
            f"{fir_print} {gir_print} {scr_print} "
            f"{sg_tee}{sg_long}{sg_short}{sg_putt}{sg_total_h}"
        )

    print()



    render_sg_detailblock(shots_by_hole)


# EOF — renderer/scorecard_core.py — BEBRASSIE-SCORECARD-CORE

