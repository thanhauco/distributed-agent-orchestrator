from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from ..core.models import Agent, AgentType, AgentStatus, Task
from ..broker.base import MessageBroker
from ..core.logging import logger
import asyncio
import time

class BaseAgent(ABC):
    def __init__(self, agent_config: Agent, broker: MessageBroker):
        self.config = agent_config
        self.broker = broker
        self._running = False

    @abstractmethod
    async def execute_task(self, task: Task) -> Any:
        """Execute a specific task. To be implemented by subclasses."""
        pass

    async def start(self):
        """Start the agent, connect to broker and subscribe to tasks."""
        self._running = True
        self.config.status = AgentStatus.READY
        await self.broker.connect()
        
        # Subscribe to private task queue
        await self.broker.subscribe(f"agent.{self.config.id}.tasks", self._on_task_received)
        
        logger.info(f"Agent {self.config.name} ({self.config.id}) started as {self.config.type}.")
        asyncio.create_task(self._heartbeat_loop())

    async def stop(self):
        """Stop the agent and disconnect."""
        self._running = False
        self.config.status = AgentStatus.STOPPED
        await self.broker.disconnect()
        logger.info(f"Agent {self.config.name} stopped.")

    async def _on_task_received(self, task_data: dict):
        """Callback when a new task is received via the broker."""
        try:
            task = Task(**task_data)
        except Exception as e:
            logger.error(f"Failed to parse task data: {e}")
            return

        logger.info(f"Received task {task.id}: {task.name}")
        self.config.status = AgentStatus.RUNNING
        
        try:
            result = await self.execute_task(task)
            await self.broker.publish(f"task.{task.id}.result", {
                "status": "completed", 
                "result": result,
                "agent_id": self.config.id
            })
        except Exception as e:
            logger.error(f"Error executing task {task.id}: {e}")
            await self.broker.publish(f"task.{task.id}.result", {
                "status": "failed", 
                "error": str(e),
                "agent_id": self.config.id
            })
        finally:
            self.config.status = AgentStatus.READY

    async def _heartbeat_loop(self):
        """Periodically publish heartbeat message to the discovery service."""
        while self._running:
            try:
                self.config.last_heartbeat = time.time()
                await self.broker.publish("agent.heartbeats", self.config.model_dump())
            except Exception as e:
                logger.error(f"Failed to send heartbeat: {e}")
            await asyncio.sleep(10)
