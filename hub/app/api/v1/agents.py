from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import uuid
import json

router = APIRouter()

class AgentStatus(BaseModel):
    agent_id: str
    status: str
    os_type: str
    os_version: str
    last_seen: datetime
    capabilities: List[str]

class AgentRegistration(BaseModel):
    os_type: str
    os_version: str
    capabilities: List[str]
    version: str

# In-memory storage for demo purposes
agents_db = {}

@router.post("/register")
async def register_agent(registration: AgentRegistration):
    """Register a new agent"""
    agent_id = str(uuid.uuid4())
    
    agent_status = AgentStatus(
        agent_id=agent_id,
        status="online",
        os_type=registration.os_type,
        os_version=registration.os_version,
        last_seen=datetime.utcnow(),
        capabilities=registration.capabilities
    )
    
    agents_db[agent_id] = agent_status
    return {"agent_id": agent_id, "status": "registered"}

@router.get("/list", response_model=List[AgentStatus])
async def list_agents():
    """List all registered agents"""
    return list(agents_db.values())

@router.get("/{agent_id}")
async def get_agent(agent_id: str):
    """Get agent details"""
    if agent_id not in agents_db:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agents_db[agent_id]

@router.post("/{agent_id}/heartbeat")
async def agent_heartbeat(agent_id: str):
    """Update agent heartbeat"""
    if agent_id not in agents_db:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    agents_db[agent_id].last_seen = datetime.utcnow()
    agents_db[agent_id].status = "online"
    return {"status": "heartbeat received"}

@router.websocket("/{agent_id}/ws")
async def websocket_endpoint(websocket: WebSocket, agent_id: str):
    """WebSocket endpoint for real-time communication with agents"""
    if agent_id not in agents_db:
        await websocket.close(code=4004, reason="Agent not registered")
        return
    
    await websocket.accept()
    agents_db[agent_id].status = "connected"
    
    try:
        while True:
            # Receive messages from agent
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Process message and send response
            response = {"type": "ack", "timestamp": datetime.utcnow().isoformat()}
            await websocket.send_text(json.dumps(response))
            
    except WebSocketDisconnect:
        agents_db[agent_id].status = "offline"
        logger.info(f"Agent {agent_id} disconnected")