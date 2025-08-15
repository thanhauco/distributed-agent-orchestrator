# Distributed Agent Orchestration System

A **production-grade, cloud-agnostic platform** for orchestrating AI agents, microservices, and IoT devices at scale.

![Python](https://img.shields.io/badge/python-3.12+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Version](https://img.shields.io/badge/version-1.0.0-orange.svg)

## Architecture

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

## Features

| Category          | Features                                                       |
| ----------------- | -------------------------------------------------------------- |
| **Core**          | Pydantic V2 models, Async SQLAlchemy, Redis PubSub             |
| **Agents**        | AI/LLM, Worker, Edge with lifecycle management                 |
| **Scheduler**     | Priority queue, weighted load balancing, dependency resolution |
| **Resilience**    | Circuit breaker, exponential backoff retry                     |
| **Observability** | Prometheus metrics, OpenTelemetry tracing                      |
| **Cloud**         | AWS, GCP, Azure adapters                                       |
| **DevOps**        | Multi-stage Docker, K8s manifests (HPA)                        |

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Start API server
uvicorn src.api.rest_gateway:app --reload

# Use CLI
python -m src.cli.main status
```

## Project Structure

```
src/
├── agents/       # Agent base class and implementations
├── api/          # REST gateway and gRPC definitions
├── broker/       # Message broker abstraction (Redis)
├── cli/          # CLI tool (Typer)
├── cloud/        # Cloud provider adapters
├── core/         # Models, config, logging, resilience
├── observability/# Prometheus metrics, OpenTelemetry tracing
├── scheduler/    # Priority queue, load balancer, scheduler
├── scaling/      # Autoscaler
└── state/        # Distributed state store and locking
```

## Environment Variables

| Variable                      | Default                    | Description             |
| ----------------------------- | -------------------------- | ----------------------- |
| `DATABASE_URL`                | `postgresql+asyncpg://...` | PostgreSQL connection   |
| `REDIS_URL`                   | `redis://localhost:6379`   | Redis connection        |
| `LOG_LEVEL`                   | `INFO`                     | Logging level           |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | -                          | OpenTelemetry collector |

## License

MIT
