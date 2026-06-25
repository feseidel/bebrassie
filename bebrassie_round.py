#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import requests
import pathlib
from datetime import datetime

BASE = "https://app.bebrassie.com/api/v1"
COOKIE_FILE = ".bebrassie_cookie"


# ------------------------------------------------------------
# Cookie laden
# ------------------------------------------------------------
def load_cookie():
    path = pathlib.Path(COOKIE_FILE)
    if not path.exists():
        raise FileNotFoundError(f"Cookie-Datei fehlt: {COOKIE_FILE}")

    with path.open("r", encoding="utf-8") as f:
        value = f.read().strip()

    jar = requests.cookies.RequestsCookieJar()
    jar.set("beBrassieApp", value, domain="app.bebrassie.com", path="/")
    return jar


# ------------------------------------------------------------
# API Helper
# ------------------------------------------------------------
def api_get(url, cookies):
    resp = requests.get(url, cookies=cookies, timeout=20)
    resp.raise_for_status()
    return resp.json()


# ------------------------------------------------------------
# ANSI Farben
# ------------------------------------------------------------
RESET = "\033[0m"
BOLD = "\033[1m"


def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def color_dot(hex_color):
    r, g, b = hex_to_rgb(hex_color)
    return f"\033[38;2;{r};{g};{b}m●{RESET}"


def color_text(hex_color, text):
    r, g, b = hex_to_rgb(hex_color)
    return f"\033[38;2;{r};{g};{b}m{text}{RESET}"


# ------------------------------------------------------------
# Stableford
# ------------------------------------------------------------
def stableford(score, par, hcp_strokes):
    diff = score - par - hcp_strokes
    if diff <= -4: return 6
    if diff == -3: return 5
    if diff == -2: return 4
    if diff == -1: return 3
    if diff == 0:  return 2
    if diff == 1:  return 1
    return 0


# ------------------------------------------------------------
# Hauptfunktion
# ------------------------------------------------------------
def main():
    import sys
    if len(sys.argv) != 2:
        print("Usage: bebrassie_round.py <PlayedRoundId>")
        return

    played_round_id = sys.argv[1]
    cookies = load_cookie()

    # ------------------------------------------------------------
    # PlayedRound laden
    # ------------------------------------------------------------
    rd = api_get(f"{BASE}/PlayedRound/{played_round_id}", cookies)
    rd = rd["data"] if "data" in rd else rd

    course_id = rd["course"]
    tee_id = rd["courseTee"]

    # ------------------------------------------------------------
    # Tee laden
    # ------------------------------------------------------------
    tee = api_get(f"{BASE}/CourseTee?query={json.dumps({'course': course_id, '_id': tee_id})}", cookies)["data"][0]

    tee_name = tee.get("name") or tee.get("colorName")
    tee_color = tee.get("color")

    # ------------------------------------------------------------
    # CourseHoles laden
    # ------------------------------------------------------------
    holes = api_get(
        f"{BASE}/CourseHole?query={json.dumps({'course': course_id, 'courseTee': tee_id})}&sort=holeNumber",
        cookies
    )["data"]

    holes_by_no = {h["holeNumber"]: h for h in holes}

    # ------------------------------------------------------------
    # AiReport laden (Shots + SG)
    # ------------------------------------------------------------
    ai = api_get(f"{BASE}/AiReport/{rd['aiReportId']}", cookies)
    shots = ai["shots"]
    sg_map = ai["strokesGained"]

    # ------------------------------------------------------------
    # Clubs laden
    # ------------------------------------------------------------
    club_ids = rd.get("clubs", [])
    club_map = {}
    if club_ids:
        clubs = api_get(f"{BASE}/Club?query={json.dumps({'_id': {'$in': club_ids}})}", cookies)
        for c in clubs:
            club_map[c["_id"]] = c

    def club_name(cid):
        if cid not in club_map:
            return "Unknown"
        c = club_map[cid]
        return f"{c.get('clubShortcut','')} – {c.get('clubName','')}"

    # ------------------------------------------------------------
    # Header
    # ------------------------------------------------------------
    print()
    print(f"{color_dot(tee_color)}  {BOLD}TEE: {tee_name}{RESET}")
    print(f"Distanz: {tee['distanceToGreen']} m   Par: {tee['totalPar']}")
    print()

    # ------------------------------------------------------------
    # Shots pro Loch gruppieren
    # ------------------------------------------------------------
    holes_shots = {}
    for s in shots:
        hn = s["holeNumber"]
        holes_shots.setdefault(hn, []).append(s)

    # ------------------------------------------------------------
    # Scorecard + Shot-by-Shot + SG pro Loch
    # ------------------------------------------------------------
    for hn in range(1, 19):
        hole = holes_by_no[hn]
        par = hole["parMen"]
        dist = hole["distanceToGreen"]

        loch_shots = sorted(holes_shots.get(hn, []), key=lambda x: x["number"])
        score = len(loch_shots)
        stbf = stableford(score, par, 0)

        sg_loch = sum(sg_map.get(str(s["_id"]), 0) for s in loch_shots)

        print(f"{BOLD}=== LOCH {hn} ==={RESET}")
        print(f"PAR {par}   Distanz {dist} m   Score {score}   Stableford {stbf}")
        print(f"SG Loch: {sg_loch:+.3f}")
        print()

        for idx, s in enumerate(loch_shots, start=1):
            sg = sg_map.get(str(s["_id"]), 0)
            club = club_name(s.get("club"))
            stype = s.get("shotType", "Unknown")

            print(
                f"  {idx:2d}. "
                f"{color_text(tee_color, stype):12} "
                f"{club:30} "
                f"SG: {sg:+.3f}"
            )

        print()

    print(f"{BOLD}FERTIG.{RESET}")
    print()


if __name__ == "__main__":
    main()

