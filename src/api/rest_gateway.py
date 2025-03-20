from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Dict, Any, List
from ..core.models import Task, Agent
from ..scheduler.scheduler import Scheduler
from ..core.discovery import DiscoveryService
from ..core.logging import logger
import asyncio

app = FastAPI(title="Distributed Agent Orchestration System API")

# Mock dependencies (in a real app, these would be injected)
discovery = DiscoveryService()
# Scheduler would need a broker, simplified for this file
scheduler = None 

class TaskSubmitRequest(BaseModel):
    name: str
    type: str
    priority: int = 0
    payload: Dict[str, Any]

@app.get("/")
async def root():
    return {"status": "online", "service": "Agent Orchestrator"}

@app.post("/tasks")
async def submit_task(task_request: TaskSubmitRequest):
    if not scheduler:
        raise HTTPException(status_code=503, detail="Scheduler not initialized")
        
    task = Task(
        name=task_request.name,
        type=task_request.type,
        priority=task_request.priority,
        payload=task_request.payload
    )
    
    await scheduler.submit_task(task)
    return {"task_id": task.id, "status": "queued"}

@app.get("/agents")
async def list_agents():
    return discovery.get_active_agents()

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
