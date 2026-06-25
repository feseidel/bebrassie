cat renderer/clubs.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: renderer/clubs.py
Version: 1.2.0
Geändert: 2026-06-14 23:00
Signatur: BEBRASSIE-CLUBS-FINAL-FRANK (Farben + Filter + Sortierung + Putter)
"""

from typing import Dict, Any


# ------------------------------------------------------------
# Farben (EXAKT wie im Rest deines Skripts)
# ------------------------------------------------------------
def club_color(short: str) -> str:
    s = short.upper()

    # Driver = GELB
    if s.startswith("DR") or s.startswith("D1"):
        return "\033[93m"

    # Hölzer = ORANGE
    if s.startswith("W"):
        return "\033[38;5;208m"

    # Hybrids = CYAN (du hast keine, aber korrekt definiert)
    if s.startswith("H"):
        return "\033[96m"

    # Eisen = GRÜN
    if s.startswith("I"):
        return "\033[92m"

    # Wedges = BLAU
    if s.startswith(("PW", "GW", "AW", "SW", "LW")) or "°" in s:
        return "\033[94m"

    # Putter = WEISS
    if "PUTTER" in s or s.startswith("PT"):
        return "\033[97m"

    return "\033[0m"


# ------------------------------------------------------------
# Sortierung nach Schlägertyp
# ------------------------------------------------------------
def club_sort_key(short_name: str) -> int:
    s = short_name.upper()

    # Driver
    if s.startswith("D1") or s.startswith("DRIVER"):
        return 10

    # Fairway Woods
    if s.startswith("W3"):
        return 20
    if s.startswith("W4"):
        return 21
    if s.startswith("W5"):
        return 22
    if s.startswith("W7"):
        return 23
    if s.startswith("W9"):
        return 24

    # Hybrids
    if s.startswith("H2"):
        return 30
    if s.startswith("H3"):
        return 31
    if s.startswith("H4"):
        return 32
    if s.startswith("H5"):
        return 33
    if s.startswith("H6"):
        return 34

    # Irons
    if s.startswith("I3"):
        return 40
    if s.startswith("I4"):
        return 41
    if s.startswith("I5"):
        return 42
    if s.startswith("I6"):
        return 43
    if s.startswith("I7"):
        return 44
    if s.startswith("I8"):
        return 45
    if s.startswith("I9"):
        return 46

    # Wedges
    if s.startswith("PW"):
        return 50
    if s.startswith("GW"):
        return 51
    if s.startswith("AW"):
        return 52
    if s.startswith("SW"):
        return 53
    if s.startswith("LW"):
        return 54

    # Loft-Wedges (48°, 50°, 52°, 54°, 56°, 58°, 60°)
    if "°" in s:
        try:
            loft = int(s.replace("°", ""))
            return 100 + loft
        except:
            return 200

    # Putter
    if "PUTTER" in s or s.startswith("PT"):
        return 300

    return 999


# ------------------------------------------------------------
# Hauptfunktion
# ------------------------------------------------------------
def render_club_distances(data: Dict[str, Any]) -> None:
    pr = data["played_round"]
    shots = data.get("shots", [])
    clubdist = pr.get("clubsDistances", {})
    clubmap = data.get("club_map", {})

    # Box-Header
    print("╔" + "═" * 78 + "╗")
    print("║" + "CLUB DISTANCES".center(78) + "║")
    print("╚" + "═" * 78 + "╝")

    # --------------------------------------------------------
    # 1. Gespielte Schläger sammeln
    # --------------------------------------------------------
    used_clubs = set()
    for s in shots:
        cid = s.get("club")
        if cid:
            used_clubs.add(cid)

    # --------------------------------------------------------
    # 2. Normale Schläger mit Distanz übernehmen
    # --------------------------------------------------------
    entries = []

    for cid, dist in clubdist.items():
        if cid not in used_clubs:
            continue
        short = clubmap.get(cid, cid)
        entries.append((short, dist))

    # --------------------------------------------------------
    # 3. Putter hinzufügen, falls gespielt aber ohne Distanz
    # --------------------------------------------------------
    for cid in used_clubs:
        short = clubmap.get(cid, cid)
        if "PUTTER" in short.upper() or short.upper().startswith("PT"):
            if not any(short == e[0] for e in entries):
                entries.append((short, "—"))

    # --------------------------------------------------------
    # 4. Sortieren nach Schlägertyp
    # --------------------------------------------------------
    entries.sort(key=lambda x: club_sort_key(x[0]))

    # --------------------------------------------------------
    # 5. Ausgabe
    # --------------------------------------------------------
    if not entries:
        print("Keine Schlägerdistanzen vorhanden.\n")
        return

    for short, dist in entries:
        col = club_color(short)
        print(f"{col}{short:5}\033[0m: {dist} m")

    print()  # Leerzeile


# EOF — renderer/clubs.py — BEBRASSIE-CLUBS-FINAL-FRANK


