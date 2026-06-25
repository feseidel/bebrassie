#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import json
import requests
from fetch_round import fetch_round


def load_scorecard(scorecard_raw, cookies):
    """Lädt Scorecard, egal ob Objekt oder ID."""
    if isinstance(scorecard_raw, dict):
        return scorecard_raw

    if isinstance(scorecard_raw, str):
        url = f"https://app.bebrassie.com/api/v1/Scorecard/{scorecard_raw}"
        resp = requests.get(url, cookies=cookies)
        if resp.ok:
            return resp.json().get("data", {})

    return {}


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <playedRoundId>")
        raise SystemExit(1)

    played_round_id = sys.argv[1]

    # Cookie laden
    try:
        cookie = open(".bebrassie_cookie").read().strip()
    except FileNotFoundError:
        print("Fehler: .bebrassie_cookie nicht gefunden!")
        raise SystemExit(1)

    cookies = {"beBrassieApp": cookie}

    # Runde laden
    data = fetch_round(played_round_id)
    played = data["played_round"]

    # Scorecard laden
    scorecard_raw = played.get("scorecard")
    scorecard = load_scorecard(scorecard_raw, cookies)

    if not scorecard:
        print("Keine Scorecard gefunden!")
        return

    print("\n=== SCORECARD ===\n")
    print(json.dumps(scorecard, indent=2, ensure_ascii=False))

    # Falls Löcher vorhanden → kompakte Übersicht
    holes = scorecard.get("holes", [])
    if holes:
        print("\n=== LOCH-ÜBERSICHT ===\n")
        for h in holes:
            hn = h.get("holeNumber")
            par = h.get("par")
            score = h.get("score")
            stbf = h.get("stableford")
            print(f"Loch {hn}: Par {par}, Score {score}, Stableford {stbf}")


if __name__ == "__main__":
    main()

