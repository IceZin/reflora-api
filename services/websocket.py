import json
from fastapi import WebSocket, WebSocketDisconnect


class WebSocketManager:
    _connections: dict[str, WebSocket]

    def __init__(self):
        self._connections = {}

    def add_connection(self, user: str, websocket: WebSocket):
        self._connections[user] = websocket

    def remove_connection(self, user: str):
        if user in self._connections:
            del self._connections[user]

    async def stream_message(self, origin_user: str, message_type: str, data: dict):
        for user, websocket in list(self._connections.items()):
            if user == origin_user:
                continue

            try:
                data = json.dumps({"type": message_type, "data": data}, default=str)
                await websocket.send_text(data)
            except WebSocketDisconnect:
                self.remove_connection(user)

websocket_manager = WebSocketManager()