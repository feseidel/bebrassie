# util/clubs.py
from typing import Dict, Any, List
import requests
import json

def load_all_clubs(user_id: str, cookies: Dict[str, str]) -> List[Dict[str, Any]]:
    if not user_id:
        return []
    url = "https://app.bebrassie.com/api/v1/Club"
    params = {"query": json.dumps({"user": user_id})}
    resp = requests.get(url, params=params, cookies=cookies)
    if not resp.ok:
        return []
    return resp.json().get("data", [])


def build_club_map(clubs: List[Dict[str, Any]]) -> Dict[str, str]:
    m: Dict[str, str] = {}
    for c in clubs:
        cid = c.get("_id")
        if not cid:
            continue
        shortcut = c.get("clubShortcut", "")
        name = c.get("clubName", "")
        label = f"{shortcut} – {name}".strip(" –")
        m[cid] = label or "Unbekannt"
    return m

