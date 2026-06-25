#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: renderer/shots.py
Version: 4.2.5
Signatur: BEBRASSIE-SHOTS-PREMIUM-FRANK
"""

from typing import Dict, Any, List

# Farben
RESET = "\033[0m"
BOLD = "\033[1m"

BLUE = "\033[94m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
ORANGE = "\033[38;5;208m"
RED = "\033[91m"
CYAN = "\033[96m"
WHITE = "\033[97m"

# Club-Kürzel (logische Typen, nicht direkt angezeigt)
CLUB_SHORT = {
    "driver": "DR",
    "wood":   "W",
    "hybrid": "H",
    "iron":   "I",
    "wedge":  "WG",
    "putter": "PT",
}

# Farben pro Schlägertyp
CLUB_COLOR = {
    "driver": YELLOW,
    "wood":   ORANGE,
    "hybrid": CYAN,
    "iron":   GREEN,
    "wedge":  BLUE,
    "putter": WHITE,
}

# ANSI entfernen – vi-sicher
def _strip_ansi(s: str) -> str:
    codes = [
        "\033[0m", BOLD, BLUE, GREEN, YELLOW, ORANGE, RED, CYAN, WHITE
    ]
    for c in codes:
        s = s.replace(c, "")
    return s

def _pad_visible(s: str, width: int) -> str:
    visible = _strip_ansi(s)
    if len(visible) > width:
        cut = visible[:width]
        return s.replace(visible, cut)
    return s + (" " * (width - len(visible)))

# Lie-Farben
def _color_lie(lie: str) -> str:
    l = lie.lower()
    if l == "tee":
        return BLUE + lie + RESET
    if l == "fairway":
        return GREEN + lie + RESET
    if l == "rough":
        return YELLOW + lie + RESET
    if l == "roughout":
        return ORANGE + lie + RESET
    if l == "bunker":
        return RED + lie + RESET
    if l == "green":
        return GREEN + lie + RESET
    if l == "fringe":
        return CYAN + lie + RESET
    if l == "hole":
        return WHITE + lie + RESET
    return lie

# Schlagtyp-Farben
def _color_shot_type(st: str) -> str:
    s = st.lower()
    if s == "teeshot":
        return BLUE + st + RESET
    if s == "transport":
        return CYAN + st + RESET
    if s in ("shottogreen", "layup"):
        return GREEN + st + RESET
    if s in ("chip", "pitch"):
        return YELLOW + st + RESET
    if s == "bunkershot":
        return ORANGE + st + RESET
    if s == "putt":
        return WHITE + st + RESET
    if s == "penalty":
        return RED + st + RESET
    return st

def _format_elevation(elev) -> str:
    # None oder nicht-numerisch → 0.0 m
    if elev is None:
        return "0.0 m"

    try:
        elev = float(elev)
    except:
        return "0.0 m"

    if elev > 0:
        return f"{abs(elev):.1f} m ↑"
    if elev < 0:
        return f"{abs(elev):.1f} m ↓"
    return "0.0 m"

def _color_sg(value: float) -> str:
    if value > 0:
        return f"{GREEN}{value:+.2f}{RESET}"
    if value < 0:
        return f"{RED}{value:+.2f}{RESET}"
    return f"{WHITE}{value:+.2f}{RESET}"


# ------------------------------------------------------------
# SCHLÄGERERKENNUNG
# ------------------------------------------------------------

def _detect_club_type(club_name: str) -> str:
    """
    Erkennung ALLER Schlägerarten basierend auf club_full.
    Unterstützt:
    - PW, GW, SW, LW, AW
    - Loft-Wedges: 48°, 50°, 52°, 54°, 56°, 58°, 60°
    - Driver, Woods, Hybrids, Irons, Putter
    """
    s = (club_name or "").upper().strip()

    # Loft-Wedges (z.B. "50° (Titleist SM 11)")
    if s[:2].isdigit() and "°" in s:
        return "wedge"

    # Klassische Wedge-Kürzel
    if s.startswith(("PW", "GW", "SW", "LW", "AW")):
        return "wedge"

    # Driver
    if s.startswith("D") or "DRIVER" in s:
        return "driver"

    # Woods
    if s.startswith("W") or "WOOD" in s:
        return "wood"

    # Hybrids
    if s.startswith("H") or "HYBRID" in s:
        return "hybrid"

    # Putter
    if s.startswith("PT") or "PUTTER" in s:
        return "putter"

    # Eisen
    if s.startswith("I") or "IRON" in s:
        return "iron"

    return "iron"


def _normalize_club_prefix(club_full: str) -> str:
    """
    Erstes Token (Kürzel) extrahieren und normieren:
    - D1 → DR
    - Putter → PT
    - sonst: Token beibehalten
    - alles auf 3 Zeichen gepadded
    """
    if not club_full:
        return ""

    parts = club_full.split(" ", 1)
    prefix = parts[0]
    rest = parts[1] if len(parts) > 1 else ""

    up = prefix.upper()

    # D1 → DR
    if up.startswith("D"):
        code = "DR"
    # Putter → PT
    elif up.startswith("PUTTER"):
        code = "PT"
    else:
        code = prefix

    code3 = f"{code:<3}"  # auf 3 Zeichen auffüllen

    if rest:
        return f"{code3} {rest}"
    return code3


# ------------------------------------------------------------
# SCHLÄGERDARSTELLUNG
# ------------------------------------------------------------

def _format_club_display(club_full: str, shot_type: str) -> str:
    if shot_type == "penalty" or club_full == "Unbekannt":
        return "-"

    ctype = _detect_club_type(club_full)
    color = CLUB_COLOR.get(ctype, WHITE)

    display = _normalize_club_prefix(club_full)

    return f"{color}{display}{RESET}"


# =====================================================================
# RENDER SHOTS
# =====================================================================

def render_shots(
    played_round: Dict[str, Any],
    holes_by_no: Dict[int, Dict[str, Any]],
    shots_by_hole: Dict[int, List[Dict[str, Any]]],
    sg_map: Dict[str, Any],
    club_map: Dict[str, str],
    expected_map: Dict[str, Any],
) -> None:

    header = (
        f"{'Loch':>4} | "
        f"{'Nr':>3} | "
        f"{'Schlagtyp':13} | "
        f"{'Schläger':27} | "
        f"{'Von ⇒ Nach':21} | "
        f"{'PinDist':8} | "
        f"{'Länge':8} | "
        f"{'Höhe':7} | "
        f"{'SG':6}"
    )
    separator = "-" * len(_strip_ansi(header))

    print(header)
    print(separator)

    all_drives: List[str] = []

    for hn in sorted(shots_by_hole.keys()):
        for idx, shot in enumerate(
            sorted(shots_by_hole[hn], key=lambda s: s.get("number", 0)),
            start=1
        ):
            if idx == 1:
                loch_display = f"{BOLD}{WHITE}{hn:>4}{RESET}"
            else:
                loch_display = "    "

            nr_display = f"{idx:>3}"

            shot_type = shot.get("shotType", "")
            shot_type_fixed = _pad_visible(_color_shot_type(shot_type), 13)

            shot_from = shot.get("shotFrom", "")
            shot_to = shot.get("shotTo", "")
            from_fixed = _pad_visible(_color_lie(shot_from), 10)
            von_nach_fixed = _pad_visible(
                f"{from_fixed} ⇒ {_color_lie(shot_to)}", 21
            )

            length = shot.get("calculatedDistance", 0.0)
            pin = shot.get("remainingDistance", 0.0)
            elev_fmt = _format_elevation(shot.get("elevation", 0.0))

            sg_fmt = _color_sg(shot.get("strokesGained", {}).get("MEN18", 0.0))

            club_id = str(shot.get("club"))
            club_full = club_map.get(club_id, "Unbekannt")
            club_fixed = _pad_visible(
                _format_club_display(club_full, shot_type), 27
            )

            line = (
                f"{loch_display} | "
                f"{nr_display} | "
                f"{shot_type_fixed} | "
                f"{club_fixed} | "
                f"{von_nach_fixed} | "
                f"{pin:6.1f} m | "
                f"{length:6.1f} m | "
                f"{elev_fmt:7} | "
                f"{sg_fmt}"
            )

            print(line)

            if shot_type.lower() == "teeshot" and _detect_club_type(club_full) == "driver":
                all_drives.append(line)

        print()

    # ---------------------------------------------------------
    # DRIVES – DETAILS
    # ---------------------------------------------------------

    if all_drives:
        print("╔" + "═" * 78 + "╗")
        print("║{:^78}║".format("DRIVES – DETAILS"))
        print("╚" + "═" * 78 + "╝")
        print()
        print(header)
        print(separator)
        for drive in all_drives:
            print(drive)
        print()

    # ---------------------------------------------------------
    # SCHLÄGER PERFORMANCE – kompakt
    # ---------------------------------------------------------

    sg_by_club: Dict[str, Dict[str, Any]] = {}

    for hn, hole_shots in shots_by_hole.items():
        for shot in hole_shots:
            if shot.get("shotType", "").lower() == "penalty":
                continue

            club_id = str(shot.get("club"))
            club_full = club_map.get(club_id, "Unbekannt")
            if club_full == "Unbekannt":
                continue

            sg_val = shot.get("strokesGained", {}).get("MEN18", 0.0)

            if club_full not in sg_by_club:
                sg_by_club[club_full] = {
                    "count": 0,
                    "sum": 0.0,
                    "values": [],
                }

            sg_by_club[club_full]["count"] += 1
            sg_by_club[club_full]["sum"] += sg_val
            sg_by_club[club_full]["values"].append(sg_val)

    sorted_clubs = sorted(
        sg_by_club.items(),
        key=lambda kv: kv[1]["sum"] / kv[1]["count"],
        reverse=True,
    )

    print("╔" + "═" * 78 + "╗")
    print("║{:^78}║".format("SCHLÄGER PERFORMANCE"))
    print("╚" + "═" * 78 + "╝")
    print()

    header_perf = (
        f"{'Schläger':27} | "
        f"{'Anz':>4} | "
        f"{'SG Summe':>9} | "
        f"{'SG/Schlag':>9} | "
        f"{'SG-Werte':>20}"
    )
    sep_perf = "-" * 78

    print(header_perf)
    print(sep_perf)

    for club_full, stats in sorted_clubs:
        count = stats["count"]
        sg_sum = stats["sum"]
        sg_avg = sg_sum / count if count else 0.0

        sg_sum_col = _pad_visible(_color_sg(sg_sum), 9)
        sg_avg_col = _pad_visible(_color_sg(sg_avg), 9)

        ctype = _detect_club_type(club_full)
        club_disp = f"{CLUB_COLOR.get(ctype, WHITE)}{_normalize_club_prefix(club_full)}{RESET}"
        club_fixed = _pad_visible(club_disp, 27)

        sg_values_col = [
            _pad_visible(_color_sg(v), 6) for v in stats["values"]
        ]

        lines: List[str] = []
        for i in range(0, len(sg_values_col), 10):
            lines.append(", ".join(sg_values_col[i:i + 10]))

        first_line = lines[0] if lines else ""

        print(
            f"{club_fixed} | "
            f"{count:4d} | "
            f"{sg_sum_col} | "
            f"{sg_avg_col} | "
            f"{first_line}"
        )

        for extra in lines[1:]:
            print(" " * 63 + extra)

    print()


# EOF — BEBRASSIE-SHOTS-PREMIUM-FRANK

