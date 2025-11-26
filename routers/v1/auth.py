from typing import Annotated
from fastapi import Depends, HTTPException, Response
from pydantic import BaseModel
from services.user import UserService
from fastapi import APIRouter

auth_router = APIRouter()

class AuthModel(BaseModel):
    username: str
    password: str

@auth_router.post("/register")
def register(data: AuthModel):
    user_service = UserService()

    status = user_service.create_user(data.username, data.password)

    if not status:
        raise HTTPException(status_code=400, detail="Username already exists")

    return {"message": "User registered"}

@auth_router.post("/login")
def login(response: Response, data: AuthModel):
    print(data)

    user_service = UserService()

    token = user_service.authenticate(data.username, data.password)

    if not token:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    response.set_cookie(
        key="session_token",
        value=token,
        samesite="none",
        secure=True,
        max_age=3600,
    )

@auth_router.get("/session", status_code=200)
def login(current_user: str = Depends(UserService.get_current_user)):
    return