# Architecture Documentation

## System Overview

The Distributed Agent Orchestration System is a production-grade platform for managing AI agents, microservices, and IoT devices at scale.

## Core Components

### 1. Control Plane

#### Discovery Service (`src/core/discovery.py`)

- Maintains real-time registry of all active agents
- Tracks heartbeats and automatically marks stale agents as FAILED
- Provides capability-based agent lookups
- Background pruning of dead agents

#### Scheduler (`src/scheduler/scheduler.py`)

- Priority-based task queue using heap data structure
- Weighted load balancing across agent pools
- Dependency resolution for task chains
- Capability-aware agent selection

#### REST Gateway (`src/api/rest_gateway.py`)

- FastAPI-based HTTP API
- Lifespan management for startup/shutdown
- Endpoints: `/health`, `/api/v1/tasks`, `/api/v1/agents`

### 2. Data Plane

#### Message Broker (`src/broker/redis_broker.py`)

- Redis PubSub for inter-component messaging
- Topic-based routing (e.g., `agent.{id}.tasks`)
- Background listener task for async message handling
- JSON serialization for all messages

#### State Store (`src/state/state_store.py`)

- Redis-backed key-value persistence
- TTL support for expiring data
- Distributed locking via SETNX

### 3. Agent Runtime

#### Base Agent (`src/agents/base.py`)

- Abstract lifecycle: `start()`, `stop()`
- Automatic heartbeat reporting
- Task message handling and result publishing
- Error handling with status updates

#### Specialized Agents

- **AI Agent**: LLM-based reasoning tasks
- **Worker Agent**: HTTP requests, data transformations
- **Edge Agent**: IoT sensor readings

### 4. Resilience Patterns

#### Circuit Breaker (`src/core/resilience.py`)

- States: CLOSED → OPEN → HALF_OPEN
- Configurable failure threshold and recovery timeout
- Automatic state transitions

#### Retry Decorator

- Exponential backoff
- Configurable attempt count and delay

### 5. Observability

#### Prometheus Metrics (`src/observability/metrics.py`)

- Task counters (total, in-progress)
- Duration histograms with buckets
- Active agent gauges
- Queue size tracking

#### OpenTelemetry Tracing (`src/observability/tracing.py`)

- OTLP exporter for Jaeger/collectors
- Context manager for easy span creation
- Automatic error recording

## Data Flow

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │ HTTP Request
       ▼
┌─────────────┐
│  REST API   │──────────────────────┐
└──────┬──────┘                      │
       │                              │
       ▼                              ▼
┌─────────────┐              ┌─────────────┐
│  Scheduler  │◄────────────►│  Discovery  │
└──────┬──────┘              └─────────────┘
       │ Publish to agent topic
       ▼
┌─────────────┐
│ Redis PubSub│
└──────┬──────┘
       │
       ├─────────────┬─────────────┐
       ▼             ▼             ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│  AI Agent   │ │   Worker    │ │    Edge     │
└──────┬──────┘ └──────┬──────┘ └──────┬──────┘
       │               │               │
       └───────────────┴───────────────┘
                       │
                       ▼ Publish result
               ┌─────────────┐
               │ Redis PubSub│
               └─────────────┘
```

## Deployment

### Local Development

```bash
docker-compose up -d
python main.py
```

### Kubernetes

```bash
kubectl apply -f k8s/deployment.yaml
```

### Cloud Providers

Use adapters in `src/cloud/adapters.py`:

- AWS (ECS/Fargate)
- GCP (Cloud Run)
- Azure (Container Apps)
