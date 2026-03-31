from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, field_validator

from src.core.constants import MACHINES, SENSOR_TYPES
from src.core.logging_config import get_logger
from src.services import ingest_service

router = APIRouter(prefix="/api", tags=["ingest"])
logger = get_logger(__name__)


class SensorEvent(BaseModel):
    machine_id:  str
    sensor_type: str
    value:       float
    unit:        str = ""
    timestamp:   str = ""

    @field_validator("machine_id")
    @classmethod
    def validate_machine(cls, v: str) -> str:
        if v not in MACHINES:
            raise ValueError(f"Unknown machine_id '{v}'. Must be one of {MACHINES}")
        return v

    @field_validator("sensor_type")
    @classmethod
    def validate_sensor(cls, v: str) -> str:
        valid = set(SENSOR_TYPES.values())
        if v not in valid:
            raise ValueError(f"Unknown sensor_type '{v}'. Must be one of {valid}")
        return v


@router.post("/ingest", status_code=202)
async def ingest_event(event: SensorEvent):
    """Receive a single sensor reading, analyze it, and broadcast to WebSocket clients."""
    try:
        enriched = await ingest_service.process_event(event.model_dump())
        return {"status": "accepted", "event": enriched}
    except Exception as exc:
        logger.error(f"Ingest failed: {exc}")
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/events/{machine_id}")
async def get_machine_events(machine_id: str, limit: int = 60):
    """Return the last N events for a specific machine."""
    from src.core import state
    if machine_id not in MACHINES:
        raise HTTPException(status_code=404, detail=f"Unknown machine: {machine_id}")
    return {"machine_id": machine_id, "events": state.get_events(machine_id, limit)}


@router.get("/alerts")
async def get_alerts(limit: int = 20):
    """Return the most recent alerts."""
    from src.core import state
    return {"alerts": state.get_alerts(limit)}


@router.get("/status")
async def get_status():
    """Return latest reading from all machines."""
    from src.core import state
    return {"machines": state.get_all_latest()}