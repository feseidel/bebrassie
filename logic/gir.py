# logic/gir.py
from typing import Dict, Any, List, Tuple

def compute_gir(
    holes_by_no: Dict[int, Dict[str, Any]],
    shots_by_hole: Dict[int, List[Dict[str, Any]]]
) -> Tuple[int, int, Dict[int, bool]]:
    gir_hits = 0
    total_holes = len(holes_by_no)
    per_hole: Dict[int, bool] = {}

    for hn, hole in holes_by_no.items():
        par = hole.get("parMen") or hole.get("parWomen")
        shots = sorted(shots_by_hole.get(hn, []), key=lambda x: x.get("number", 0))
        if not shots:
            per_hole[hn] = False
            continue

        gir_shot_number = par - 3
        gir = False
        for s in shots:
            if s.get("shotTo") == "green" and s.get("number") == gir_shot_number:
                gir = True
                break

        per_hole[hn] = gir
        if gir:
            gir_hits += 1

    return gir_hits, total_holes, per_hole

