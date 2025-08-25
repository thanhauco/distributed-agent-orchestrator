from typing import Dict, Any
from ..core.logging import logger

class AzureAdapter:
    def __init__(self, subscription_id: str):
        self.subscription_id = subscription_id

    async def deploy_agent(self, agent_config: Dict[str, Any]):
        """Deploy an agent to AKS / Azure Container Apps."""
        logger.info(f"Deploying agent to Azure: {agent_config.get('name')}")

    async def send_message(self, queue_name: str, message: str):
        """Send message to Service Bus."""
        logger.info(f"Sending to Azure Service Bus {queue_name}")
