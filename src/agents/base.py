import asyncio
from abc import ABC, abstractmethod
from datetime import datetime, UTC
from typing import Any, Dict, Optional, TypeVar

from ..broker.base import MessageBroker
from ..core.logging import logger
from ..core.models import Agent, AgentStatus, Task, TaskStatus

T = TypeVar("T", bound="BaseAgent")


class BaseAgent(ABC):
    """
    Abstract base class for all agents in the system.
    Handles lifecycle management, heartbeat reporting, and task consumption.
    """

    def __init__(self, agent_config: Agent, broker: MessageBroker):
        self.config = agent_config
        self.broker = broker
        self._running = False
        self._heartbeat_task: Optional[asyncio.Task] = None

    @abstractmethod
    async def execute_task(self, task: Task) -> Any:
        """
        Execute the core logic for a specific task.
        Must be implemented by subclasses.
        """
        pass

    async def start(self) -> None:
        """Initialize connections and start the agent's main loops."""
        if self._running:
            return

        logger.info(f"Starting agent: {self.config.name} ({self.config.id})")
        
        await self.broker.connect()
        
        # Subscribe to agent-specific task queue
        task_topic = f"agent.{self.config.id}.tasks"
        await self.broker.subscribe(task_topic, self._message_handler)
        
        self.config.status = AgentStatus.READY
        self.config.update_heartbeat()
        
        self._running = True
        self._heartbeat_task = asyncio.create_task(self._heartbeat_loop())
        
        logger.info(f"Agent {self.config.name} is now READY.")

    async def stop(self) -> None:
        """Gracefully stop the agent and cleanup resources."""
        if not self._running:
            return

        logger.info(f"Stopping agent: {self.config.name}")
        self._running = False
        
        if self._heartbeat_task:
            self._heartbeat_task.cancel()
            try:
                await self._heartbeat_task
            except asyncio.CancelledError:
                pass

        self.config.status = AgentStatus.STOPPED
        await self.broker.disconnect()
        logger.info(f"Agent {self.config.name} STOPPED.")

    async def _message_handler(self, message: Dict[str, Any]) -> None:
        """Handle incoming task messages from the broker."""
        try:
            task = Task.model_validate(message)
        except Exception as e:
            logger.error(f"Received invalid task message: {e}")
            return

        logger.info(f"Processing task {task.id}: {task.name}")
        
        # Update status and wrap execution with error handling
        self.config.status = AgentStatus.RUNNING
        task.status = TaskStatus.RUNNING
        task.started_at = datetime.now(UTC)
        
        try:
            # Subclasses implement the actual work
            result = await self.execute_task(task)
            
            task.status = TaskStatus.COMPLETED
            task.result = result
            task.completed_at = datetime.now(UTC)
            
            logger.info(f"Task {task.id} COMPLETED.")
        except Exception as e:
            logger.exception(f"Task {task.id} FAILED: {e}")
            task.status = TaskStatus.FAILED
            task.error = str(e)
            task.completed_at = datetime.now(UTC)
        finally:
            self.config.status = AgentStatus.READY
            # Publish result back to the system
            result_topic = f"task.{task.id}.result"
            await self.broker.publish(result_topic, task.model_dump(mode="json"))

    async def _heartbeat_loop(self) -> None:
        """Periodic background task to signal agent health."""
        while self._running:
            try:
                self.config.update_heartbeat()
                await self.broker.publish("agent.heartbeats", self.config.model_dump(mode="json"))
            except Exception as e:
                logger.error(f"Failed to publish heartbeat: {e}")
            
            await asyncio.sleep(10) # Adjust interval as needed
