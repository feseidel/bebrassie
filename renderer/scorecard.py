#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: renderer/scorecard.py
Version: 3.1.6
Signatur: BEBRASSIE-SCORECARD-FINAL-FRANK
"""

from typing import Dict, Any, List
from util.colors import (
    BOLD, RESET, color_bool,
    BRIGHT_RED, BRIGHT_GREEN, BRIGHT_WHITE
)
from logic.sg_buckets import accumulate_sg
from util.netto_engine import calculate_netto_for_round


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
# BRIGHT-Farben für SG-Werte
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
# Ausrichtung ohne Farbe (rechtsbündig)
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
# Kategoriezeile (SG-Buckets)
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
def _compute_gir_and_scrambling(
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

    # ------------------------------------------------------------
    # DEBUG: Tee-Shots anzeigen (AKTIV)
    # ------------------------------------------------------------
    print("DEBUG: Tee-Shots (shotType='teeShot') ----------------------")
    for hn, shots in shots_by_hole.items():
        for s in shots:
            if s.get("shotType") == "teeShot":
                print(
                    f"Hole {hn}: shotTo={s.get('shotTo')}  "
                    f"dist={s.get('remainingDistance')}  raw={s}"
                )
    print("----------------------------------------------------------")
    print()


    stableford_per_hole = stableford["holes"]

    hole_numbers = sorted(shots_by_hole.keys())

    scorecard = [
        {"score": len(shots_by_hole[hn])}
        for hn in hole_numbers
    ]

    course_holes = [
        holes_by_no[hn]
        for hn in hole_numbers
    ]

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

    gir_per_hole_local, gir_hits_local, total_holes_local, scr_tuple = (
        _compute_gir_and_scrambling(holes_by_no, shots_by_hole, stableford_per_hole)
    )
    scrambling_made_local, scrambling_chances_local = scr_tuple

    fir_pct = (fir_hits / fir_possible * 100) if fir_possible else 0
    gir_pct = (gir_hits_local / total_holes_local * 100) if total_holes_local else 0
    scrambling_pct = (
        (scrambling_made_local / scrambling_chances_local * 100)
        if scrambling_chances_local else 0
    )

    # ------------------------------------------------------------
    # *** DEINE DREI ZEILEN + ERWEITERTE STAT-ZEILE ***
    # ------------------------------------------------------------
    print(f"Schläge: {total_shots}   ({over_par:+d})")
    print(f"Brutto: {total_gross}   Netto: {netto_sum}")

    print(
        f"FIR: {fir_pct:.0f}% ({fir_hits}/{fir_possible})   "
        f"GIR: {gir_pct:.0f}% ({gir_hits_local}/{total_holes_local})   "
        f"Scrambling: {scrambling_pct:.0f}% ({scrambling_made_local}/{total_holes_local})"
    )
    print()

    # ------------------------------------------------------------
    # SCORECARD – erweitert um Netto (UNVERÄNDERT)
    # ------------------------------------------------------------
    header = (
        f"{'Loch':>4} "
        f"{'Par':>3} "
        f"{'HCP':>3} "
        f"{'Sc':>3} "
        f"{'Br':>3} "
        f"{'NP':>3} "
        f"{'VG':>6} "
        f"{'NS':>3} "
        f"{'FIR':>3} "
        f"{'GIR':>3} "
        f"{'Scr':>3} "
        f"{'SG Tee':>10} "
        f"{'SG Long':>10} "
        f"{'SG Short':>10} "
        f"{'SG Putt':>10} "
        f"{'SG Total':>10}"
    )

    print(header)
    print("-" * len(header))

    gir_per_hole = gir_per_hole_local

    for hn in hole_numbers:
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

        gir_symbol = "✓" if gir_per_hole.get(hn, False) else "✗"
        gir_print = f"{gir_symbol:>3}".replace(gir_symbol, color_bool(gir_symbol))

        if gir_per_hole.get(hn, False):
            scr_symbol = "-"
        else:
            scr_symbol = "✓" if score <= par else "✗"

        scr_print = f"{scr_symbol:>3}".replace(scr_symbol, color_bool(scr_symbol))

        sg_h = sg_per_hole.get(
            hn,
            {"tee": 0.0, "long": 0.0, "short": 0.0, "putt": 0.0, "total": 0.0},
        )

        pt_br = stableford_per_hole.get(hn, {}).get("gross_points", 0)
        pt_net = netto_points[hn - 1]
        vg = vorgaben[hn - 1]
        ns = netto_scores[hn - 1]

        sg_tee = colorize_sg_bright(sg_h["tee"])
        sg_long = colorize_sg_bright(sg_h["long"])
        sg_short = colorize_sg_bright(sg_h["short"])
        sg_putt = colorize_sg_bright(sg_h["putt"])
        sg_total_h = colorize_sg_bright(sg_h["total"])

        print(
            f"{hn:>4} "
            f"{par:>3} "
            f"{hcp:>3} "
            f"{score:>3} "
            f"{pt_br:>3} "
            f"{pt_net:>3} "
            f"{format_vorgabe(vg):>6} "
            f"{ns:>3} "
            f"{fir_print} "
            f"{gir_print} "
            f"{scr_print} "
            f"{' ' * 5}{sg_tee:>10} "
            f"{' ' * 5}{sg_long:>10} "
            f"{' ' * 5}{sg_short:>10} "
            f"{' ' * 5}{sg_putt:>10} "
            f"{' ' * 5}{sg_total_h:>10}"
        )

    print()

    # ------------------------------------------------------------
    # SG-DETAILBLOCK (BeBrassie-Style) – Version 3.1.6
    # ------------------------------------------------------------
    print("╔" + "═" * 78 + "╗")
    print("║{:^78}║".format("SG – DETAILANALYSE"))
    print("╚" + "═" * 78 + "╝")
    print()

    sg_data = {}

    for hn, shots in shots_by_hole.items():
        for shot in shots:
            sg = shot.get("strokesGained", {}).get("MEN18", 0.0)

            st = shot.get("shotType", "").lower()
            lie = shot.get("shotFrom", "").lower()
            dist = shot.get("remainingDistance", 0.0)
            to = shot.get("shotTo", "").lower()

            # ------------------------------------------------------------
            # Hauptkategorie
            # ------------------------------------------------------------
            if st == "putt":
                main = "putt"
            elif st == "teeshot":
                main = "tee"
            elif dist <= 46:
                main = "short"
            else:
                main = "long"

            # ------------------------------------------------------------
            # Unterkategorie
            # ------------------------------------------------------------
            if main == "putt":
                if dist > 9.14: sub = "XXL >9,14"
                elif dist > 4.57: sub = "XL 4,57-9,14"
                elif dist > 2.44: sub = "L 2,44-4,57"
                elif dist > 1.52: sub = "M 1,52-2,44"
                elif dist > 0.61: sub = "S 0,61-1,52"
                else: sub = "XS 0-0,61"

            elif main == "short":
                if dist > 37: sub = "37-46"
                elif dist > 27: sub = "27-37"
                elif dist > 18: sub = "18-27"
                elif dist > 9:  sub = "9-18"
                else: sub = "0-9"

            elif main == "tee":
                if to == "fairway":
                    sub = "Fairway"
                elif to == "bunker":
                    sub = "Bunker"
                elif to == "rough":
                    sub = "Rough"
                elif to == "roughout":
                    sub = "Lost / Out"
                else:
                    sub = "Other"

            else:  # long game
                if dist > 229: sub = "229+"
                elif dist > 192: sub = "192-229"
                elif dist > 155: sub = "155-192"
                elif dist > 119: sub = "119-155"
                elif dist > 82:  sub = "82-119"
                else: sub = "46-82"

            sg_data.setdefault(main, {})
            sg_data[main].setdefault(sub, {"count": 0, "sum": 0.0})
            sg_data[main][sub]["count"] += 1
            sg_data[main][sub]["sum"] += sg

    # ------------------------------------------------------------
    # Sortierreihenfolgen
    # ------------------------------------------------------------
    order = [
        ("tee",   "VOM TEE",   ["Fairway", "Rough", "Bunker", "Lost / Out", "Other"]),
        ("long",  "LONG GAME", ["229+", "192-229", "155-192", "119-155", "82-119", "46-82"]),
        ("short", "SHORT GAME", ["37-46", "27-37", "18-27", "9-18", "0-9"]),
        ("putt",  "PUTTING", ["XXL >9,14", "XL 4,57-9,14", "L 2,44-4,57", "M 1,52-2,44", "S 0,61-1,52", "XS 0-0,61"]),
    ]

    print(f"{'Kategorie':27} | {'Anz':>4} | {'SG Summe':>9} | {'SG/Schlag':>9}")
    print("-" * 78)

    for key, title, suborder in order:
        if key not in sg_data:
            continue

        total_count = sum(v["count"] for v in sg_data[key].values())
        total_sum = sum(v["sum"] for v in sg_data[key].values())
        total_avg = total_sum / total_count if total_count else 0.0

        print(
            f"{title:<27} | "
            f"{total_count:4d} | "
            f"{total_sum:+9.2f} | "
            f"{total_avg:+9.2f}"
        )

        for subcat in suborder:
            if subcat not in sg_data[key]:
                continue

            stats = sg_data[key][subcat]
            c = stats["count"]
            s = stats["sum"]
            a = s / c if c else 0.0

            print(
                f"  {subcat:<25} | "
                f"{c:4d} | "
                f"{s:+9.2f} | "
                f"{a:+9.2f}"
            )

    print()


# EOF — renderer/scorecard.py — BEBRASSIE-SCORECARD-FINAL-FRANK

