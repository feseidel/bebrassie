#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: renderer/wedge_proximity.py
Version: 1.0.1
Signatur: BEBRASSIE-SHOTS-MODULAR-FRANK
"""

def analyze_wedge_proximity(shots, club_map):
    """
    Analysiert Wedge-Proximity basierend auf echten BeBrassie-Shots.
    """

    # Distanz-Buckets
    buckets = [
        (0, 25),
        (25, 50),
        (50, 75),
        (75, 100),
        (100, 125),
        (125, 150),
    ]

    # Ergebnisstruktur
    results = {f"{lo}-{hi}": [] for lo, hi in buckets}

    for s in shots:
        club_id = s.get("club")
        if not club_id:
            continue

        # Club-Name holen (String)
        club_name = str(club_map.get(club_id, "")).lower()

        # Wedge-Erkennung über Name
        is_wedge = (
            "wedge" in club_name
            or club_name.startswith(("pw", "gw", "sw", "lw", "aw"))
            or club_name.endswith(("w", "°"))
        )

        if not is_wedge:
            continue

        dist = float(s.get("calculatedDistance", 0))
        prox = float(s.get("remainingDistance", 0))
        sg = float(s.get("strokesGained", {}).get("MEN1", 0))

        # Bucket finden
        for lo, hi in buckets:
            if lo <= dist < hi:
                results[f"{lo}-{hi}"].append({
                    "distance": dist,
                    "proximity": prox,
                    "sg": sg
                })
                break

    return results


def print_wedge_proximity(results):
    """
    Gibt die Wedge-Proximity-Analyse formatiert aus.
    """
    print("\nWEDGE – PROXIMITY\n")

    for bucket, entries in results.items():
        if not entries:
            print(f"{bucket} m: keine Daten")
            continue

        avg_prox = sum(e["proximity"] for e in entries) / len(entries)
        avg_sg = sum(e["sg"] for e in entries) / len(entries)

        print(f"{bucket} m:")
        print(f"  Schläge: {len(entries)}")
        print(f"  ⌀ Proximity: {avg_prox:.1f} m")
        print(f"  ⌀ SG: {avg_sg:+.2f}")
        print("")

# =====================================================================
# EOF – Datei vollständig
# =====================================================================

