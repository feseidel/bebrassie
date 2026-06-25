#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: fetch_round.py
Version: 3.5.2
Geändert: 2026-04-21
Signatur: BEBRASSIE-FINAL-FRANK
"""

import json
import pathlib
from typing import Dict, Any, List
import requests

BASE_URL = "https://app.bebrassie.com/api/v1"
COOKIE_FILE = ".bebrassie_cookie"


def load_cookie() -> requests.cookies.RequestsCookieJar:
    path = pathlib.Path(COOKIE_FILE)
    if not path.exists():
        raise FileNotFoundError(f"Cookie-Datei fehlt: {COOKIE_FILE}")

    value = path.read_text(encoding="utf-8").strip()
    jar = requests.cookies.RequestsCookieJar()
    jar.set("beBrassieApp", value, domain="app.bebrassie.com", path="/")
    return jar


def _api_get(path: str, cookies) -> Any:
    url = f"{BASE_URL}/{path.lstrip('/')}"
    resp = requests.get(url, cookies=cookies, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    return data.get("data", data)


def fetch_round(played_round_id: str) -> Dict[str, Any]:
    cookies = load_cookie()

    # --- PlayedRound laden ---
    played_round = _api_get(f"PlayedRound/{played_round_id}", cookies)

    ##### DEBUG #####
#    print("\nDEBUG – PLAYED ROUND:")
#    for k, v in played_round.items():
#      print(f"{k}: {v}")
#    print()

    course_id = played_round["course"]
    tee_id = played_round["courseTee"]
    user_id = played_round["user"]
    club_ids: List[str] = played_round.get("clubs", [])

    # --- Course laden ---
    try:
        course = _api_get(f"Course/{course_id}", cookies)
    except Exception:
        course = {}

    # --- User laden (mit Clubs) ---
    try:
        user = _api_get(f"User/{user_id}?populate=clubs,ball", cookies)
    except Exception:
        user = {"firstname": "Unbekannt", "lastname": user_id}

    # --- DEBUG: USERDATEN ---
#    print("\nDEBUG – USERDATEN:")
#    for key, value in user.items():
#        print(f"{key}: {value}")
#    print()

    # --- CourseTee laden ---
    q_tee = json.dumps({"course": course_id, "_id": tee_id})
    course_tee_list = _api_get(f"CourseTee?query={q_tee}", cookies)
    course_tee = course_tee_list[0]

    # --- CourseHole laden ---
    q_holes = json.dumps({"course": course_id, "courseTee": tee_id})
    course_holes = _api_get(
        f"CourseHole?query={q_holes}&sort=holeNumber", cookies
    )

    # --- Shots laden ---
    q_shots = json.dumps({"playedRound": played_round_id})
    raw_shots = _api_get(f"Shot?limit=999&query={q_shots}", cookies)
    shots = [s for s in raw_shots if s.get("shotType")]

    # --- SG-Map (Platzhalter) ---
    sg_map: Dict[str, Any] = {}

    # --- Clubs aus PlayedRound laden ---
    clubs_from_ids: List[Dict[str, Any]] = []
    if club_ids:
        q_clubs = json.dumps({"_id": {"$in": club_ids}})
        try:
            clubs_from_ids = _api_get(f"club?query={q_clubs}", cookies)
        except Exception:
            clubs_from_ids = []

    # --- Clubs aus User (populate=clubs) ---
    clubs_from_user: List[Dict[str, Any]] = user.get("clubs", [])

    # --- Clubs zusammenführen ---
    all_clubs: List[Dict[str, Any]] = []
    seen = set()

    def add_club(c: Dict[str, Any]) -> None:
        cid = c.get("_id")
        if cid and cid not in seen:
            seen.add(cid)
            all_clubs.append(c)

    for c in clubs_from_user:
        add_club(c)

    for c in clubs_from_ids:
        add_club(c)

    # --- CLUB-MAP bauen ---
    club_map: Dict[str, str] = {}
    for c in all_clubs:
        cid = str(c.get("_id"))
        shortcut = c.get("clubShortcut") or ""
        manuf = c.get("manufacturerName") or ""
        name = c.get("clubName") or ""
        formatted = f"{shortcut} ({manuf} {name})".strip()
        club_map[cid] = formatted

    # --- Par & Distanz ---
    par_sum = sum(h.get("parMen") or 0 for h in course_holes)
    distance_sum = sum(h.get("distanceToGreen") or 0 for h in course_holes)

    return {
        "played_round": played_round,
        "course": course,
        "user": user,
        "course_tee": course_tee,
        "course_holes": course_holes,
        "shots": shots,
        "sg_map": sg_map,
        "clubs": all_clubs,
        "club_map": club_map,
        "par_sum": par_sum,
        "distance_sum": distance_sum,
    }


# EOF — fetch_round.py — BEBRASSIE-FINAL-FRANK

