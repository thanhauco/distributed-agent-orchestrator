import asyncio
import random
from typing import Any, Dict

from ..core.logging import logger
from ..core.models import Task
from .base import BaseAgent


class WorkerAgent(BaseAgent):
    """
    General purpose worker agent for microservice-style tasks.
    Executes standard computations, HTTP requests, or data transformations.
    """

    async def execute_task(self, task: Task) -> Dict[str, Any]:
        logger.info(f"Worker Agent {self.config.name} executing action: {task.type}")
        
        # Simulate varying workloads
        await asyncio.sleep(random.uniform(0.1, 1.0))
        
        action = task.type
        data = task.payload.get("data", {})
        
        if action == "http_request":
            # Simulation of a successful outbound request
            return {"status": 200, "url": data.get("url"), "latency_ms": random.randint(10, 200)}
        
        elif action == "transformation":
            return {"processed_items": random.randint(1, 100), "status": "success"}
        
        else:
            return {"message": "Task processed successfully", "action": action}
