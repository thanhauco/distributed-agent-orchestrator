import grpc
from concurrent import futures
import time
from ..core.logging import logger
from ..core.models import Agent, Task
# Note: In a real environment, you would generate these imports from protoc
# from .generated import agent_pb2, agent_pb2_grpc 

class AgentService:  # Would inherit from agent_pb2_grpc.AgentServiceServicer
    def __init__(self, discovery_service, scheduler):
        self.discovery = discovery_service
        self.scheduler = scheduler

    async def Register(self, request, context):
        logger.info(f"Registering agent: {request.name}")
        new_agent = Agent(
            name=request.name,
            type=request.type,
            capabilities=list(request.capabilities),
            metadata=dict(request.metadata)
        )
        self.discovery.register_agent(new_agent)
        return dict(agent_id=new_agent.id, status="registered") # Mock response

    async def Heartbeat(self, request, context):
        self.discovery.update_heartbeat(request.agent_id, request.status)
        return dict(acknowledged=True)

    async def SubmitTask(self, request, context):
        new_task = Task(
            name=request.name,
            type=request.type,
            priority=request.priority,
            payload=dict(request.payload)
        )
        await self.scheduler.submit_task(new_task)
        return dict(task_id=new_task.id, status="queued")

async def serve_grpc(port: int, discovery, scheduler):
    server = grpc.aio.server()
    # agent_pb2_grpc.add_AgentServiceServicer_to_server(AgentService(discovery, scheduler), server)
    address = f'[::]:{port}'
    server.add_insecure_port(address)
    logger.info(f"gRPC server starting on {address}")
    await server.start()
    try:
        await server.wait_for_termination()
    except Exception:
        await server.stop(0)
