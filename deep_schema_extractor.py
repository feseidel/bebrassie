#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
deep_schema_extractor.py
Erzeugt eine vollständige Feldliste aller BeBrassie-Datenstrukturen.
"""

import json
from typing import Any, Dict, List, Set, Tuple


def extract_schema(obj: Any, prefix: str = "", schema: Dict[str, Set[str]] = None):
    if schema is None:
        schema = {}

    if isinstance(obj, dict):
        for key, value in obj.items():
            path = f"{prefix}.{key}" if prefix else key
            schema.setdefault(path, set()).add(type(value).__name__)
            extract_schema(value, path, schema)

    elif isinstance(obj, list):
        path = f"{prefix}[]"
        schema.setdefault(path, set()).add("list")

        for item in obj:
            extract_schema(item, path, schema)

    else:
        # primitive
        schema.setdefault(prefix, set()).add(type(obj).__name__)

    return schema


def print_schema(schema: Dict[str, Set[str]]):
    print("\n=== BEBRASSIE DATEN-SCHEMA ===\n")
    for path in sorted(schema.keys()):
        types = ", ".join(sorted(schema[path]))
        print(f"{path:60}  ->  {types}")
    print("\n=== ENDE ===\n")


def main():
    from fetch_round import fetch_round

    import sys
    if len(sys.argv) < 2:
        print("Usage: deep_schema_extractor.py <round_id>")
        sys.exit(1)

    round_id = sys.argv[1]
    data = fetch_round(round_id)

    schema = extract_schema(data)
    print_schema(schema)

    # Optional: JSON speichern
    with open("schema_dump.json", "w", encoding="utf-8") as f:
        json.dump({k: list(v) for k, v in schema.items()}, f, indent=2)

    print("Schema wurde in schema_dump.json gespeichert.")


if __name__ == "__main__":
    main()

