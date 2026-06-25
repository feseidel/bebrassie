#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Heatmap Utilities – zentrale Logik für alle Heatmaps
Version: 1.0
Signatur: HEATMAP-UTILS-FRANK
"""

from util.colors import BRIGHT_RED, BRIGHT_GREEN, BRIGHT_WHITE, RESET


def color_sg(value: float) -> str:
    """Färbt SG-Werte: positiv = grün, negativ = rot, neutral = weiß."""
    if value > 0.01:
        return BRIGHT_GREEN
    elif value < -0.01:
        return BRIGHT_RED
    return BRIGHT_WHITE


def make_bar(value: float, max_len: int = 12) -> str:
    """ASCII-Balken proportional zur Intensität."""
    v = abs(value)
    length = min(max_len, int(v * max_len))
    return "█" * length if length > 0 else ""


# Distanz-Buckets für Approach
APPROACH_BUCKETS = [
    (229, 9999, "229+ m"),
    (192, 229, "192–229 m"),
    (155, 192, "155–192 m"),
    (119, 155, "119–155 m"),
    (82, 119, "82–119 m"),
    (46, 82, "46–82 m"),
]

# Short Game Buckets
SHORT_BUCKETS = [
    (0, 10, "0–10 m"),
    (10, 20, "10–20 m"),
    (20, 30, "20–30 m"),
    (30, 46, "30–46 m"),
]

# Putt Buckets
PUTT_BUCKETS = [
    (0, 1, "0–1 m"),
    (1, 2, "1–2 m"),
    (2, 3, "2–3 m"),
    (3, 5, "3–5 m"),
    (5, 10, "5–10 m"),
    (10, 20, "10–20 m"),
    (20, 999, "20+ m"),
]


def aggregate_sg(shots, bucket_def, key_distance):
    """Aggregiert SG pro Distanz-Bucket."""
    result = []

    for low, high, label in bucket_def:
        sg_sum = 0.0
        count = 0

        for s in shots:
            dist = s.get(key_distance)
            if dist is None:
                continue

            if low <= dist < high:
                sg_sum += s.get("sg", 0.0)
                count += 1

        avg = sg_sum / count if count else 0.0
        result.append((label, count, sg_sum, avg))

    return result


# EOF — HEATMAP-UTILS-FRANK

