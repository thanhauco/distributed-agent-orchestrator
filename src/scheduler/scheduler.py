from typing import Dict, List, Optional
from ..core.models import Task, TaskStatus
from ..broker.base import MessageBroker
from ..core.discovery import DiscoveryService
from ..core.logging import logger
from .load_balancer import LoadBalancer
import asyncio

class Scheduler:
    def __init__(self, broker: MessageBroker, discovery: DiscoveryService):
        self.broker = broker
        self.discovery = discovery
        self.lb = LoadBalancer(strategy="round_robin")
        self.task_queue: asyncio.PriorityQueue = asyncio.PriorityQueue()
        self._running = False

    async def start(self):
        self._running = True
        asyncio.create_task(self._process_queue())
        logger.info("Scheduler started.")

    async def stop(self):
        self._running = False
        logger.info("Scheduler stopped.")

    async def submit_task(self, task: Task):
        """Submit a task to the scheduler."""
        task.status = TaskStatus.QUEUED
        # PriorityQueue sorts by lowest first, so we use negative priority for higher importance
        await self.task_queue.put((-task.priority, task))
        logger.info(f"Task submitted: {task.id} (Priority: {task.priority})")

    async def _process_queue(self):
        while self._running:
            try:
                # Get the highest priority task
                _, task = await self.task_queue.get()
                
                # Find a suitable agent
                target_agent = await self._find_agent_for_task(task)
                
                if target_agent:
                    # Assign task
                    task.agent_id = target_agent.id
                    task.status = TaskStatus.ASSIGNED
                    
                    # Publish to the specific agent's queue
                    await self.broker.publish(f"agent.{target_agent.id}.tasks", task.model_dump())
                    logger.info(f"Assigned task {task.id} to agent {target_agent.id}")
                else:
                    # No agent available, re-queue with a delay
                    logger.warning(f"No agent available for task {task.id}. Re-queuing...")
                    await asyncio.sleep(1)
                    await self.task_queue.put((-task.priority, task))

            except Exception as e:
                logger.error(f"Scheduler error: {e}")
                await asyncio.sleep(1)

    async def _find_agent_for_task(self, task: Task) -> Optional[object]:
        """Find the best matching agent for a task."""
        # Simple implementation: get all active agents of matching type
        # For now, we assume task.type maps directly to agent.type
        # In a real system, this would be more complex
        candidates = self.discovery.get_active_agents()
        return self.lb.select_agent(candidates, task)
