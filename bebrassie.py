#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: bebrassie.py
Version: 2.2.0
Signatur: BEBRASSIE-FINAL-FRANK (Renderer 3.1.7-split + Heatmaps + Debug + MEN18-SG)
"""

from typing import Dict, Any, List

from fetch_round import fetch_round
from logic.sg import compute_sg_per_hole, compute_sg_sums
from logic.stats import compute_stats
from logic.stableford import compute_stableford

from renderer.header import render_header
from renderer.scorecard_core import render_scorecard
from renderer.shots import render_shots

# Heatmaps
from renderer.heatmaps_ascii import (
    render_tee_heatmap_ascii,
    render_approach_heatmap_ascii,
    render_short_heatmap_ascii,
    render_putt_heatmap_ascii,
)
from renderer.heatmap_utils import (
    aggregate_sg,
    APPROACH_BUCKETS,
    SHORT_BUCKETS,
    PUTT_BUCKETS,
)

# Cluster
from renderer.cluster_utils import (
    compute_clusters,
    extract_features_tee,
    extract_features_approach,
    extract_features_short,
    extract_features_putt,
)

from renderer.cluster_ascii import (
    render_tee_cluster_ascii,
    render_approach_cluster_ascii,
    render_short_cluster_ascii,
    render_putt_cluster_ascii,
)

def print_box(title: str) -> None:
    print("╔" + "═" * 78 + "╗")
    print("║" + f"{title:^78}" + "║")
    print("╚" + "═" * 78 + "╝")
    print()


def build_hole_maps(course_holes: List[Dict[str, Any]]):
    holes_by_no: Dict[int, Dict[str, Any]] = {}
    hole_id_to_no: Dict[str, int] = {}

    for h in course_holes:
        hid = str(h.get("_id"))
        hn = h.get("holeNumber")
        if hid and hn is not None:
            hole_id_to_no[hid] = int(hn)
            holes_by_no[int(hn)] = h

    return holes_by_no, hole_id_to_no


def group_shots_by_hole(shots: List[Dict[str, Any]], hole_id_to_no: Dict[str, int]):
    shots_by_hole: Dict[int, List[Dict[str, Any]]] = {}

    for s in shots:
        ch = s.get("courseHole")

        if isinstance(ch, dict):
            ch = ch.get("_id")

        if ch is None:
            continue

        ch = str(ch)
        hn = hole_id_to_no.get(ch)
        if hn is None:
            continue

        shots_by_hole.setdefault(int(hn), []).append(s)

    return shots_by_hole


# --------------------------------------------------------
# HEATMAP-HILFSFUNKTIONEN – FINAL FÜR DEINE DATENSTRUKTUR
# --------------------------------------------------------

def get_sg_value(shot: Dict[str, Any]) -> float:
    """SG pro Schlag aus deinem echten Benchmark MEN18."""
    sg_map = shot.get("strokesGained", {})
    return float(sg_map.get("MEN18", 0.0))


def compute_tee_heatmap_stats(shots: List[Dict[str, Any]]) -> Dict[str, float]:
    """Tee-Miss Heatmap basierend auf xDeviation + shotTo."""
    keys = ["l_rough", "r_rough", "l_bunker", "r_bunker"]
    sums = {k: 0.0 for k in keys}
    counts = {k: 0 for k in keys}

    for s in shots:
        if (s.get("shotFrom") or "").lower() != "tee":
            continue

        sg_val = get_sg_value(s)
        shot_to = (s.get("shotTo") or "").lower()
        xdev = float(s.get("deviation", {}).get("xDeviation", 0.0))

        side = "l" if xdev < 0 else "r"

        if shot_to == "rough":
            key = f"{side}_rough"
        elif shot_to == "bunker":
            key = f"{side}_bunker"
        else:
            continue

        sums[key] += sg_val
        counts[key] += 1

    return {k: (sums[k] / counts[k] if counts[k] else 0.0) for k in keys}


def build_heatmap_shot_list(shots: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Heatmap-Liste mit echter Distanz + echtem SG."""
    result = []
    for s in shots:
        dist = s.get("remainingDistance")
        if dist is None:
            continue

        result.append({
            "remainingDistance": float(dist),
            "sg": get_sg_value(s),
            "shotFrom": (s.get("shotFrom") or "").lower(),
        })

    return result


# --------------------------------------------------------
# HAUPTFUNKTION
# --------------------------------------------------------

def main(round_id: str):
    data = fetch_round(round_id)

    shots = data.get("shots", [])
    course_holes = data.get("course_holes", [])
    course_tee = data.get("course_tee") or {}
    played_round = data.get("played_round") or {}

    # --------------------------------------------------------
    # DEBUG: EIN SHOT-OBJEKT AUSGEBEN
    # --------------------------------------------------------
#    if shots:
#        import json
#        print("DEBUG — EIN SHOT-OBJEKT:")
#        print(json.dumps(shots[0], indent=2))
#        print("DEBUG — ENDE\n")
#    else:
#        print("DEBUG — KEINE SHOTS GEFUNDEN\n")

    holes_by_no, hole_id_to_no = build_hole_maps(course_holes)
    shots_by_hole = group_shots_by_hole(shots, hole_id_to_no)

    sg_per_hole = compute_sg_per_hole(data)
    sg_sums = compute_sg_sums(data)
    sg_total = sg_sums["total"]

    stats = compute_stats(data)
    stableford = compute_stableford(data, shots_by_hole, course_holes)

    # --------------------------------------------------------
    # COURSE HANDICAP FIX
    # --------------------------------------------------------
    hci = played_round.get("hci")

    rating = (
        course_tee.get("ratingMen")
        or course_tee.get("ratingWomen")
        or course_tee.get("rating")
    )
    slope = (
        course_tee.get("slopeMen")
        or course_tee.get("slopeWomen")
        or course_tee.get("slope")
    )

    par_sum = sum(
        h.get("parMen") or h.get("par") or 0
        for h in course_holes
    )

    if hci is None or rating is None or slope is None:
        course_handicap = 0
    else:
        course_handicap = round(hci * slope / 113 + (rating - par_sum))

    played_round["courseHandicap"] = course_handicap

    # --------------------------------------------------------
    # FIR/GIR
    # --------------------------------------------------------
    fir_per_hole: Dict[int, Any] = {}
    gir_per_hole: Dict[int, bool] = {}

    for hn, hole_shots in shots_by_hole.items():
        hole_shots_sorted = sorted(hole_shots, key=lambda s: s.get("number", 0))
        first = hole_shots_sorted[0]

        par = (
            holes_by_no[hn].get("parMen")
            or holes_by_no[hn].get("parWomen")
            or holes_by_no[hn].get("par")
            or holes_by_no[hn].get("parValue")
            or 4
        )

        if par >= 4:
            fir_per_hole[hn] = (
                first.get("shotFrom", "").lower() == "tee"
                and first.get("shotTo", "").lower() == "fairway"
            )
        else:
            fir_per_hole[hn] = "-"

        non_putts = [
            s for s in hole_shots_sorted
            if s.get("shotFrom", "").lower() != "green"
        ]
        last_approach = non_putts[-1] if non_putts else None

        gir_hit = False
        if last_approach:
            if last_approach.get("shotTo", "").lower() == "green":
                score = len(hole_shots_sorted)
                if score <= par - 2:
                    gir_hit = True

        gir_per_hole[hn] = gir_hit

    # --------------------------------------------------------
    # AUSGABE
    # --------------------------------------------------------

    print_box("BEBRASSIE ROUND REPORT")
    render_header(data)
    print()

    # --------------------------------------------------------
    # PIN POSITIONS (mit ASCII-Green-Map)
    # --------------------------------------------------------
    print_box("PIN POSITIONS")
    pinpos = played_round.get("pinPositions", {})

    if not pinpos:
        print("Keine Pin-Positionen vorhanden.\n")
    else:
        for hn, pos in sorted(pinpos.items(), key=lambda x: int(x[0])):
            coords = pos.get("coordinates")
            loch = int(hn) + 1
            print(f"Loch {loch:>2}: {coords}")
	
            # Mini ASCII Green Map (5x10) – robust gegen fehlende Hole-Daten
            if coords and isinstance(coords, list) and len(coords) == 2:
                lon, lat = coords

                # Lochnummer korrekt (PinPositions 0-basiert → 1-basiert)
                loch = int(hn) + 1

                # Hole-Daten holen (kann None sein!)
                hole = holes_by_no.get(loch)

                if not hole:
                    print("   (Loch nicht in holes_by_no – ASCII-Map übersprungen)")
                else:
                    green_loc = hole.get("location", {})
                    green_coords = green_loc.get("coordinates", [])

                    if not green_coords or not isinstance(green_coords[0], list):
                        print("   (Keine Green-Koordinaten – ASCII-Map übersprungen)")
                    else:
                        # bounding box bestimmen
                        lons = [p[0] for p in green_coords]
                        lats = [p[1] for p in green_coords]

                        min_lon, max_lon = min(lons), max(lons)
                        min_lat, max_lat = min(lats), max(lats)

                        # Normalisierung
                        nx = (lon - min_lon) / (max_lon - min_lon + 1e-9)
                        ny = (lat - min_lat) / (max_lat - min_lat + 1e-9)

                        px = int(nx * 9)
                        py = int((1 - ny) * 4)  # y invertieren

                        print("   Green:")
                        for yy in range(5):
                            row = ""
                            for xx in range(10):
                                if xx == px and yy == py:
                                    row += "●"
                                else:
                                    row += "."
                            print("   " + row)


    print()

    # --------------------------------------------------------
    # CLUB DISTANCES (farbig nach Schlägertyp)
    # --------------------------------------------------------
    print_box("CLUB DISTANCES")
    clubdist = played_round.get("clubsDistances", {})
    clubmap = data.get("club_map", {})

    def club_color(short):
        s = short.upper()
        if s.startswith("DR"):
            return "\033[96m"   # Cyan
        if s.startswith("W"):
            return "\033[95m"   # Magenta
        if s.startswith("I"):
            return "\033[92m"   # Grün
        if s.startswith(("P","G","S","L")):
            return "\033[93m"   # Gelb (Wedges)
        if s.startswith("PT"):
            return "\033[97m"   # Weiß (Putter)
        return "\033[0m"

    if not clubdist:
        print("Keine Schlägerdistanzen vorhanden.\n")
    else:
        for cid, dist in clubdist.items():
            short = clubmap.get(cid, cid)
            col = club_color(short)
            print(f"{col}{short:5}\033[0m: {dist} m")
    print()

    # --------------------------------------------------------
    # SG BENCHMARKS (sortiert)
    # --------------------------------------------------------
    print_box("SG BENCHMARKS")
    sgmap = data.get("sg_map", {})

    order = [
        "MEN1","MEN3","MEN5","MEN7","MEN9","MEN18","MEN27","MEN36","MEN_SCRATCH",
        "WOMEN1","WOMEN3","WOMEN5","WOMEN7","WOMEN9","WOMEN18","WOMEN27","WOMEN36","WOMEN_SCRATCH",
        "PGA","LPGA"
    ]

    if not sgmap:
        print("Keine SG-Benchmarks vorhanden.\n")
    else:
        for key in order:
            if key in sgmap:
                print(f"{key:14}: {sgmap[key]:+6.2f}")
    print()


    print_box("SCORECARD")
    render_scorecard(
        played_round=played_round,
        holes_by_no=holes_by_no,
        shots_by_hole=shots_by_hole,
        sg_per_hole=sg_per_hole,
        fir_per_hole=fir_per_hole,
        gir_per_hole=gir_per_hole,
        stableford=stableford,
        sg_sums=sg_sums,
        sg_total_round_men18=sg_total,
        fir_hits=stats["fir_hits"],
        fir_possible=stats["fir_possible"],
        gir_hits=stats["gir_hits"],
        total_holes=len(holes_by_no),
        scrambling_made=stats["scrambling_success"],
        scrambling_chances=stats["scrambling_chances"],
    )

    print_box("KI – ANALYSE DER RUNDE")

    # SG-Analyse
    sg_total = sg_sums["total"]
    if sg_total < -5:
        print("Du hast heute signifikant Schläge verloren. Hauptursache wahrscheinlich Long Game oder Putting.")
    elif sg_total < -2:
        print("Leicht unterdurchschnittliche Runde – einzelne Fehler summieren sich.")
    elif sg_total < 0:
        print("Solide Runde, aber noch Luft nach oben.")
    else:
        print("Sehr gute Runde – du hast Schläge gegenüber dem Benchmark gewonnen.")

    # Problemzone
    worst = min([("Tee", sg_sums["tee"]), ("Long", sg_sums["long"]), ("Short", sg_sums["short"]), ("Putt", sg_sums["putt"])], key=lambda x: x[1])
    print(f"Größtes Problem heute: {worst[0]} (SG {worst[1]:+.2f})")

    # Bestes Segment
    best = max([("Tee", sg_sums["tee"]), ("Long", sg_sums["long"]), ("Short", sg_sums["short"]), ("Putt", sg_sums["putt"])], key=lambda x: x[1])
    print(f"Stärkstes Segment: {best[0]} (SG {best[1]:+.2f})")

    print()

    print_box("WAS WAR HEUTE DEIN GRÖSSTES PROBLEM?")

    if worst[0] == "Tee":
        print("Vom Tee verlierst du die meisten Schläge. Fokus: Richtungskontrolle, weniger Aggression.")
    elif worst[0] == "Long":
        print("Im langen Spiel verlierst du am meisten. Fokus: solide Kontakte, weniger Misshits.")
    elif worst[0] == "Short":
        print("Short Game kostet dich Schläge. Fokus: 20–40 m Wedges, saubere Kontaktqualität.")
    elif worst[0] == "Putt":
        print("Putting ist heute der größte Verlust. Fokus: Pace Control, 2‑Putt‑Strategie.")
    print()

    # --------------------------------------------------------
    # HEATMAPS – jetzt mit echten SG-Werten & echter Logik
    # --------------------------------------------------------

    print_box("TEE – HEATMAP")
    tee_stats = compute_tee_heatmap_stats(shots)
    render_tee_heatmap_ascii(tee_stats)

    heatmap_shots = build_heatmap_shot_list(shots)

    approach_shots = [s for s in heatmap_shots if s["shotFrom"] != "green"]
    approach_data = aggregate_sg(approach_shots, APPROACH_BUCKETS, "remainingDistance")
    print_box("APPROACH – HEATMAP")
    render_approach_heatmap_ascii(approach_data)

    short_shots = [
        s for s in approach_shots
        if 0 <= s["remainingDistance"] < 46
    ]
    short_data = aggregate_sg(short_shots, SHORT_BUCKETS, "remainingDistance")
    print_box("SHORT GAME – HEATMAP")
    render_short_heatmap_ascii(short_data)

    putt_shots = [s for s in heatmap_shots if s["shotFrom"] == "green"]
    putt_data = aggregate_sg(putt_shots, PUTT_BUCKETS, "remainingDistance")
    print_box("PUTT – HEATMAP")
    render_putt_heatmap_ascii(putt_data)

    # --------------------------------------------------------
    # CLUSTER – ANALYSE
    # --------------------------------------------------------

    print_box("CLUSTER – ANALYSE")

    # TEESHOTS
    tee_shots = [s for s in shots if (s.get("shotFrom") or "").lower() == "tee"]
    tee_clusters = compute_clusters(tee_shots, extract_features_tee)

    print("TEE – CLUSTER")
    if tee_clusters:
        render_tee_cluster_ascii(tee_clusters)
    else:
        print("Keine Tee-Daten.\n")

    # APPROACH
    approach_shots = [
        s for s in shots
        if (s.get("shotFrom") or "").lower() not in ("green", "tee")
    ]
    approach_clusters = compute_clusters(approach_shots, extract_features_approach)

    print("APPROACH – CLUSTER")
    if approach_clusters:
        render_approach_cluster_ascii(approach_clusters)
    else:
        print("Keine Approach-Daten.\n")

    # SHORT GAME
    short_shots = [
        s for s in shots
        if 0 <= float(s.get("remainingDistance", 9999)) < 46
        and (s.get("shotFrom") or "").lower() != "green"
    ]
    short_clusters = compute_clusters(short_shots, extract_features_short)

    print("SHORT GAME – CLUSTER")
    if short_clusters:
        render_short_cluster_ascii(short_clusters)
    else:
        print("Keine Short-Game-Daten.\n")

    # PUTTS
    putt_shots_full = [
        s for s in shots
        if (s.get("shotFrom") or "").lower() == "green"
    ]
    putt_clusters = compute_clusters(putt_shots_full, extract_features_putt)

    print("PUTT – CLUSTER")
    if putt_clusters:
        render_putt_cluster_ascii(putt_clusters)
    else:
        print("Keine Putt-Daten.\n")

    # --------------------------------------------------------
    # SCHLÄGE – DETAILS
    # --------------------------------------------------------

    print_box("SCHLÄGE – DETAILS")
    render_shots(
        played_round=played_round,
        holes_by_no=holes_by_no,
        shots_by_hole=shots_by_hole,
        sg_map=data.get("sg_map", {}),
        club_map=data.get("club_map", {}),
        expected_map=data.get("expected_map", {}),
    )


#if __name__ == "__main__":
#    import sys
#    if len(sys.argv) < 2:
#        print("Usage: bebrassie.py <round_id>")
#        sys.exit(1)
#    main(sys.argv[1])

def export_json(data):
    """Gibt ein kompaktes JSON für Copilot aus."""
    import json

    export = {
        "round": data.get("played_round"),
        "course": data.get("course"),
        "tee": data.get("course_tee"),
        "holes": data.get("course_holes"),
        "clubs": data.get("clubs"),
        "club_map": data.get("club_map"),
        "club_distances": data.get("played_round", {}).get("clubsDistances"),
        "sg_map": data.get("sg_map"),
        "shots": data.get("shots"),
        "pin_positions": data.get("played_round", {}).get("pinPositions"),
    }

    print(json.dumps(export, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    import sys
    import json

    # ANSI Farben für Pretty Inspector
    CY = "\033[96m"
    MG = "\033[95m"
    YE = "\033[93m"
    GR = "\033[92m"
    RD = "\033[91m"
    WT = "\033[97m"
    RS = "\033[0m"

    def pretty_value(v):
        """Kurze, farbige Darstellung eines Wertes."""
        if isinstance(v, dict):
            return f"{MG}dict{RS} ({len(v)} keys)"
        if isinstance(v, list):
            return f"{CY}list{RS} ({len(v)} items)"
        if isinstance(v, str):
            return f"{YE}\"{v}\"{RS}"
        if isinstance(v, (int, float)):
            return f"{GR}{v}{RS}"
        if v is None:
            return f"{RD}None{RS}"
        return f"{WT}{v}{RS}"

    def dump_block(title, obj):
        """Box + Pretty Inspector für einen Datenblock."""
        print("╔" + "═" * 78 + "╗")
        print("║" + f"{title:^78}" + "║")
        print("╚" + "═" * 78 + "╝")

        if obj is None:
            print(f"{RD}Keine Daten vorhanden{RS}\n")
            return

        if isinstance(obj, list):
            print(f"{CY}Liste mit {len(obj)} Einträgen{RS}")
            if len(obj) > 0:
                print(f"{WT}Beispiel:{RS}")
                print(json.dumps(obj[0], indent=2, ensure_ascii=False))
            print()
            return

        if isinstance(obj, dict):
            for k, v in obj.items():
                print(f"{YE}{k:<30}{RS} → {pretty_value(v)}")
            print()
            return

        print(pretty_value(obj))
        print()

    # --------------------------------------------------------
    # Argumente
    # --------------------------------------------------------
    if len(sys.argv) < 2:
        print("Usage: bebrassie.py [--dump] <round_id>")
        sys.exit(1)

    dump_mode = False
    args = sys.argv[1:]

    if args[0] == "--dump":
        dump_mode = True
        args = args[1:]

    if not args:
        print("Usage: bebrassie.py [--dump] <round_id>")
        sys.exit(1)

    round_id = args[0]

    # --------------------------------------------------------
    # DUMP-MODUS
    # --------------------------------------------------------
    if dump_mode:
        data = fetch_round(round_id)

        dump_block("PLAYED ROUND", data.get("played_round"))
        dump_block("COURSE", data.get("course"))
        dump_block("COURSE TEE", data.get("course_tee"))
        dump_block("COURSE HOLES", data.get("course_holes"))
        dump_block("CLUB MAP", data.get("club_map"))
        dump_block("CLUBS", data.get("clubs"))
        dump_block("SG MAP", data.get("sg_map"))
        dump_block("SHOTS", data.get("shots"))

        print("Dump abgeschlossen.\n")
        sys.exit(0)

    # --------------------------------------------------------
    # NORMALER MODUS
    # --------------------------------------------------------
    main(round_id)


# EOF — BEBRASSIE-FINAL-FRANK (Renderer 3.1.7-split + Heatmaps + Debug + MEN18-SG + dump)

