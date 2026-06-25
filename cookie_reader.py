import os
import sqlite3
import json
from pathlib import Path

COOKIE_NAME = "beBrassieApp"
OUTPUT_FILE = Path.home() / ".bebrassie_cookie"


def find_firefox_cookie_db():
    """
    Sucht die Firefox-Cookie-Datenbank im Benutzerprofil.
    """
    firefox_dir = Path.home() / ".mozilla/firefox"

    if not firefox_dir.exists():
        raise Exception("Firefox-Profilordner nicht gefunden.")

    # Alle Profile durchsuchen
    for entry in firefox_dir.iterdir():
        if entry.is_dir() and entry.name.endswith(".default-release"):
            cookie_db = entry / "cookies.sqlite"
            if cookie_db.exists():
                return cookie_db

    raise Exception("Keine cookies.sqlite gefunden.")


def read_cookie():
    """
    Liest das beBrassieApp-Cookie aus der Firefox-Datenbank.
    """
    db_path = find_firefox_cookie_db()

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT value FROM moz_cookies WHERE name=? AND host LIKE '%bebrassie.com%'",
        (COOKIE_NAME,)
    )

    row = cursor.fetchone()
    conn.close()

    if not row:
        raise Exception(f"Cookie '{COOKIE_NAME}' nicht gefunden.")

    return row[0]


def save_cookie(cookie_value):
    """
    Speichert das Cookie in ~/.bebrassie_cookie
    """
    OUTPUT_FILE.write_text(cookie_value)
    print(f"Cookie gespeichert in {OUTPUT_FILE}")


if __name__ == "__main__":
    print("Lese Firefox-Cookie…")
    cookie = read_cookie()
    save_cookie(cookie)
    print("Fertig.")
