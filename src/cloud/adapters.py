from abc import ABC, abstractmethod
from typing import Any, Dict

from pydantic import BaseModel


class DeploymentConfig(BaseModel):
    name: str
    image: str
    cpu: str = "100m"
    memory: str = "256Mi"
    replicas: int = 1
    env: Dict[str, str] = {}


class CloudAdapter(ABC):
    """Abstract base for cloud provider integrations."""

    @abstractmethod
    async def deploy_agent(self, config: DeploymentConfig) -> str:
        """Deploy an agent workload. Returns deployment ID."""
        pass

    @abstractmethod
    async def scale(self, deployment_id: str, replicas: int) -> None:
        """Scale a deployment to the target replica count."""
        pass

    @abstractmethod
    async def terminate(self, deployment_id: str) -> None:
        """Terminate/delete a deployment."""
        pass


class AWSAdapter(CloudAdapter):
    """AWS ECS/Fargate integration (simulated)."""

    async def deploy_agent(self, config: DeploymentConfig) -> str:
        # In production: use boto3 to create ECS task definition and service
        return f"arn:aws:ecs:us-east-1:123456789:service/{config.name}"

    async def scale(self, deployment_id: str, replicas: int) -> None:
        pass  # boto3.update_service(desiredCount=replicas)

    async def terminate(self, deployment_id: str) -> None:
        pass  # boto3.delete_service(...)


class GCPAdapter(CloudAdapter):
    """GCP Cloud Run integration (simulated)."""

    async def deploy_agent(self, config: DeploymentConfig) -> str:
        return f"projects/my-project/locations/us-central1/services/{config.name}"

    async def scale(self, deployment_id: str, replicas: int) -> None:
        pass

    async def terminate(self, deployment_id: str) -> None:
        pass


class AzureAdapter(CloudAdapter):
    """Azure Container Apps integration (simulated)."""

    async def deploy_agent(self, config: DeploymentConfig) -> str:
        return f"/subscriptions/.../containerApps/{config.name}"

    async def scale(self, deployment_id: str, replicas: int) -> None:
        pass

    async def terminate(self, deployment_id: str) -> None:
        pass
