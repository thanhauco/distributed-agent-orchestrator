from datetime import datetime, UTC
from enum import StrEnum
from typing import Any, Dict, List, Optional, Self
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AgentType(StrEnum):
    AI = "ai"
    WORKER = "worker"
    EDGE = "edge"


class AgentStatus(StrEnum):
    REGISTERED = "registered"
    INITIALIZING = "initializing"
    READY = "ready"
    RUNNING = "running"
    PAUSED = "paused"
    DRAINING = "draining"
    STOPPED = "stopped"
    FAILED = "failed"


class TaskStatus(StrEnum):
    PENDING = "pending"
    QUEUED = "queued"
    ASSIGNED = "assigned"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class AgentCapability(BaseModel):
    name: str
    version: str = "1.0.0"
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Agent(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    name: str = Field(..., min_length=1, max_length=100)
    type: AgentType
    status: AgentStatus = AgentStatus.REGISTERED
    capabilities: List[AgentCapability] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    last_heartbeat: Optional[datetime] = None
    version: str = "1.0.0"

    def update_heartbeat(self) -> None:
        self.last_heartbeat = datetime.now(UTC)


class Task(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    workflow_id: Optional[UUID] = None
    name: str = Field(..., min_length=1)
    type: str  # Action type required
    status: TaskStatus = TaskStatus.PENDING
    priority: int = Field(default=0, ge=0, le=100)
    payload: Dict[str, Any] = Field(default_factory=dict)
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    dependencies: List[UUID] = Field(default_factory=list)
    agent_id: Optional[UUID] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    timeout: int = 3600  # seconds

    @property
    def is_finished(self) -> bool:
        return self.status in (TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED)


class WorkflowExecutionState(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


class Workflow(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    name: str
    status: WorkflowExecutionState = WorkflowExecutionState.PENDING
    tasks: List[Task] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
