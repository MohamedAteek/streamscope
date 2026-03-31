import numpy as np
from collections import deque


def rolling_mean(window: deque) -> float:
    if not window:
        return 0.0
    return round(float(np.mean(list(window))), 4)


def rolling_std(window: deque) -> float:
    if len(window) < 2:
        return 0.0
    return round(float(np.std(list(window))), 4)


def rolling_min(window: deque) -> float:
    if not window:
        return 0.0
    return round(float(np.min(list(window))), 4)


def rolling_max(window: deque) -> float:
    if not window:
        return 0.0
    return round(float(np.max(list(window))), 4)


def compute_stats(window: deque) -> dict:
    return {
        "mean": rolling_mean(window),
        "std":  rolling_std(window),
        "min":  rolling_min(window),
        "max":  rolling_max(window),
        "count": len(window),
    }