#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: backup_project.py
Version: 1.3.0
Signatur: BEBRASSIE-BACKUP-FRANK
Beschreibung:
    Erstellt ein ZIP-Backup aller projektbezogenen Dateien.
    __pycache__-Verzeichnisse, .pyc-Dateien und __init__.py werden ausgeschlossen.
"""

import os
import uuid
from datetime import datetime
from zipfile import ZipFile, ZIP_DEFLATED

# ------------------------------------------------------------
# KONFIGURATION
# ------------------------------------------------------------

PROJECT_ITEMS = [
    "bebrassie.py",
    "fetch_round.py",
    "renderer",
    "logic",
    "util",
]

BACKUP_ROOT = "backups"


# ------------------------------------------------------------
# FUNKTIONEN
# ------------------------------------------------------------

def ensure_dir(path: str) -> None:
    if not os.path.exists(path):
        os.makedirs(path)


def generate_backup_id() -> str:
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    uid = uuid.uuid4().hex[:8]
    return f"{ts}-{uid}"


def collect_items(items):
    collected = []
    for item in items:
        if os.path.exists(item):
            collected.append(item)
    return collected


def zip_items(zip_path: str, items):
    """Packt alle Projektdateien direkt in ein ZIP, ohne __pycache__ und ohne __init__.py."""
    with ZipFile(zip_path, "w", ZIP_DEFLATED) as z:
        for item in items:
            if os.path.isfile(item):
                if item.endswith(".pyc"):
                    continue
                if os.path.basename(item) == "__init__.py":
                    continue
                z.write(item, arcname=item)
            else:
                for root, dirs, files in os.walk(item):
                    # __pycache__-Ordner ignorieren
                    dirs[:] = [d for d in dirs if d != "__pycache__"]

                    for f in files:
                        if f.endswith(".pyc"):
                            continue
                        if f == "__init__.py":
                            continue

                        full_path = os.path.join(root, f)
                        arcname = full_path
                        z.write(full_path, arcname=arcname)


# ------------------------------------------------------------
# HAUPTPROGRAMM
# ------------------------------------------------------------

def main():
    ensure_dir(BACKUP_ROOT)

    backup_id = generate_backup_id()
    zip_path = os.path.join(BACKUP_ROOT, f"{backup_id}.zip")

    print(f"Backup-ID: {backup_id}")

    items = collect_items(PROJECT_ITEMS)
    if not items:
        print("Keine Projektdateien gefunden.")
        return

    print("Sichere folgende Elemente:")
    for i in items:
        print("  -", i)

    zip_items(zip_path, items)

    print(f"\nBackup erfolgreich erstellt:")
    print(f"ZIP-Datei: {zip_path}")


if __name__ == "__main__":
    main()

# EOF — BEBRASSIE-BACKUP-FRANK

