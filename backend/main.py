from __future__ import annotations

import asyncio
import json
import os
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Realtime Chat API")

ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_HISTORY = 200


class Message(BaseModel):
    id: str
    username: str
    content: str
    timestamp: str
    type: str = "message"


message_history: list[dict[str, Any]] = []


class ConnectionManager:
    def __init__(self) -> None:
        self.active_connections: dict[str, WebSocket] = {}
        self.usernames: dict[str, str] = {}

    async def connect(self, websocket: WebSocket, client_id: str, username: str) -> None:
        await websocket.accept()
        self.active_connections[client_id] = websocket
        self.usernames[client_id] = username

    def disconnect(self, client_id: str) -> str:
        username = self.usernames.pop(client_id, "Unknown")
        self.active_connections.pop(client_id, None)
        return username

    async def broadcast(self, message: dict[str, Any]) -> None:
        disconnected: list[str] = []
        for cid, ws in self.active_connections.items():
            try:
                await ws.send_json(message)
            except Exception:
                disconnected.append(cid)
        for cid in disconnected:
            self.disconnect(cid)

    def online_users(self) -> list[str]:
        return list(self.usernames.values())


manager = ConnectionManager()


def build_message(
    username: str, content: str, msg_type: str = "message"
) -> dict[str, Any]:
    return {
        "id": uuid4().hex[:12],
        "username": username,
        "content": content,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "type": msg_type,
    }


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/history")
async def get_history():
    return message_history


@app.get("/api/online")
async def get_online_users():
    return {"users": manager.online_users(), "count": len(manager.online_users())}


@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    username = websocket.query_params.get("username", f"User-{client_id[:6]}")
    await manager.connect(websocket, client_id, username)

    join_msg = build_message(username, f"{username} 加入了聊天", "system")
    message_history.append(join_msg)
    await manager.broadcast(join_msg)

    await manager.broadcast(
        {"type": "online", "users": manager.online_users(), "count": len(manager.online_users())}
    )

    try:
        await websocket.send_json({"type": "history", "messages": message_history[-MAX_HISTORY:]})

        while True:
            data = await websocket.receive_text()
            payload = json.loads(data)
            content = payload.get("content", "").strip()
            if not content:
                continue

            msg = build_message(username, content, "message")
            message_history.append(msg)
            if len(message_history) > MAX_HISTORY:
                del message_history[: len(message_history) - MAX_HISTORY]

            await manager.broadcast(msg)
    except WebSocketDisconnect:
        left_username = manager.disconnect(client_id)
        leave_msg = build_message(left_username, f"{left_username} 离开了聊天", "system")
        message_history.append(leave_msg)
        await manager.broadcast(leave_msg)
        await manager.broadcast(
            {"type": "online", "users": manager.online_users(), "count": len(manager.online_users())}
        )
