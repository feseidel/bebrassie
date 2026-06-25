# util/geo.py
from math import radians, sin, cos, sqrt, atan2
from typing import Tuple

def haversine(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
    ...

def wind_direction(deg: float) -> str:
    dirs = ["N", "NO", "O", "SO", "S", "SW", "W", "NW"]
    ix = int((deg + 22.5) // 45) % 8
    return dirs[ix]

