"""
Standalone script — run this in a separate terminal.
Generates fake IoT sensor events and POSTs them to the FastAPI backend.

Usage:
    python sensor_generator.py
"""

import time
import random
import httpx
from datetime import datetime, timezone
from src.core.config import settings
from src.core.constants import MACHINES, SENSOR_TYPES, NORMAL_RANGES, FAULT_RANGES
from src.core.logging_config import setup_logging, get_logger

setup_logging()
logger = get_logger("generator")

UNITS = {
    "temperature": "°C",
    "pressure":    " bar",
    "vibration":   " mm/s",
}

API_URL = f"http://127.0.0.1:{settings.app_port}/api/ingest"


def generate_value(sensor_type: str, inject_fault: bool) -> float:
    range_ = FAULT_RANGES[sensor_type] if inject_fault else NORMAL_RANGES[sensor_type]
    return round(random.uniform(*range_), 4)


def run():
    logger.info(f"Generator started — sending to {API_URL}")
    logger.info(f"Fault probability: {settings.fault_probability * 100:.0f}%")
    logger.info(f"Interval: {settings.generator_interval}s")

    with httpx.Client(timeout=5.0) as client:
        while True:
            for machine_id in MACHINES:
                sensor_type  = SENSOR_TYPES[machine_id]
                inject_fault = random.random() < settings.fault_probability
                value        = generate_value(sensor_type, inject_fault)

                payload = {
                    "machine_id":  machine_id,
                    "sensor_type": sensor_type,
                    "value":       value,
                    "unit":        UNITS[sensor_type],
                    "timestamp":   datetime.now(timezone.utc).isoformat(),
                }

                try:
                    resp = client.post(API_URL, json=payload)
                    status = "FAULT" if inject_fault else "ok"
                    logger.info(
                        f"[{status}] {machine_id} - {sensor_type} = {value}"
                        f"{UNITS[sensor_type]} -> HTTP {resp.status_code}"
                    )
                except httpx.ConnectError:
                    logger.error("Cannot reach API — is the server running?")
                except Exception as exc:
                    logger.error(f"Send failed: {exc}")

            time.sleep(settings.generator_interval)


if __name__ == "__main__":
    run()