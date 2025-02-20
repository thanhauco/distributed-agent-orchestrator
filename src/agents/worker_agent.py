from .base import BaseAgent
from ..core.models import Task
from ..core.logging import logger
from typing import Any
import httpx
import asyncio

class WorkerAgent(BaseAgent):
    async def execute_task(self, task: Task) -> Any:
        """Execute general purpose worker tasks like HTTP requests or data processing."""
        action = task.payload.get("action")
        
        if action == "http_request":
            url = task.payload.get("url")
            method = task.payload.get("method", "GET")
            logger.info(f"Worker Agent {self.config.id} performing {method} request to {url}")
            
            async with httpx.AsyncClient() as client:
                try:
                    response = await client.request(method, url)
                    return {
                        "status_code": response.status_code,
                        "content": response.text[:200] # Truncate for demo
                    }
                except Exception as e:
                    logger.error(f"HTTP request failed: {e}")
                    raise
                    
        elif action == "sleep":
            duration = task.payload.get("duration", 1)
            await asyncio.sleep(duration)
            return {"status": "slept", "duration": duration}
            
        return {"status": "unknown_action", "action": action}
