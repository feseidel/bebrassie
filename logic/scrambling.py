# logic/scrambling.py
from typing import Dict, Any, List, Tuple

def compute_scrambling(
    holes_by_no: Dict[int, Dict[str, Any]],
    shots_by_hole: Dict[int, List[Dict[str, Any]]],
    gir_per_hole: Dict[int, bool]
) -> Tuple[int, int]:
    scrambling_made = 0
    scrambling_chances = 0

    for hn, hole in holes_by_no.items():
        par = hole.get("parMen") or hole.get("parWomen")
        shots = sorted(shots_by_hole.get(hn, []), key=lambda x: x.get("number", 0))
        if not shots:
            continue

        gir = gir_per_hole.get(hn, False)
        if gir:
            continue

        scrambling_chances += 1
        score = len(shots)
        if score <= par:
            scrambling_made += 1

    return scrambling_made, scrambling_chances

