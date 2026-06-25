#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: renderer/header.py
Version: 1.5.1
Geändert: 2026-04-23 00:30
Signatur: BEBRASSIE-HEADER-FINAL-FRANK
"""

from typing import Dict, Any
from datetime import datetime
from util.geo import wind_direction


# Farben
COURSE_COLOR = "\033[96m"   # Cyan
RESET = "\033[0m"

TEE_TRANSLATION = {
    "Yellow": "Gelb",
    "White": "Weiß",
    "Blue": "Blau",
    "Red": "Rot",
    "Black": "Schwarz",
}

TEE_COLOR = {
    "Gelb": "\033[93mGelb\033[0m",
    "Weiß": "\033[97mWeiß\033[0m",
    "Blau": "\033[94mBlau\033[0m",
    "Rot": "\033[91mRot\033[0m",
    "Schwarz": "\033[90mSchwarz\033[0m",
}


def _fmt_dt(dt_str: str) -> datetime | None:
    if not dt_str:
        return None
    try:
        return datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
    except Exception:
        return None


def _fmt_int_de(value) -> str:
    """Formatiert Zahlen mit deutschem 1000er-Trennzeichen."""
    try:
        n = int(round(float(value)))
    except (TypeError, ValueError):
        return str(value)
    return f"{n:,}".replace(",", ".")


def render_header(data: Dict[str, Any]) -> None:
    pr = data["played_round"]
    ct = data.get("course_tee", {})
    course = data.get("course", {})
    user = data.get("user", {})

    # Kursname
    course_name = (
        course.get("name")
        or course.get("courseName")
        or pr.get("courseName")
        or ct.get("courseName")
        or "Unbekannter Kurs"
    )

    # Spielername
    player_name = (
        f"{user.get('firstname', '')} {user.get('lastname', '')}".strip()
        or user.get("name")
        or user.get("fullName")
        or pr.get("userName")
        or pr.get("user")
        or "Unbekannter Spieler"
    )

    # Runden-ID
    round_id = pr.get("_id") or pr.get("id") or "unbekannt"

    # Rundentyp
    round_type = pr.get("roundType") or "unknown"

    # Start/Ende/Dauer
    start = _fmt_dt(pr.get("startTime") or pr.get("startedAt"))
    end = _fmt_dt(pr.get("endTime") or pr.get("finishedAt"))

    if start and end:
        duration_min = int((end - start).total_seconds() // 60)
        time_line = (
            f"{start.strftime('%A, %d.%m.%Y')} – "
            f"{start.strftime('%H:%M')} bis {end.strftime('%H:%M')} "
            f"({duration_min} Minuten)"
        )
    else:
        time_line = "Zeitangaben unvollständig"

    # Wetter
    w = pr.get("weather", {}) or {}
    temp = w.get("temperature")
    main = w.get("main") or w.get("openweatherText")
    desc = w.get("description") or w.get("openweatherDescription")
    wind = w.get("windSpeed")
    wind_deg = w.get("windDeg")

    main_de, desc_de = translate_weather(main or "", desc or "")

    # Tee / Par / Distanz
    tee_raw = ct.get("name") or ct.get("teeName") or "-"
    tee_de = TEE_TRANSLATION.get(tee_raw, tee_raw)
    tee_colored = TEE_COLOR.get(tee_de, tee_de)

    par = ct.get("parMen") or data.get("par_sum") or "-"
    distance = data.get("distance_sum")
    if isinstance(distance, (int, float)):
        distance_str = f"{_fmt_int_de(distance)} m"
    else:
        distance_str = "-"

    # Rating / Slope
    cr = (
        ct.get("ratingMen")
        or ct.get("ratingWomen")
        or ct.get("rating")
    )
    slope = (
        ct.get("slopeMen")
        or ct.get("slopeWomen")
        or ct.get("slope")
    )

    # HCI / Cap / SD
    hci = pr.get("hci")
    hci_cap = pr.get("hciCap", {})
    cap_val = hci_cap.get("value")
    cap_kind = hci_cap.get("kind")
    cap_str = f"{cap_val} {cap_kind}" if cap_kind else cap_val
    sd = pr.get("sd")

    # Schritte / Distanz / Kalorien
    steps = pr.get("walkedSteps")
    walked_dist = pr.get("walkedDistance")
    calories = pr.get("burnedCalories")
    dist_km = (
        f"{walked_dist/1000:.2f} km"
        if isinstance(walked_dist, (int, float))
        else "-"
    )

    # Wasser
    water = pr.get("waterConsumption")
    water_str = f"{water} ml" if isinstance(water, (int, float)) else "-"

    # Geschwindigkeit
    avg_speed = pr.get("averageSpeed")

    # Akku
    battery_start = pr.get("batteryStart")
    battery_finish = pr.get("batteryFinish")

    # Signed
    signed = pr.get("signedRound")
    signed_once = pr.get("signedRoundOnce")

    # Device
    device = pr.get("userAgent") or pr.get("usedDevice")

    # Notiz
    note = pr.get("note") or pr.get("notes") or ""

    # Ausgabe
    print(f"{COURSE_COLOR}{course_name}{RESET}")
    print(f"Runden-ID: {round_id}")
    print(f"Spieler: {player_name}")
    print(f"Rundentyp: {round_type}")
    print(time_line)

    if temp is not None:
        wd = wind_direction(wind_deg or 0)
        print(f"Wetter: {temp:.1f}°C, {main_de}, Wind {wind} km/h aus {wd}")

    print(f"Tee: {tee_colored}   Par {par}   Distanz {distance_str}")

    # *** NEUE RATING-ZEILE (farbig + CR formatiert) ***
    if cr and slope:
        try:
            cr_fmt = f"{float(cr):.1f}"
        except Exception:
            cr_fmt = cr

        print(
            f"Rating: "
            f"\033[92mCR {cr_fmt}\033[0m   "
            f"\033[95mSlope {slope}\033[0m"
        )

    print(f"HCI {hci} (Cap {cap_str}) – SD {sd}")

    print(
        f"Schritte {_fmt_int_de(steps) if steps is not None else steps} – "
        f"Distanz {dist_km} – "
        f"Kalorien {_fmt_int_de(calories) if calories is not None else calories}"
    )

    print(f"Wasser: {water_str}")

    if avg_speed is not None:
        print(f"Geschwindigkeit: {avg_speed:.2f}")

    if battery_start is not None and battery_finish is not None:
        print(f"Akku: {battery_start}% → {battery_finish}%")

    print(f"Signed: {signed} (once: {signed_once})")

    if device:
        print(f"Device: {device}")

    if note:
        print(f"Notiz: {note}")

    print()


# EOF — renderer/header.py — BEBRASSIE-HEADER-FINAL-FRANK

