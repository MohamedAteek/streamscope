from collections import deque
from typing import Any
from src.core.config import settings
from src.core.constants import MACHINES

# One ring buffer per machine — holds last N enriched events
_buffers: dict[str, deque] = {
    machine: deque(maxlen=settings.buffer_size) for machine in MACHINES
}

# Connected WebSocket clients
_ws_clients: set = set()

# Running alert log (most recent 100)
_alerts: deque = deque(maxlen=100)


def push_event(machine_id: str, event: dict[str, Any]) -> None:
    if machine_id in _buffers:
        _buffers[machine_id].append(event)


def get_events(machine_id: str, limit: int = 60) -> list[dict]:
    buf = _buffers.get(machine_id, deque())
    events = list(buf)
    return events[-limit:] if limit else events


def get_all_latest() -> dict[str, dict | None]:
    return {
        machine: _buffers[machine][-1] if _buffers[machine] else None
        for machine in MACHINES
    }


def push_alert(alert: dict[str, Any]) -> None:
    _alerts.append(alert)


def get_alerts(limit: int = 20) -> list[dict]:
    alerts = list(_alerts)
    return alerts[-limit:]


def register_ws_client(ws) -> None:
    _ws_clients.add(ws)


def unregister_ws_client(ws) -> None:
    _ws_clients.discard(ws)


def get_ws_clients() -> set:
    return _ws_clients