"""
Real-time anomaly detection and severity classification.

Two-stage pipeline per event:
  1. Z-score against the machine's rolling window  →  severity label
  2. Isolation Forest (online warm-start)          →  anomaly score (-1 / 1)

Both models are per-machine and update incrementally — no batch retraining needed.
"""

import numpy as np
from collections import deque
from sklearn.ensemble import IsolationForest

from src.core.constants import MACHINES, Z_WARN, Z_CRITICAL, Severity
from src.core.logging_config import get_logger

logger = get_logger(__name__)

# Minimum readings before ML model activates
_WARMUP = 30

# Rolling window for Z-score (last N readings)
_WINDOW = 60

# Per-machine rolling value window
_windows: dict[str, deque] = {m: deque(maxlen=_WINDOW) for m in MACHINES}

# Per-machine Isolation Forest (retrained every 50 events after warmup)
_models: dict[str, IsolationForest | None] = {m: None for m in MACHINES}
_event_counts: dict[str, int] = {m: 0 for m in MACHINES}
_RETRAIN_EVERY = 50


def _get_zscore(machine_id: str, value: float) -> float:
    window = list(_windows[machine_id])
    if len(window) < 5:
        return 0.0
    mean = np.mean(window)
    std  = np.std(window)
    if std == 0:
        return 0.0
    return abs((value - mean) / std)


def _get_severity(zscore: float) -> Severity:
    if zscore >= Z_CRITICAL:
        return Severity.CRITICAL
    if zscore >= Z_WARN:
        return Severity.WARNING
    return Severity.NORMAL


def _maybe_retrain(machine_id: str) -> None:
    window = list(_windows[machine_id])
    if len(window) < _WARMUP:
        return
    count = _event_counts[machine_id]
    if count % _RETRAIN_EVERY == 0:
        X = np.array(window).reshape(-1, 1)
        model = IsolationForest(
            n_estimators=50,
            contamination=0.05,
            random_state=42,
            n_jobs=1,
        )
        model.fit(X)
        _models[machine_id] = model
        logger.debug(f"Retrained IsolationForest for {machine_id} on {len(window)} samples")


def analyze(machine_id: str, value: float) -> dict:
    """
    Analyze a single sensor reading.
    Returns a dict with zscore, severity, is_anomaly, anomaly_score.
    """
    _windows[machine_id].append(value)
    _event_counts[machine_id] += 1

    zscore   = _get_zscore(machine_id, value)
    severity = _get_severity(zscore)

    # Isolation Forest
    _maybe_retrain(machine_id)
    model = _models[machine_id]
    is_anomaly    = False
    anomaly_score = 0.0

    if model is not None:
        score = model.decision_function([[value]])[0]
        pred  = model.predict([[value]])[0]
        is_anomaly    = bool(pred == -1)
        anomaly_score = round(float(score), 4)

    return {
        "zscore":        round(zscore, 3),
        "severity":      severity.value,
        "is_anomaly":    is_anomaly,
        "anomaly_score": anomaly_score,
    }