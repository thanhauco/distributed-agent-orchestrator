from typing import Dict, List
from .models import Agent, AgentStatus
from .logging import logger
from datetime import datetime
import time

class DiscoveryService:
    def __init__(self):
        self.agents: Dict[str, Agent] = {}

    def register_agent(self, agent: Agent):
        """Register a new agent in the system."""
        self.agents[agent.id] = agent
        logger.info(f"Registered agent: {agent.name} ({agent.id})")

    def update_heartbeat(self, agent_id: str, status: AgentStatus):
        """Update the heartbeat timestamp and status for an agent."""
        if agent_id in self.agents:
            self.agents[agent_id].last_heartbeat = datetime.utcnow()
            self.agents[agent_id].status = status
        else:
            logger.warning(f"Received heartbeat from unknown agent: {agent_id}")

    def get_active_agents(self, agent_type: str = None) -> List[Agent]:
        """Return a list of agents that have checked in recently."""
        now = datetime.utcnow()
        active = []
        for agent in self.agents.values():
            if not agent.last_heartbeat:
                continue
                
            elapsed = (now - agent.last_heartbeat).total_seconds()
            if elapsed < 30: # 30 second timeout
                if agent_type is None or agent.type == agent_type:
                    active.append(agent)
                    
        return active
