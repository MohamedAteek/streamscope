"""
Ingest pipeline: validate → analyze → store → broadcast.
"""
import json
from datetime import datetime, timezone

from src.core import state
from src.core.logging_config import get_logger
from src.services import analysis_service, alert_service

logger = get_logger(__name__)


async def process_event(raw: dict) -> dict:
    """
    Enrich a raw sensor event with ML analysis, store it,
    trigger alerts if needed, and broadcast to WebSocket clients.
    """
    machine_id  = raw["machine_id"]
    sensor_type = raw["sensor_type"]
    value       = float(raw["value"])

    # ML analysis
    analysis = analysis_service.analyze(machine_id, value)

    # Build enriched event
    event = {
        "machine_id":    machine_id,
        "sensor_type":   sensor_type,
        "value":         round(value, 4),
        "unit":          raw.get("unit", ""),
        "timestamp":     raw.get("timestamp", datetime.now(timezone.utc).isoformat()),
        "severity":      analysis["severity"],
        "zscore":        analysis["zscore"],
        "is_anomaly":    analysis["is_anomaly"],
        "anomaly_score": analysis["anomaly_score"],
    }

    # Persist to ring buffer
    state.push_event(machine_id, event)

    # Fire alert if needed
    if analysis["severity"] in ("warning", "critical") or analysis["is_anomaly"]:
        await alert_service.fire_alert(event)

    # Broadcast to all connected WebSocket clients
    await _broadcast(event)

    return event


async def _broadcast(event: dict) -> None:
    clients = state.get_ws_clients()
    if not clients:
        return

    payload = json.dumps(event)
    dead = set()

    for ws in clients:
        try:
            await ws.send_text(payload)
        except Exception:
            dead.add(ws)

    for ws in dead:
        state.unregister_ws_client(ws)