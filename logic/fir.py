# logic/fir.py
from typing import Dict, Any, List, Tuple

def compute_fir(
    holes_by_no: Dict[int, Dict[str, Any]],
    shots_by_hole: Dict[int, List[Dict[str, Any]]]
) -> Tuple[int, int, Dict[int, str]]:
    fir_hits = 0
    fir_possible = 0
    per_hole: Dict[int, str] = {}

    for hn, hole in holes_by_no.items():
        par = hole.get("parMen") or hole.get("parWomen")
        shots = sorted(shots_by_hole.get(hn, []), key=lambda x: x.get("number", 0))
        if not shots:
            per_hole[hn] = "-"
            continue

        if par == 3:
            per_hole[hn] = "-"
            continue

        fir_possible += 1
        first = shots[0]
        if first.get("shotTo") == "fairway":
            fir_hits += 1
            per_hole[hn] = "✓"
        else:
            per_hole[hn] = "✗"

    return fir_hits, fir_possible, per_hole

