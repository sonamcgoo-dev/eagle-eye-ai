"""
WebSocket API for real-time updates
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, List
import asyncio
import json

router = APIRouter()


class ConnectionManager:
    """Manage WebSocket connections"""
    
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        """Accept a new connection"""
        await websocket.accept()
        if client_id not in self.active_connections:
            self.active_connections[client_id] = []
        self.active_connections[client_id].append(websocket)
    
    def disconnect(self, websocket: WebSocket, client_id: str):
        """Remove a connection"""
        if client_id in self.active_connections:
            self.active_connections[client_id].remove(websocket)
            if not self.active_connections[client_id]:
                del self.active_connections[client_id]
    
    async def broadcast(self, message: dict, client_id: str | None = None):
        """Broadcast a message to connections"""
        if client_id and client_id in self.active_connections:
            for connection in self.active_connections[client_id]:
                try:
                    await connection.send_json(message)
                except:
                    pass
        else:
            # Broadcast to all
            for connections in self.active_connections.values():
                for connection in connections:
                    try:
                        await connection.send_json(message)
                    except:
                        pass


manager = ConnectionManager()


@router.websocket("/events")
async def websocket_events(websocket: WebSocket, client_id: str = "default"):
    """WebSocket endpoint for real-time event notifications"""
    await manager.connect(websocket, client_id)
    try:
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            # Handle ping/pong or client messages
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        manager.disconnect(websocket, client_id)


@router.websocket("/camera/{camera_id}")
async def websocket_camera(websocket: WebSocket, camera_id: int):
    """WebSocket endpoint for camera stream (MJPEG over WebSocket)"""
    await manager.connect(websocket, f"camera_{camera_id}")
    try:
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        manager.disconnect(websocket, f"camera_{camera_id}")


async def send_event_notification(event_data: dict):
    """Send event notification to all connected clients"""
    await manager.broadcast({
        "type": "event",
        "data": event_data,
    })


async def send_camera_frame(camera_id: int, frame_data: bytes):
    """Send camera frame to connected clients"""
    await manager.broadcast(
        {
            "type": "frame",
            "camera_id": camera_id,
            "data": frame_data.decode("latin-1"),  # Encode bytes as string
        },
        f"camera_{camera_id}",
    )
