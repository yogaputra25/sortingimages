from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()
_active_connections: list[WebSocket] = []


@router.websocket("/progress")
async def websocket_progress(websocket: WebSocket):
    await websocket.accept()
    _active_connections.append(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        _active_connections.remove(websocket)
    except Exception:
        if websocket in _active_connections:
            _active_connections.remove(websocket)


async def broadcast_progress(data: dict):
    for ws in _active_connections:
        try:
            await ws.send_json(data)
        except Exception:
            pass
