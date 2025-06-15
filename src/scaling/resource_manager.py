from typing import Dict
from ..core.logging import logger

class ResourceManager:
    def __init__(self):
        self.quotas: Dict[str, int] = {
            "ai_agent": 5,
            "worker_agent": 20,
            "edge_agent": 100
        }
        self.current_usage: Dict[str, int] = {
            "ai_agent": 0,
            "worker_agent": 0,
            "edge_agent": 0
        }

    def check_quota(self, agent_type: str) -> bool:
        limit = self.quotas.get(agent_type, 0)
        current = self.current_usage.get(agent_type, 0)
        return current < limit

    def allocate(self, agent_type: str) -> bool:
        if self.check_quota(agent_type):
            self.current_usage[agent_type] = self.current_usage.get(agent_type, 0) + 1
            logger.info(f"Allocated resource for {agent_type}. Usage: {self.current_usage[agent_type]}/{self.quotas.get(agent_type)}")
            return True
        logger.warning(f"Quota exceeded for {agent_type}")
        return False

    def release(self, agent_type: str):
        if self.current_usage.get(agent_type, 0) > 0:
            self.current_usage[agent_type] -= 1
            logger.info(f"Released resource for {agent_type}")
