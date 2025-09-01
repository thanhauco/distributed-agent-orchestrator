# Distributed Agent Orchestration System

A **production-grade, cloud-agnostic platform** for orchestrating AI agents, microservices, and IoT devices at scale.

![Python](https://img.shields.io/badge/python-3.12+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Version](https://img.shields.io/badge/version-1.0.0-orange.svg)

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

```bash
# Start full stack with all infrastructure
docker-compose up -d

# View logs
docker-compose logs -f api
```

**Services:**
| Service | URL | Description |
|---------|-----|-------------|
| API Gateway | http://localhost:8000 | REST API |
| Prometheus | http://localhost:9091 | Metrics dashboard |
| Jaeger UI | http://localhost:16686 | Distributed tracing |
| Redis | localhost:6379 | Message broker |
| PostgreSQL | localhost:5432 | Database |

### Option 2: Local Development

```bash
# 1. Start Redis and PostgreSQL (via Docker or local install)
docker run -d -p 6379:6379 redis:7-alpine
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres postgres:16-alpine

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the demo
python main.py

# 4. Or start the API server
uvicorn src.api.rest_gateway:app --reload
```

---

## 📋 Testing Full Features

### Run the Demo Script

```bash
python main.py
```

**Output:**

```
==============================================================
🚀 Distributed Agent Orchestration System - Demo
==============================================================

📡 Connecting to infrastructure...
  ✓ Redis connected
  ✓ Metrics server started on :9090

🤖 Registering agents...
✓ Registered AI-Agent-01
✓ Registered AI-Agent-02
✓ Registered Worker-01
✓ Registered Worker-02
✓ Registered Worker-03
✓ Registered Edge-Device-01
✓ Registered Edge-Device-02
  ✓ 7 agents registered

📊 Active agents: 7
  - AI-Agent-01 (ai)
  - AI-Agent-02 (ai)
  - Worker-01 (worker)
  ...

📝 Submitting sample tasks:
  → Analyze Customer Feedback (priority=90)
  → Fetch Weather Data (priority=50)
  → Process Sales Report (priority=60)
  → Read Temperature Sensor (priority=20)
  → Generate Summary Report (priority=80)

🗄️ State Store Operations:
  → Set counter to 0
  → Get counter: 0
  → Set session with 60s TTL
  → Session exists: True

⏳ System running. Press Ctrl+C to stop...
   → REST API: http://localhost:8000
   → Metrics:  http://localhost:9090/metrics
```

### Test the REST API

```bash
# Health check
curl http://localhost:8000/health

# List agents
curl http://localhost:8000/api/v1/agents

# Submit a task
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Custom Task",
    "type": "http_request",
    "priority": 75,
    "payload": {"url": "https://api.example.com"}
  }'

# Get task status
curl http://localhost:8000/api/v1/tasks/{task_id}
```

### Run Unit Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test file
pytest tests/unit/test_models.py -v
```

---

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "Control Plane"
        API[REST/gRPC Gateway]
        SCHED[Scheduler]
        DISCO[Discovery Service]
    end

    subgraph "Data Plane"
        MQ[(Redis PubSub)]
        DB[(PostgreSQL)]
        STATE[(State Store)]
    end

    subgraph "Agent Pools"
        AI[AI Agents]
        WORKER[Worker Agents]
        EDGE[Edge Agents]
    end

    API --> SCHED --> MQ --> AI & WORKER & EDGE
    AI & WORKER & EDGE --> STATE --> MQ
    SCHED --> DISCO
```

---

## 📁 Project Structure

```
├── main.py                 # Demo entry point
├── docker-compose.yml      # Full stack development
├── requirements.txt        # Python dependencies
├── src/
│   ├── agents/            # Agent implementations
│   │   ├── base.py        # Abstract BaseAgent
│   │   ├── ai_agent.py    # LLM-based agent
│   │   ├── worker_agent.py# General purpose worker
│   │   └── edge_agent.py  # IoT/Edge device agent
│   ├── api/
│   │   ├── proto/         # gRPC definitions
│   │   └── rest_gateway.py# FastAPI REST API
│   ├── broker/            # Message broker
│   │   ├── base.py        # Abstract interface
│   │   └── redis_broker.py# Redis implementation
│   ├── cli/               # CLI tool
│   ├── cloud/             # Cloud provider adapters
│   ├── core/              # Core infrastructure
│   │   ├── config.py      # Settings (env vars)
│   │   ├── database.py    # SQLAlchemy models
│   │   ├── discovery.py   # Agent registry
│   │   ├── models.py      # Domain models
│   │   └── resilience.py  # Circuit breaker, retry
│   ├── observability/     # Metrics & tracing
│   ├── scaling/           # Autoscaler
│   ├── scheduler/         # Task scheduling
│   └── state/             # Distributed state
├── tests/
│   └── unit/              # Unit tests
├── k8s/                   # Kubernetes manifests
└── docker/                # Dockerfiles
```

---

## ⚙️ Configuration

| Variable                      | Default                                                              | Description                        |
| ----------------------------- | -------------------------------------------------------------------- | ---------------------------------- |
| `DATABASE_URL`                | `postgresql+asyncpg://postgres:postgres@localhost:5432/agent_system` | PostgreSQL connection              |
| `REDIS_URL`                   | `redis://localhost:6379/0`                                           | Redis connection                   |
| `LOG_LEVEL`                   | `INFO`                                                               | Logging level                      |
| `HEARTBEAT_INTERVAL`          | `10`                                                                 | Agent heartbeat interval (seconds) |
| `AGENT_TIMEOUT`               | `30`                                                                 | Agent timeout threshold (seconds)  |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | -                                                                    | OpenTelemetry collector endpoint   |

---

## 🧪 Real-World Scenarios

### Scenario 1: AI Text Analysis Pipeline

```python
# Submit an LLM task
task = Task(
    name="Sentiment Analysis",
    type="llm_analysis",
    priority=90,
    payload={
        "prompt": "Analyze sentiment: 'Great product, fast shipping!'",
        "required_capability": "llm"
    }
)
await scheduler.submit_task(task)
```

### Scenario 2: Data Processing Workflow

```python
# Chained tasks with dependencies
extract_task = Task(name="Extract Data", type="http_request", priority=80)
transform_task = Task(name="Transform", type="transformation", priority=70,
                      dependencies=[extract_task.id])
load_task = Task(name="Load to DB", type="db_write", priority=60,
                 dependencies=[transform_task.id])
```

### Scenario 3: IoT Sensor Monitoring

```python
# Edge device reading
task = Task(
    name="Temperature Check",
    type="sensor_read",
    priority=50,
    payload={"sensor": "temperature", "location": "factory-floor"}
)
```

---

## 📊 Monitoring

### Prometheus Metrics

Access: http://localhost:9091

Key metrics:

- `agent_tasks_total` - Total tasks processed
- `agent_task_duration_seconds` - Task execution time histogram
- `agent_active_count` - Active agents by type
- `scheduler_queue_size` - Current task queue depth

### Jaeger Tracing

Access: http://localhost:16686

View distributed traces across all system components.

---

## 🔧 CLI Usage

```bash
# Show cluster status
python -m src.cli.main status

# List active agents
python -m src.cli.main agents

# Submit a task
python -m src.cli.main submit "My Task" http_request --priority 75

# View agent logs
python -m src.cli.main logs <agent-id>
```

---

## License

MIT
