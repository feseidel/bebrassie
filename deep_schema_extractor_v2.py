#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
deep_schema_extractor_v2.py
Erweitertes Schema-Tool:
- zeigt alle Felder
- zeigt Beispielwerte
- erkennt optionale Felder
- erkennt Listen
- erkennt Datentypen
"""

import json
from typing import Any, Dict, List, Set


def extract_schema(obj: Any, prefix: str = "", schema=None, examples=None):
    if schema is None:
        schema = {}
    if examples is None:
        examples = {}

    if isinstance(obj, dict):
        for key, value in obj.items():
            path = f"{prefix}.{key}" if prefix else key
            schema.setdefault(path, set()).add(type(value).__name__)
            examples.setdefault(path, []).append(value)
            extract_schema(value, path, schema, examples)

    elif isinstance(obj, list):
        path = f"{prefix}[]"
        schema.setdefault(path, set()).add("list")
        examples.setdefault(path, []).append(f"len={len(obj)}")

        for item in obj:
            extract_schema(item, path, schema, examples)

    else:
        schema.setdefault(prefix, set()).add(type(obj).__name__)
        examples.setdefault(prefix, []).append(obj)

    return schema, examples


def print_schema(schema: Dict[str, Set[str]], examples: Dict[str, List[Any]]):
    print("\n=== BEBRASSIE DATEN-SCHEMA (mit Beispielwerten) ===\n")

    for path in sorted(schema.keys()):
        types = ", ".join(sorted(schema[path]))
        ex = examples.get(path, [])
        ex_clean = []

        for e in ex[:3]:  # max 3 Beispielwerte
            if isinstance(e, (dict, list)):
                ex_clean.append(f"{type(e).__name__}")
            else:
                ex_clean.append(str(e))

        print(f"{path:60} -> {types:20} Beispiel: {ex_clean}")

    print("\n=== ENDE ===\n")


def main():
    from fetch_round import fetch_round
    import sys

    if len(sys.argv) < 2:
        print("Usage: deep_schema_extractor_v2.py <round_id>")
        sys.exit(1)

    round_id = sys.argv[1]
    data = fetch_round(round_id)

    schema, examples = extract_schema(data)
    print_schema(schema, examples)

    with open("schema_dump_v2.json", "w", encoding="utf-8") as f:
        json.dump({"schema": schema, "examples": examples}, f, indent=2)

    print("Schema wurde in schema_dump_v2.json gespeichert.")


if __name__ == "__main__":
    main()

