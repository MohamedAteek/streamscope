from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from src.core import state
from src.core.logging_config import get_logger

router = APIRouter(tags=["stream"])
logger = get_logger(__name__)


@router.websocket("/ws/stream")
async def websocket_stream(websocket: WebSocket):
    """
    WebSocket endpoint. Clients connect here and receive every enriched
    sensor event in real time as JSON text frames.
    """
    await websocket.accept()
    state.register_ws_client(websocket)
    client = websocket.client
    logger.info(f"WebSocket connected: {client}")

    try:
        while True:
            # Keep connection alive — actual data is pushed by ingest_service
            await websocket.receive_text()
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: {client}")
    except Exception as exc:
        logger.warning(f"WebSocket error ({client}): {exc}")
    finally:
        state.unregister_ws_client(websocket)