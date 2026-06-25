# cluster_utils.py
# Version: 1.0 – Frank Ultra-Precision Cluster Engine
# Width: 120 chars, Height: 40 lines, Symbols: ▲ ■ ◆ ● ▣ △ □
# ENDE-Zeile am Ende

import math
from typing import List, Dict, Any, Tuple
import random


# ------------------------------------------------------------
# SYMBOL-SET (max 7 Cluster)
# ------------------------------------------------------------
CLUSTER_SYMBOLS = ["▲", "■", "◆", "●", "▣", "△", "□"]


# ------------------------------------------------------------
# Hilfsfunktionen
# ------------------------------------------------------------
def normalize(value: float, min_v: float, max_v: float) -> float:
    if max_v == min_v:
        return 0.0
    return (value - min_v) / (max_v - min_v)


def vector_distance(a: List[float], b: List[float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


# ------------------------------------------------------------
# Mini-K-Means (ohne numpy, ohne sklearn)
# ------------------------------------------------------------
def kmeans(points: List[List[float]], k: int, iterations: int = 20):
    if k <= 0:
        k = 1
    if k > len(points):
        k = len(points)

    # zufällige Startzentren
    centers = random.sample(points, k)

    for _ in range(iterations):
        clusters = [[] for _ in range(k)]

        # zuordnen
        for p in points:
            dists = [vector_distance(p, c) for c in centers]
            idx = dists.index(min(dists))
            clusters[idx].append(p)

        # neue Zentren
        new_centers = []
        for c in clusters:
            if not c:
                new_centers.append(random.choice(points))
            else:
                dim = len(c[0])
                new_centers.append([sum(p[i] for p in c) / len(c) for i in range(dim)])

        centers = new_centers

    return clusters, centers


# ------------------------------------------------------------
# Automatische Cluster-Anzahl (Elbow-Light)
# ------------------------------------------------------------
def auto_cluster_count(points: List[List[float]], max_k: int = 7) -> int:
    if len(points) <= 2:
        return 1

    distortions = []
    for k in range(1, min(max_k, len(points)) + 1):
        clusters, centers = kmeans(points, k)
        dist = 0.0
        for ci, c in enumerate(clusters):
            for p in c:
                dist += vector_distance(p, centers[ci])
        distortions.append(dist)

    # "Elbow" = größte relative Verbesserung
    best_k = 1
    best_gain = 0.0

    for i in range(1, len(distortions)):
        gain = distortions[i - 1] - distortions[i]
        if gain > best_gain:
            best_gain = gain
            best_k = i + 1

    return best_k


# ------------------------------------------------------------
# Feature-Extraktion pro Bereich
# ------------------------------------------------------------
def extract_features_tee(shots: List[Dict[str, Any]]) -> List[List[float]]:
    xs = [s.get("deviation", {}).get("xDeviation", 0.0) for s in shots]
    ys = [s.get("deviation", {}).get("yDeviation", 0.0) for s in shots]
    sgs = [float(s.get("strokesGained", {}).get("MEN18", 0.0)) for s in shots]

    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    min_sg, max_sg = min(sgs), max(sgs)

    features = []
    for s in shots:
        x = normalize(s.get("deviation", {}).get("xDeviation", 0.0), min_x, max_x)
        y = normalize(s.get("deviation", {}).get("yDeviation", 0.0), min_y, max_y)
        sg = normalize(float(s.get("strokesGained", {}).get("MEN18", 0.0)), min_sg, max_sg)
        features.append([x, y, sg])

    return features


def extract_features_approach(shots: List[Dict[str, Any]]) -> List[List[float]]:
    dists = [float(s.get("remainingDistance", 0.0)) for s in shots]
    xs = [s.get("deviation", {}).get("xDeviation", 0.0) for s in shots]
    sgs = [float(s.get("strokesGained", {}).get("MEN18", 0.0)) for s in shots]

    min_d, max_d = min(dists), max(dists)
    min_x, max_x = min(xs), max(xs)
    min_sg, max_sg = min(sgs), max(sgs)

    features = []
    for s in shots:
        d = normalize(float(s.get("remainingDistance", 0.0)), min_d, max_d)
        x = normalize(s.get("deviation", {}).get("xDeviation", 0.0), min_x, max_x)
        sg = normalize(float(s.get("strokesGained", {}).get("MEN18", 0.0)), min_sg, max_sg)
        features.append([d, x, sg])

    return features


def extract_features_short(shots: List[Dict[str, Any]]) -> List[List[float]]:
    dists = [float(s.get("remainingDistance", 0.0)) for s in shots]
    sgs = [float(s.get("strokesGained", {}).get("MEN18", 0.0)) for s in shots]

    min_d, max_d = min(dists), max(dists)
    min_sg, max_sg = min(sgs), max(sgs)

    features = []
    for s in shots:
        d = normalize(float(s.get("remainingDistance", 0.0)), min_d, max_d)
        sg = normalize(float(s.get("strokesGained", {}).get("MEN18", 0.0)), min_sg, max_sg)
        features.append([d, sg])

    return features


def extract_features_putt(shots: List[Dict[str, Any]]) -> List[List[float]]:
    dists = [float(s.get("remainingDistance", 0.0)) for s in shots]
    sgs = [float(s.get("strokesGained", {}).get("MEN18", 0.0)) for s in shots]

    min_d, max_d = min(dists), max(dists)
    min_sg, max_sg = min(sgs), max(sgs)

    features = []
    for s in shots:
        d = normalize(float(s.get("remainingDistance", 0.0)), min_d, max_d)
        sg = normalize(float(s.get("strokesGained", {}).get("MEN18", 0.0)), min_sg, max_sg)
        features.append([d, sg])

    return features


# ------------------------------------------------------------
# Cluster-Benennung (ultra-präzise)
# ------------------------------------------------------------
def name_cluster(shots: List[Dict[str, Any]]) -> str:
    if not shots:
        return "Leer"

    avg_x = sum(s.get("deviation", {}).get("xDeviation", 0.0) for s in shots) / len(shots)
    avg_y = sum(s.get("deviation", {}).get("yDeviation", 0.0) for s in shots) / len(shots)
    avg_d = sum(float(s.get("remainingDistance", 0.0)) for s in shots) / len(shots)
    avg_sg = sum(float(s.get("strokesGained", {}).get("MEN18", 0.0)) for s in shots) / len(shots)

    return f"xDev {avg_x:+.1f}, yDev {avg_y:+.1f}, Dist {avg_d:.1f}, SG {avg_sg:+.2f}"


# ------------------------------------------------------------
# Hauptfunktion: Cluster berechnen
# ------------------------------------------------------------
def compute_clusters(shots: List[Dict[str, Any]], feature_fn):
    if not shots:
        return []

    features = feature_fn(shots)
    k = auto_cluster_count(features, max_k=len(CLUSTER_SYMBOLS))
    clusters, centers = kmeans(features, k)

    result = []
    for idx, c in enumerate(clusters):
        if not c:
            continue

        # Shots extrahieren
        shot_group = [shots[features.index(p)] for p in c]

        result.append({
            "symbol": CLUSTER_SYMBOLS[idx],
            "name": name_cluster(shot_group),
            "shots": shot_group,
        })

    return result

# ENDE-ZEILE

