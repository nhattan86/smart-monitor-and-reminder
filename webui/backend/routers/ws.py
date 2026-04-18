import logging

from fastapi import APIRouter, Request, WebSocket, WebSocketDisconnect

from services.ws_manager import WsManager

router = APIRouter()
logger = logging.getLogger(__name__)


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, request: Request) -> None:
    manager: WsManager = request.app.state.ws_manager
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()  # keep connection alive; client may ping
    except WebSocketDisconnect:
        manager.disconnect(websocket)
