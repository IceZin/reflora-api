import os

from fastapi import Depends, HTTPException
from pydantic import BaseModel
from datetime import date
from services.user import UserService
from services.websocket import websocket_manager
from fastapi import APIRouter

expedition_router = APIRouter(prefix="/expeditions")

class Vector3(BaseModel):
    x: float
    y: float
    z: float

class CreateExpeditionModel(BaseModel):
    name: str
    locationName: str
    date: date
    type: str
    maxParticipants: int
    startPoint: Vector3
    endPoint: Vector3
    middlePoint: Vector3
    points: list[Vector3]

class Expedition(CreateExpeditionModel):
    owner: str
    currentParticipants: int
    participants: list[str]

expeditions: dict[str, Expedition] = {}

@expedition_router.post("/")
async def create(expedition: CreateExpeditionModel, current_user: str = Depends(UserService.get_current_user)):
    expedition_id = os.urandom(8).hex()

    expeditions[expedition_id] = {**expedition.model_dump(), "owner": current_user, "currentParticipants": 1, "participants": [current_user]}

    await websocket_manager.stream_message(
        origin_user=current_user,
        message_type="new_expedition",
        data={"expedition_id": expedition_id, **expeditions[expedition_id]},
    )

    return {"id": expedition_id}

@expedition_router.get("/")
def list(current_user: str = Depends(UserService.get_current_user)):
    return expeditions

@expedition_router.get("/{expedition_id}")
def list(expedition_id: str, current_user: str = Depends(UserService.get_current_user)):
    expedition = expeditions.get(expedition_id)

    if not expedition:
        return {}

    return { **expedition, "participating": current_user in expedition["participants"] }

@expedition_router.post("/{expedition_id}/participate", status_code=200)
async def participate(expedition_id: str, current_user: str = Depends(UserService.get_current_user)):
    expedition = expeditions.get(expedition_id)

    if not expedition:
        raise HTTPException(status_code=404, detail="Expedition not found")
    
    if current_user in expedition["participants"]:
        return
    
    await websocket_manager.stream_message(
        origin_user=current_user,
        message_type="participate",
        data={"expedition_id": expedition_id, "user": current_user},
    )
    
    expedition["participants"].append(current_user)

@expedition_router.post("/{expedition_id}/leave", status_code=200)
async def leave(expedition_id: str, current_user: str = Depends(UserService.get_current_user)):
    expedition = expeditions.get(expedition_id)

    if not expedition:
        raise HTTPException(status_code=404, detail="Expedition not found")
    
    if current_user not in expedition["participants"]:
        return
    
    await websocket_manager.stream_message(
        origin_user=current_user,
        message_type="leave",
        data={"expedition_id": expedition_id, "user": current_user},
    )
    
    expedition["participants"].remove(current_user)