"""
WebSocket endpoint for real-time agent streaming.

Connect at: ws://localhost:8000/ws/analysis/{analysis_id}

Events streamed (JSON):
  agent_started   → Agent X has begun processing
  agent_finding   → A piece of evidence found
  debate_message  → Optimist/Pessimist argument
  score_update    → Updated 5Cs scores
  cam_ready       → Final verdict + CAM download URL
  error           → Something went wrong
"""
import asyncio
import json
from datetime import datetime
from typing import Dict, Set

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from loguru import logger

router = APIRouter()

# Active connections: analysis_id → set of WebSocket connections
_connections: Dict[str, Set[WebSocket]] = {}


class ConnectionManager:
    """Manages WebSocket connections per analysis session."""

    async def connect(self, analysis_id: str, ws: WebSocket) -> None:
        await ws.accept()
        if analysis_id not in _connections:
            _connections[analysis_id] = set()
        _connections[analysis_id].add(ws)
        logger.info(f"WS connected | id={analysis_id} | total={len(_connections[analysis_id])}")

    def disconnect(self, analysis_id: str, ws: WebSocket) -> None:
        if analysis_id in _connections:
            _connections[analysis_id].discard(ws)
            if not _connections[analysis_id]:
                del _connections[analysis_id]
        logger.info(f"WS disconnected | id={analysis_id}")

    async def broadcast(self, analysis_id: str, event: dict) -> None:
        """Send an event to ALL listeners on this analysis_id."""
        if analysis_id not in _connections:
            return
        dead = set()
        for ws in _connections[analysis_id]:
            try:
                await ws.send_json(event)
            except Exception:
                dead.add(ws)
        for ws in dead:
            _connections[analysis_id].discard(ws)



manager = ConnectionManager()
ws_manager = manager   # alias — base_agent and other modules import this name


async def emit_event(
    analysis_id: str,
    event_type: str,
    agent_name: str,
    agent_layer: str,
    data: dict,
) -> None:
    """
    Helper called by agents to broadcast events.
    Import this in agent files to stream progress.

    Usage:
        await emit_event(analysis_id, "agent_finding", "Character Agent",
                         "Five Cs Analysis", {"finding": "...", "confidence": 0.9})
    """
    event = {
        "event_type": event_type,
        "agent_name": agent_name,
        "agent_layer": agent_layer,
        "timestamp": datetime.utcnow().isoformat(),
        "data": data,
    }
    await manager.broadcast(analysis_id, event)


@router.websocket("/ws/analysis/{analysis_id}")
async def ws_analysis(ws: WebSocket, analysis_id: str):
    """
    WebSocket endpoint. Frontend connects here to receive real-time
    agent activity during analysis.
    """
    await manager.connect(analysis_id, ws)

    # Send a welcome event so the frontend knows it's connected
    await ws.send_json({
        "event_type": "connected",
        "agent_name": "Orchestrator",
        "agent_layer": "Meta / Orchestration",
        "timestamp": datetime.utcnow().isoformat(),
        "data": {
            "message": f"Connected to analysis {analysis_id}. 16 agents standing by.",
            "analysis_id": analysis_id,
        },
    })

    try:
        while True:
            # Keep alive — wait for client messages (e.g., "ping")
            msg = await ws.receive_text()
            if msg == "ping":
                await ws.send_json({"event_type": "pong", "timestamp": datetime.utcnow().isoformat()})
    except WebSocketDisconnect:
        manager.disconnect(analysis_id, ws)
