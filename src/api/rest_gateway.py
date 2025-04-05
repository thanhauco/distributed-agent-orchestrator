from contextlib import asynccontextmanager
from typing import Any, Dict, List

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel

from ..broker.redis_broker import RedisBroker
from ..core.config import settings
from ..core.discovery import DiscoveryService
from ..core.logging import logger
from ..core.models import AgentCapability, AgentType, Task
from ..scheduler.scheduler import Scheduler


# Pydantic request/response models
class TaskSubmitRequest(BaseModel):
    name: str
    type: str
    priority: int = 0
    payload: Dict[str, Any] = {}
    dependencies: List[str] = []


class TaskSubmitResponse(BaseModel):
    task_id: str
    status: str


class AgentInfo(BaseModel):
    id: str
    name: str
    type: str
    status: str
    capabilities: List[Dict[str, Any]]


class HealthResponse(BaseModel):
    status: str
    version: str


# Dependency injection singletons
broker = RedisBroker(url=str(settings.REDIS_URL))
discovery = DiscoveryService(agent_timeout=settings.AGENT_TIMEOUT)
scheduler = Scheduler(broker=broker, discovery=discovery)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await broker.connect()
    await scheduler.start()
    logger.info("REST Gateway started.")
    yield
    # Shutdown
    await scheduler.stop()
    await broker.disconnect()
    logger.info("REST Gateway stopped.")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan
)


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(status="healthy", version=settings.APP_VERSION)


@app.post(f"{settings.API_V1_STR}/tasks", response_model=TaskSubmitResponse)
async def submit_task(request: TaskSubmitRequest):
    task = Task(
        name=request.name,
        type=request.type,
        priority=request.priority,
        payload=request.payload
    )
    await scheduler.submit_task(task)
    return TaskSubmitResponse(task_id=str(task.id), status=task.status.value)


@app.get(f"{settings.API_V1_STR}/agents", response_model=List[AgentInfo])
async def list_agents():
    agents = await discovery.get_active_agents()
    return [
        AgentInfo(
            id=str(a.id),
            name=a.name,
            type=a.type.value,
            status=a.status.value,
            capabilities=[c.model_dump() for c in a.capabilities]
        )
        for a in agents
    ]


@app.get(f"{settings.API_V1_STR}/tasks/{{task_id}}")
async def get_task_status(task_id: str):
    task = scheduler._pending_tasks.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"task_id": task_id, "status": task.status.value, "result": task.result}
