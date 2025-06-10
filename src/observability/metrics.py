from prometheus_client import Counter, Gauge, Histogram, Info, start_http_server

from ..core.config import settings

# Application info metric
APP_INFO = Info("agent_system", "Agent orchestration system info")
APP_INFO.info({"version": settings.APP_VERSION, "name": settings.APP_NAME})

# Task metrics
TASKS_TOTAL = Counter(
    "agent_tasks_total",
    "Total number of tasks processed",
    ["type", "status"]
)

TASKS_IN_PROGRESS = Gauge(
    "agent_tasks_in_progress",
    "Number of tasks currently being processed"
)

TASK_DURATION_SECONDS = Histogram(
    "agent_task_duration_seconds",
    "Time spent processing tasks",
    ["type"],
    buckets=(0.1, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0, 60.0)
)

# Agent metrics
ACTIVE_AGENTS = Gauge(
    "agent_active_count",
    "Number of currently active agents",
    ["type"]
)

AGENT_HEARTBEATS = Counter(
    "agent_heartbeats_total",
    "Total heartbeats received",
    ["agent_id"]
)

# Scheduler metrics
SCHEDULER_QUEUE_SIZE = Gauge(
    "scheduler_queue_size",
    "Current size of the task queue"
)


class MetricsService:
    """Exposes Prometheus metrics on an HTTP endpoint."""

    def __init__(self, port: int = 9090):
        self.port = port
        self._started = False

    def start(self) -> None:
        if self._started:
            return
        start_http_server(self.port)
        self._started = True

    @staticmethod
    def record_task_start() -> None:
        TASKS_IN_PROGRESS.inc()

    @staticmethod
    def record_task_complete(task_type: str, status: str, duration: float) -> None:
        TASKS_TOTAL.labels(type=task_type, status=status).inc()
        TASK_DURATION_SECONDS.labels(type=task_type).observe(duration)
        TASKS_IN_PROGRESS.dec()

    @staticmethod
    def set_active_agents(agent_type: str, count: int) -> None:
        ACTIVE_AGENTS.labels(type=agent_type).set(count)

    @staticmethod
    def set_queue_size(size: int) -> None:
        SCHEDULER_QUEUE_SIZE.set(size)
