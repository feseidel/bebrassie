#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Datei: test_shots.py
Version: 1.0.0
Signatur: BEBRASSIE-SHOTS-TEST-FRANK
"""

from renderer.shots import render_shots


# ---------------------------------------------------------
# Dummy-Testdaten
# ---------------------------------------------------------

TEST_SHOTS = [
    {
        "club": "Driver",
        "shot_type": "Drive",
        "lie": "Tee",
        "distance": 235,
        "elevation": +2.0,
        "sg": +0.25,
        "target": "Fairway",
        "proximity": None,
    },
    {
        "club": "7 Iron",
        "shot_type": "Approach",
        "lie": "Fairway",
        "distance": 145,
        "elevation": -1.0,
        "sg": -0.10,
        "target": "Green",
        "proximity": 12.5,
    },
    {
        "club": "SW",
        "shot_type": "Pitch",
        "lie": "Rough",
        "distance": 35,
        "elevation": 0.0,
        "sg": +0.05,
        "target": "Pin",
        "proximity": 3.2,
    },
    {
        "club": "Putter",
        "shot_type": "Putt",
        "lie": "Green",
        "distance": 8,
        "elevation": 0.0,
        "sg": -0.02,
        "target": "Hole",
        "proximity": 0.0,
    },
]


# ---------------------------------------------------------
# Testlauf
# ---------------------------------------------------------

if __name__ == "__main__":
    output = render_shots(TEST_SHOTS)
    print(output)

# =====================================================================
# EOF – Datei vollständig
# =====================================================================

