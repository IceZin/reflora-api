import asyncio
from typing import Annotated
from fastapi import Depends, HTTPException, Response, WebSocket
from fastapi.security import OAuth2PasswordRequestForm
from services.user import UserService
from services.websocket import websocket_manager
from fastapi import APIRouter

websocket_router = APIRouter()

@websocket_router.websocket("/ws")
async def handle_websocket(websocket: WebSocket, current_user: str = Depends(UserService.get_websocket_current_user)):
    await websocket.accept()

    websocket_manager.add_connection(current_user, websocket)

    try:
        await asyncio.Future()
    except asyncio.CancelledError:
        websocket_manager.remove_connection(current_user)
        await websocket.close()