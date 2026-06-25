#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: renderer/sg_detail.py
Version: 3.1.15
Signatur: BEBRASSIE-SG-DETAIL
"""

from typing import Dict, Any, List

from util.colors import (
    BOLD, RESET,
    BRIGHT_RED, BRIGHT_GREEN, BRIGHT_WHITE
)


def colorize_plain(val: float) -> str:
    if val > 0:
        return f"{BRIGHT_GREEN}{val:+.2f}{RESET}"
    elif val < 0:
        return f"{BRIGHT_RED}{val:+.2f}{RESET}"
    return f"{BRIGHT_WHITE}{val:+.2f}{RESET}"


def format_plain(val: float, width: int) -> str:
    return f"{val:+.2f}".rjust(width)


def format_avg_plain(total: float, count: int, width: int) -> str:
    if count == 0:
        return " " * width
    return f"{(total / count):+.2f}".rjust(width)


def render_sg_detailblock(shots_by_hole: Dict[int, List[Dict[str, Any]]]) -> None:

    print("╔" + "═" * 78 + "╗")
    print("║{:^78}║".format("SG – DETAILANALYSE"))
    print("╚" + "═" * 78 + "╝")
    print()

    sg_data = {}

    # ------------------------------------------------------------
    # SG-Daten sammeln
    # ------------------------------------------------------------
    for hn, shots in shots_by_hole.items():
        for shot in shots:
            sg = shot.get("strokesGained", {}).get("MEN18", 0.0)

            st = shot.get("shotType", "").lower()
            dist = shot.get("remainingDistance", 0.0)
            to = shot.get("shotTo", "").lower()
            xdev = shot.get("deviation", {}).get("xDeviation", 0.0)

            # PENALTY als eigene Kategorie (ohne Unterkategorie)
            if st == "penalty":
                main = "penalty"
                sub = None

            else:
                # Hauptkategorie
                if st == "putt":
                    main = "putt"
                elif st == "teeshot":
                    main = "tee"
                elif dist <= 46:
                    main = "short"
                else:
                    main = "long"

                # Unterkategorie
                if main == "putt":
                    if dist > 9.14: sub = "XXL >9,14 m"
                    elif dist > 4.57: sub = "XL  4,57–9,14 m"
                    elif dist > 2.44: sub = "L   2,44–4,57 m"
                    elif dist > 1.52: sub = "M   1,52–2,44 m"
                    elif dist > 0.61: sub = "S   0,61–1,52 m"
                    else: sub = "XS  0–0,61 m"

                elif main == "short":
                    if dist > 37: sub = "37–46 m"
                    elif dist > 27: sub = "27–37 m"
                    elif dist > 18: sub = "18–27 m"
                    elif dist > 9:  sub = "9–18 m"
                    else: sub = "0–9 m"

                elif main == "tee":
                    if xdev < -5:
                        side = "links"
                    elif xdev > 5:
                        side = "rechts"
                    else:
                        side = ""

                    if to == "fairway":
                        sub = f"Fairway {side}".strip()
                    elif to == "rough":
                        sub = f"Rough {side}".strip()
                    elif to == "bunker":
                        sub = f"Bunker {side}".strip()
                    elif to == "roughout":
                        sub = f"Lost {side}".strip()
                    else:
                        continue  # kein OTHER mehr

                else:  # long game
                    if dist > 229: sub = "229+ m"
                    elif dist > 192: sub = "192–229 m"
                    elif dist > 155: sub = "155–192 m"
                    elif dist > 119: sub = "119–155 m"
                    elif dist > 82:  sub = "82–119 m"
                    else: sub = "46–82 m"

            sg_data.setdefault(main, {})

            if sub is None:
                sg_data[main].setdefault("_penalty", {"count": 0, "sum": 0.0})
                sg_data[main]["_penalty"]["count"] += 1
                sg_data[main]["_penalty"]["sum"] += sg
            else:
                sg_data[main].setdefault(sub, {"count": 0, "sum": 0.0})
                sg_data[main][sub]["count"] += 1
                sg_data[main][sub]["sum"] += sg

    # ------------------------------------------------------------
    # Sortierreihenfolgen
    # ------------------------------------------------------------
    order = [
        ("tee",   "VOM TEE", [
            "Fairway links", "Fairway", "Fairway rechts",
            "Rough links", "Rough", "Rough rechts",
            "Bunker links", "Bunker", "Bunker rechts",
            "Lost links", "Lost", "Lost rechts"
        ]),
        ("long",  "LONG GAME",  ["229+ m", "192–229 m", "155–192 m", "119–155 m", "82–119 m", "46–82 m"]),
        ("short", "SHORT GAME", ["37–46 m", "27–37 m", "18–27 m", "9–18 m", "0–9 m"]),
        ("putt",  "PUTTING",    [
            "XXL >9,14 m", "XL  4,57–9,14 m", "L   2,44–4,57 m",
            "M   1,52–2,44 m", "S   0,61–1,52 m", "XS  0–0,61 m"
        ]),
        ("penalty", "PENALTY", ["_penalty"]),
    ]

    print(f"{'Kategorie':27} | {'Anz':>4} | {'SG Summe':>9} | {'SG/Schlag':>9}")
    print("-" * 78)

    # ------------------------------------------------------------
    # Ausgabe
    # ------------------------------------------------------------
    for key, title, suborder in order:

        total_count = sum(sg_data.get(key, {}).get(sub, {"count": 0})["count"] for sub in suborder)
        total_sum = sum(sg_data.get(key, {}).get(sub, {"sum": 0.0})["sum"] for sub in suborder)

        # Penalty → Summe & Mittelwert ausblenden
        if key == "penalty":
            sum_col = " " * 9
            avg_col = " " * 9
        else:
            sum_plain = format_plain(total_sum, 9) if total_count else " " * 9
            avg_plain = format_avg_plain(total_sum, total_count, 9)

            if total_count:
                sum_col = sum_plain.replace(f"{total_sum:+.2f}", colorize_plain(total_sum))
                avg_col = avg_plain.replace(f"{(total_sum/total_count):+.2f}", colorize_plain(total_sum/total_count))
            else:
                sum_col = sum_plain
                avg_col = avg_plain

        # ⭐ SG-Summe farbig UND hell/fett highlighten (ohne Farbe zu verlieren)
        if total_count and key != "penalty":
            sum_highlight = f"{BOLD}{BRIGHT_WHITE}{sum_col}{RESET}"
        else:
            sum_highlight = sum_col

        # ⭐ Kategorie + Anzahl highlighten
        print(
            f"{BOLD}{BRIGHT_WHITE}{title:<27}{RESET} | "
            f"{BOLD}{BRIGHT_WHITE}{(str(total_count) if total_count else ' '):>4}{RESET} | "
            f"{sum_highlight} | "
            f"{avg_col}"
        )

        # Unterkategorien (außer Penalty)
        if key != "penalty":
            for subcat in suborder:
                stats = sg_data.get(key, {}).get(subcat, {"count": 0, "sum": 0.0})
                c = stats["count"]
                s = stats["sum"]

                if c == 0:
                    print(f"  {subcat:<25} | {' ':>4} | {'':>9} | {'':>9}")
                else:
                    s_plain = format_plain(s, 9)
                    a_plain = format_avg_plain(s, c, 9)

                    s_col = s_plain.replace(f"{s:+.2f}", colorize_plain(s))
                    a_col = a_plain.replace(f"{(s/c):+.2f}", colorize_plain(s/c))

                    print(
                        f"  {subcat:<25} | "
                        f"{c:4d} | "
                        f"{s_col} | "
                        f"{a_col}"
                    )

        print()

# EOF — renderer/sg_detail.py — BEBRASSIE-SG-DETAIL


