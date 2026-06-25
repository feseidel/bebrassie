#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import requests
from datetime import datetime

# Farben
BOLD = "\033[1m"
RESET = "\033[0m"
GREEN = "\033[92m"
CYAN = "\033[96m"
YELLOW = "\033[93m"

BASE_URL = "https://app.bebrassie.com"
__signature__ = "BEBRASSIE-LIST-ROUNDS-V15"

# ---------------------------------------------------------
# Datum
# ---------------------------------------------------------
def parse_iso_dt(s: str):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except:
        return None

def extract_play_dt(r):
    return (
        parse_iso_dt(r.get("startedAt"))
        or parse_iso_dt(r.get("finishedAt"))
        or parse_iso_dt(r.get("createdAt"))
    )

def fmt_dt(dt):
    if not dt:
        return "?"
    return dt.strftime("%d.%m.%Y %H:%M")

# ---------------------------------------------------------
# Kursname
# ---------------------------------------------------------
def fetch_course_name(token, course_id, cache):
    if not course_id:
        return "?"
    if course_id in cache:
        return cache[course_id]

    url = f"{BASE_URL}/api/v1/Course/{course_id}"
    r = requests.get(url, headers={"Cookie": f"beBrassieApp={token}"})

    if r.status_code != 200:
        cache[course_id] = course_id
        return course_id

    data = r.json().get("data", {})
    name = data.get("name") or course_id
    cache[course_id] = name
    return name

# ---------------------------------------------------------
# Ausgabe
# ---------------------------------------------------------
def print_round(r, idx, token, cache):
    nr = f"{idx:03d}"
    dt = extract_play_dt(r)
    date = fmt_dt(dt)
    course = fetch_course_name(token, r.get("course"), cache)
    rid = r.get("_id")
    note = r.get("note", "")

    line = f"{CYAN}{nr}{RESET}  {GREEN}{date}{RESET}  |  {course}  |  ID: {rid}"
    if note:
        line += f"  |  {YELLOW}{note}{RESET}"

    print(line)

# ---------------------------------------------------------
# Direkt vom Server sortiert (für last / last10 / first10)
# ---------------------------------------------------------
def fetch_direct(token, limit, newest=True):
    sort = "-startedAt" if newest else "startedAt"
    url = f"{BASE_URL}/api/v1/PlayedRound?limit={limit}&sort={sort}"
    r = requests.get(url, headers={"Cookie": f"beBrassieApp={token}"})
    r.raise_for_status()
    rounds = r.json().get("data", [])
    return [r for r in rounds if extract_play_dt(r)]

# ---------------------------------------------------------
# Pagination für komplette Historie
# ---------------------------------------------------------
def fetch_all_rounds(token):
    rounds = []
    skip = 0
    batch = 200

    while True:
        url = f"{BASE_URL}/api/v1/PlayedRound?limit={batch}&skip={skip}&sort=startedAt"
        r = requests.get(url, headers={"Cookie": f"beBrassieApp={token}"})
        r.raise_for_status()
        data = r.json().get("data", [])
        if not data:
            break
        rounds.extend(data)
        skip += batch

    rounds = [r for r in rounds if extract_play_dt(r)]
    rounds.sort(key=lambda r: extract_play_dt(r))
    return rounds

# ---------------------------------------------------------
# CLI
# ---------------------------------------------------------
def parse_args():
    p = argparse.ArgumentParser(
        description="Bebrassie – Rundenliste FINAL V15 (Default = last)"
    )
    p.add_argument(
        "mode",
        nargs="?",
        default="last",
        choices=["all", "last", "last10", "first10", "since", "before", "between", "limit"],
        help="Modus (default: last)"
    )
    p.add_argument("--date", help="Datum für since/before (YYYY-MM-DD)")
    p.add_argument("--fromdate", help="Startdatum für between (YYYY-MM-DD)")
    p.add_argument("--todate", help="Enddatum für between (YYYY-MM-DD)")
    p.add_argument("--n", type=int, help="Limit für 'limit'")
    return p.parse_args()

# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------
def main():
    args = parse_args()
    print(f"{BOLD}=== Bebrassie – Rundenliste (V15) ==={RESET}\n")
    print(f"Modus: {args.mode}\n")

    token = open(".bebrassie_cookie").read().strip()
    cache = {}

    # -----------------------------------------------------
    # last → NEUESTE 1 Runde
    # -----------------------------------------------------
    if args.mode == "last":
        rounds = fetch_direct(token, 1, newest=True)
        print(f"{BOLD}=== Neueste Runde ==={RESET}\n")
        for idx, r in enumerate(rounds, start=1):
            print_round(r, idx, token, cache)
        return

    # -----------------------------------------------------
    # last10 → NEUESTE 10 Runden
    # -----------------------------------------------------
    if args.mode == "last10":
        rounds = fetch_direct(token, 10, newest=True)
        print(f"{BOLD}=== Letzte 10 Runden ==={RESET}\n")
        for idx, r in enumerate(rounds, start=1):
            print_round(r, idx, token, cache)
        return

    # -----------------------------------------------------
    # first10 → ÄLTESTE 10 Runden
    # -----------------------------------------------------
    if args.mode == "first10":
        rounds = fetch_direct(token, 10, newest=False)
        print(f"{BOLD}=== Erste 10 Runden ==={RESET}\n")
        for idx, r in enumerate(rounds, start=1):
            print_round(r, idx, token, cache)
        return

    # -----------------------------------------------------
    # alles andere braucht komplette Historie
    # -----------------------------------------------------
    rounds = fetch_all_rounds(token)

    if args.mode == "all":
        print(f"{BOLD}=== Alle Runden ({len(rounds)}) ==={RESET}\n")
        for idx, r in enumerate(rounds, start=1):
            print_round(r, idx, token, cache)
        return

    if args.mode == "limit":
        n = args.n or 10
        print(f"{BOLD}=== Erste {n} Runden ==={RESET}\n")
        for idx, r in enumerate(rounds[:n], start=1):
            print_round(r, idx, token, cache)
        return

    def parse_day(s):
        return datetime.fromisoformat(s).replace(
            tzinfo=datetime.now().astimezone().tzinfo
        )

    if args.mode == "since":
        d0 = parse_day(args.date)
        filtered = [r for r in rounds if extract_play_dt(r) >= d0]
        print(f"{BOLD}=== Runden seit {args.date} ==={RESET}\n")
        for idx, r in enumerate(filtered, start=1):
            print_round(r, idx, token, cache)
        return

    if args.mode == "before":
        d0 = parse_day(args.date)
        filtered = [r for r in rounds if extract_play_dt(r) < d0]
        print(f"{BOLD}=== Runden vor {args.date} ==={RESET}\n")
        for idx, r in enumerate(filtered, start=1):
            print_round(r, idx, token, cache)
        return

    if args.mode == "between":
        d1 = parse_day(args.fromdate)
        d2 = parse_day(args.todate)
        filtered = [r for r in rounds if d1 <= extract_play_dt(r) <= d2]
        print(f"{BOLD}=== Runden zwischen {args.fromdate} und {args.todate} ==={RESET}\n")
        for idx, r in enumerate(filtered, start=1):
            print_round(r, idx, token, cache)
        return

if __name__ == "__main__":
    main()

