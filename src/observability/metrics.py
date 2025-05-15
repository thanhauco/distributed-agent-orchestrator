from prometheus_client import Counter, Gauge, Histogram, start_http_server
from ..core.config import settings

# Metrics Definitions
TASK_COUNTER = Counter(
    "agent_tasks_total", 
    "Total number of tasks processed", 
    ["type", "status"]
)

ACTIVE_AGENTS = Gauge(
    "agent_active_count",
    "Number of currently active agents",
    ["type"]
)

TASK_DURATION = Histogram(
    "agent_task_duration_seconds",
    "Time spent processing tasks",
    ["type"]
)

class MetricsService:
    def __init__(self, port: int = 8000):
        self.port = port

    def start(self):
        start_http_server(self.port)
        print(f"Metrics server started on port {self.port}")

    def record_task_completion(self, task_type: str, status: str):
        TASK_COUNTER.labels(type=task_type, status=status).inc()

    def update_active_agents(self, agent_type: str, count: int):
        ACTIVE_AGENTS.labels(type=agent_type).set(count)
