#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import requests

BASE_URL = "https://app.bebrassie.com"
COOKIE_FILE = ".bebrassie_cookie"

__signature__ = "BEBRASSIE-API-FINAL-V16"


class BebrassieAPI:
    def __init__(self, base_url: str = BASE_URL, cookie_path: str = COOKIE_FILE):
        self.base_url = base_url.rstrip("/")
        self.cookie_path = cookie_path
        self.token = self._load_cookie()

    def _load_cookie(self) -> str:
        if not os.path.exists(self.cookie_path):
            raise RuntimeError(f"Cookie-Datei nicht gefunden: {self.cookie_path}")
        with open(self.cookie_path, "r", encoding="utf-8") as f:
            token = f.read().strip()
        if not token:
            raise RuntimeError("Cookie-Datei ist leer")
        return token

    @property
    def _headers(self) -> dict:
        return {"Cookie": f"beBrassieApp={self.token}"}

    def get(self, path: str, params: dict | None = None) -> dict:
        if not path.startswith("/"):
            path = "/" + path
        url = f"{self.base_url}{path}"
        r = requests.get(url, headers=self._headers, params=params or {})
        r.raise_for_status()
        return r.json()

    # ---------------------------------------------------------
    # Round + Course
    # ---------------------------------------------------------

    def get_round(self, round_id: str) -> dict:
        data = self.get(f"/api/v1/PlayedRound/{round_id}").get("data")
        if not data:
            raise RuntimeError(f"Runde nicht gefunden: {round_id}")
        return data

    def get_course(self, course_id: str) -> dict | None:
        if not course_id:
            return None
        data = self.get(f"/api/v1/Course/{course_id}").get("data")
        return data or None

    # ---------------------------------------------------------
    # Club-Map über Courses rekonstruieren
    # ---------------------------------------------------------

    def build_club_map_from_courses(self, course_ids: list[str]) -> dict:
        club_map = {}
        for cid in course_ids:
            course = self.get_course(cid)
            if not course:
                continue
            club_id = course.get("club")
            club_name = course.get("clubName") or course.get("name") or club_id
            if club_id:
                club_map[club_id] = club_name
        return club_map

