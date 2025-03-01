from .base import BaseAgent
from ..core.models import Task
from ..core.logging import logger
from typing import Any
import asyncio

class AIAgent(BaseAgent):
    async def execute_task(self, task: Task) -> Any:
        """Simulate processing a task using an LLM."""
        prompt = task.payload.get("prompt", "No prompt provided")
        model = task.payload.get("model", "gpt-4")
        
        logger.info(f"AI Agent {self.config.id} processing prompt with {model}: {prompt[:50]}...")
        
        # Simulate LLM latency
        await asyncio.sleep(2) 
        
        return {
            "response": f"Processed prompt '{prompt}' using model {model}",
            "tokens_used": 150,
            "latency_ms": 2000
        }
