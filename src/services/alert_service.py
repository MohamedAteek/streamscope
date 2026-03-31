"""
Alert service — logs and stores anomaly/warning events.
"""
from datetime import datetime, timezone
from src.core import state
from src.core.logging_config import get_logger

logger = get_logger(__name__)


async def fire_alert(event: dict) -> None:
    alert = {
        "machine_id":  event["machine_id"],
        "sensor_type": event["sensor_type"],
        "value":       event["value"],
        "unit":        event.get("unit", ""),
        "severity":    event["severity"],
        "is_anomaly":  event["is_anomaly"],
        "zscore":      event["zscore"],
        "timestamp":   event["timestamp"],
        "message":     _build_message(event),
    }
    state.push_alert(alert)
    logger.warning(
        f"ALERT [{alert['severity'].upper()}] "
        f"{alert['machine_id']} · {alert['sensor_type']} = {alert['value']} "
        f"(z={alert['zscore']})"
    )


def _build_message(event: dict) -> str:
    severity = event["severity"].upper()
    machine  = event["machine_id"].replace("_", " ").title()
    sensor   = event["sensor_type"]
    value    = event["value"]
    unit     = event.get("unit", "")
    zscore   = event["zscore"]

    if event["is_anomaly"] and event["severity"] == "critical":
        return (
            f"[{severity}] {machine}: {sensor} = {value}{unit} — "
            f"Isolation Forest flagged anomaly (z={zscore})"
        )
    elif event["severity"] == "critical":
        return f"[{severity}] {machine}: {sensor} = {value}{unit} is critically out of range (z={zscore})"
    else:
        return f"[{severity}] {machine}: {sensor} = {value}{unit} elevated (z={zscore})"