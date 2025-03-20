import asyncio
from typing import Dict, Optional

from ..broker.base import MessageBroker
from ..core.discovery import DiscoveryService
from ..core.logging import logger
from ..core.models import Task, TaskStatus
from .load_balancer import LoadBalancer, LoadBalancingStrategy
from .task_queue import TaskQueue


class Scheduler:
    """
    Central scheduler responsible for task assignment and routing.
    Uses DiscoveryService for agent health, LoadBalancer for agent selection,
    and TaskQueue for priority management.
    """

    def __init__(
        self,
        broker: MessageBroker,
        discovery: DiscoveryService,
        strategy: LoadBalancingStrategy = LoadBalancingStrategy.WEIGHTED
    ):
        self.broker = broker
        self.discovery = discovery
        self.load_balancer = LoadBalancer(strategy=strategy)
        self.task_queue = TaskQueue()
        self._pending_tasks: Dict[str, Task] = {}
        self._running = False

    async def submit_task(self, task: Task) -> None:
        """Submit a new task to be scheduled."""
        logger.info(f"Task submitted: {task.id} ({task.name})")
        task.status = TaskStatus.QUEUED
        self.task_queue.push(task)
        self._pending_tasks[str(task.id)] = task

    async def start(self) -> None:
        """Start the scheduling loop."""
        self._running = True
        logger.info("Scheduler started.")
        asyncio.create_task(self._schedule_loop())

    async def stop(self) -> None:
        """Stop the scheduling loop."""
        self._running = False
        logger.info("Scheduler stopped.")

    async def _schedule_loop(self) -> None:
        """Continuous loop to assign queued tasks to available agents."""
        while self._running:
            if self.task_queue.is_empty():
                await asyncio.sleep(0.1)
                continue

            task = self.task_queue.peek()
            
            # Check for unresolved dependencies
            if not await self._dependencies_resolved(task):
                # Re-push task to back (simulate waiting)
                self.task_queue.pop()
                self.task_queue.push(task)
                await asyncio.sleep(0.5)
                continue

            # Get required capability from task if specified
            capability = task.payload.get("required_capability")
            agents = await self.discovery.get_active_agents(capability=capability)

            if not agents:
                logger.debug(f"No agents available for task {task.id}. Retrying...")
                await asyncio.sleep(1.0)
                continue

            agent = self.load_balancer.select_agent(agents, capability=capability)
            if not agent:
                await asyncio.sleep(1.0)
                continue

            # Assign task
            self.task_queue.pop()
            task.status = TaskStatus.ASSIGNED
            task.agent_id = agent.id

            # Publish to agent's task queue
            topic = f"agent.{agent.id}.tasks"
            await self.broker.publish(topic, task.model_dump(mode="json"))
            logger.info(f"Task {task.id} assigned to agent {agent.name}")

    async def _dependencies_resolved(self, task: Task) -> bool:
        """Check if all task dependencies have been completed."""
        for dep_id in task.dependencies:
            dep_task = self._pending_tasks.get(str(dep_id))
            if dep_task and not dep_task.is_finished:
                return False
        return True
