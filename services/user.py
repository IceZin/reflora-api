import hashlib
import json
import secrets
from typing import Annotated
from fastapi import Cookie, HTTPException, Request, WebSocket

USERS_FILE = "users.json"
TOKENS_FILE = "tokens.json"

def load_json(path):
    with open(path, "r") as f:
        return json.load(f)
        
def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=4)


class UserService:
    def hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    def verify_password(self, password: str, hashed: str) -> bool:
        return self.hash_password(password) == hashed

    def create_token(self, username: str) -> str:
        token = secrets.token_hex(16)
        tokens = load_json(TOKENS_FILE)

        tokens[token] = username

        save_json(TOKENS_FILE, tokens)

        return token
    
    def authenticate(self, username, password):
        users = load_json(USERS_FILE)
        user = users.get(username)

        if not user:
            return None
        
        if self.verify_password(password, user.get("password")):
            return self.create_token(username)
        
        return None

    @staticmethod
    def get_current_user(request: Request) -> str:
        token = request.cookies.get("session_token")
        
        if not token:
            raise HTTPException(status_code=401, detail="Missing session token")
        
        tokens = load_json(TOKENS_FILE)
        user = tokens.get(token)

        if not user:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        return user
    
    @staticmethod
    def get_websocket_current_user(
        websocket: WebSocket,
        session_token: Annotated[str | None, Cookie()] = None,
    ) -> str:
        if not session_token:
            raise HTTPException(status_code=401, detail="Missing session token")
        
        tokens = load_json(TOKENS_FILE)
        user = tokens.get(session_token)

        if not user:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        return user
    
    def create_user(self, username, password):
        users = load_json(USERS_FILE)

        if username in users:
            return False
        
        users[username] = {"password": self.hash_password(password)}
        save_json(USERS_FILE, users)
        
        return True