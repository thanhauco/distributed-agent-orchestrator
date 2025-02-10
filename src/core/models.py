from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import uuid
from datetime import datetime

class AgentType(str, Enum):
    AI = "ai"
    WORKER = "worker"
    EDGE = "edge"

class AgentStatus(str, Enum):
    REGISTERED = "registered"
    INITIALIZING = "initializing"
    READY = "ready"
    RUNNING = "running"
    PAUSED = "paused"
    DRAINING = "draining"
    STOPPED = "stopped"
    FAILED = "failed"

class Agent(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    type: AgentType
    status: AgentStatus = AgentStatus.REGISTERED
    capabilities: List[str] = []
    metadata: Dict[str, Any] = {}
    last_heartbeat: Optional[datetime] = None

class TaskStatus(str, Enum):
    PENDING = "pending"
    QUEUED = "queued"
    ASSIGNED = "assigned"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class Task(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    workflow_id: Optional[str] = None
    name: str
    type: str
    status: TaskStatus = TaskStatus.PENDING
    priority: int = 0
    payload: Dict[str, Any] = {}
    result: Optional[Dict[str, Any]] = None
    dependencies: List[str] = []  # List of Task IDs
    agent_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

class WorkflowStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

class Workflow(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    status: WorkflowStatus = WorkflowStatus.PENDING
    tasks: List[Task] = []
    metadata: Dict[str, Any] = {}

class ClusterProfile(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    topology: Dict[str, Any] = {}
    resource_limits: Dict[str, Any] = {}
