from fastapi import APIRouter
from .expedition import expedition_router
from .auth import auth_router
from .websocket import websocket_router

router = APIRouter(prefix="/v1")

router.include_router(expedition_router)
router.include_router(auth_router)
router.include_router(websocket_router)