# cluster_ascii.py
# Version: 1.0 – Frank Ultra-Precision Cluster ASCII Renderer
# Width: 120 chars, Height: 40 lines, Symbols: ▲ ■ ◆ ● ▣ △ □
# ENDE-Zeile am Ende

from typing import List, Dict, Any
import math


PLOT_WIDTH = 120
PLOT_HEIGHT = 40


# ------------------------------------------------------------
# Hilfsfunktion: leeres Raster erzeugen
# ------------------------------------------------------------
def empty_grid(width=PLOT_WIDTH, height=PLOT_HEIGHT):
    return [[" " for _ in range(width)] for _ in range(height)]


# ------------------------------------------------------------
# Punkt in Raster setzen
# ------------------------------------------------------------
def put_point(grid, x, y, symbol):
    h = len(grid)
    w = len(grid[0])

    if 0 <= x < w and 0 <= y < h:
        grid[y][x] = symbol


# ------------------------------------------------------------
# Raster drucken
# ------------------------------------------------------------
def render_grid(grid):
    for row in grid:
        print("".join(row))


# ------------------------------------------------------------
# Tee-Scatter (xDeviation vs yDeviation)
# ------------------------------------------------------------
def render_tee_cluster_ascii(clusters: List[Dict[str, Any]]):
    print("TEE – CLUSTER (xDev vs yDev)")
    print()

    # Wertebereich bestimmen
    xs = []
    ys = []
    for c in clusters:
        for s in c["shots"]:
            xs.append(s.get("deviation", {}).get("xDeviation", 0.0))
            ys.append(s.get("deviation", {}).get("yDeviation", 0.0))

    if not xs or not ys:
        print("Keine Daten.")
        return

    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    grid = empty_grid()

    # Punkte setzen
    for c in clusters:
        sym = c["symbol"]
        for s in c["shots"]:
            x = s.get("deviation", {}).get("xDeviation", 0.0)
            y = s.get("deviation", {}).get("yDeviation", 0.0)

            # Normierung auf Raster
            gx = int((x - min_x) / (max_x - min_x + 1e-9) * (PLOT_WIDTH - 1))
            gy = int((1 - (y - min_y) / (max_y - min_y + 1e-9)) * (PLOT_HEIGHT - 1))

            put_point(grid, gx, gy, sym)

    render_grid(grid)
    print()

    # Legende
    print("Legende:")
    for c in clusters:
        print(f"  {c['symbol']}  {c['name']}  (Shots: {len(c['shots'])})")
    print()


# ------------------------------------------------------------
# Approach-Deviation-Plot (Distanz vs xDeviation)
# ------------------------------------------------------------
def render_approach_cluster_ascii(clusters: List[Dict[str, Any]]):
    print("APPROACH – CLUSTER (Distanz vs xDev)")
    print()

    dists = []
    xs = []
    for c in clusters:
        for s in c["shots"]:
            dists.append(float(s.get("remainingDistance", 0.0)))
            xs.append(s.get("deviation", {}).get("xDeviation", 0.0))

    if not dists or not xs:
        print("Keine Daten.")
        return

    min_d, max_d = min(dists), max(dists)
    min_x, max_x = min(xs), max(xs)

    grid = empty_grid()

    for c in clusters:
        sym = c["symbol"]
        for s in c["shots"]:
            d = float(s.get("remainingDistance", 0.0))
            x = s.get("deviation", {}).get("xDeviation", 0.0)

            gx = int((d - min_d) / (max_d - min_d + 1e-9) * (PLOT_WIDTH - 1))
            gy = int((1 - (x - min_x) / (max_x - min_x + 1e-9)) * (PLOT_HEIGHT - 1))

            put_point(grid, gx, gy, sym)

    render_grid(grid)
    print()

    print("Legende:")
    for c in clusters:
        print(f"  {c['symbol']}  {c['name']}  (Shots: {len(c['shots'])})")
    print()


# ------------------------------------------------------------
# Short Game – Roll-Plot (Distanz vs SG)
# ------------------------------------------------------------
def render_short_cluster_ascii(clusters: List[Dict[str, Any]]):
    print("SHORT GAME – CLUSTER (Distanz vs SG)")
    print()

    dists = []
    sgs = []
    for c in clusters:
        for s in c["shots"]:
            dists.append(float(s.get("remainingDistance", 0.0)))
            sgs.append(float(s.get("strokesGained", {}).get("MEN18", 0.0)))

    if not dists or not sgs:
        print("Keine Daten.")
        return

    min_d, max_d = min(dists), max(dists)
    min_sg, max_sg = min(sgs), max(sgs)

    grid = empty_grid()

    for c in clusters:
        sym = c["symbol"]
        for s in c["shots"]:
            d = float(s.get("remainingDistance", 0.0))
            sg = float(s.get("strokesGained", {}).get("MEN18", 0.0))

            gx = int((d - min_d) / (max_d - min_d + 1e-9) * (PLOT_WIDTH - 1))
            gy = int((1 - (sg - min_sg) / (max_sg - min_sg + 1e-9)) * (PLOT_HEIGHT - 1))

            put_point(grid, gx, gy, sym)

    render_grid(grid)
    print()

    print("Legende:")
    for c in clusters:
        print(f"  {c['symbol']}  {c['name']}  (Shots: {len(c['shots'])})")
    print()


# ------------------------------------------------------------
# Putt – Tempo-Plot (Distanz vs SG)
# ------------------------------------------------------------
def render_putt_cluster_ascii(clusters: List[Dict[str, Any]]):
    print("PUTT – CLUSTER (Distanz vs SG)")
    print()

    dists = []
    sgs = []
    for c in clusters:
        for s in c["shots"]:
            dists.append(float(s.get("remainingDistance", 0.0)))
            sgs.append(float(s.get("strokesGained", {}).get("MEN18", 0.0)))

    if not dists or not sgs:
        print("Keine Daten.")
        return

    min_d, max_d = min(dists), max(dists)
    min_sg, max_sg = min(sgs), max(sgs)

    grid = empty_grid()

    for c in clusters:
        sym = c["symbol"]
        for s in c["shots"]:
            d = float(s.get("remainingDistance", 0.0))
            sg = float(s.get("strokesGained", {}).get("MEN18", 0.0))

            gx = int((d - min_d) / (max_d - min_d + 1e-9) * (PLOT_WIDTH - 1))
            gy = int((1 - (sg - min_sg) / (max_sg - min_sg + 1e-9)) * (PLOT_HEIGHT - 1))

            put_point(grid, gx, gy, sym)

    render_grid(grid)
    print()

    print("Legende:")
    for c in clusters:
        print(f"  {c['symbol']}  {c['name']}  (Shots: {len(c['shots'])})")
    print()


# ENDE-ZEILE

