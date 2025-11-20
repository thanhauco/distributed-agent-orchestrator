# System Architecture

## Overview

The Distributed Agent Orchestration System follows a microservices-based architecture designed for high scalability and fault tolerance.

```mermaid
graph TB
    subgraph "Control Plane"
        API[API Gateway]
        SCHED[Scheduler]
        DISCO[Discovery Service]
        STATE[State Manager]
    end

    subgraph "Data Plane"
        MQ[(Message Broker)]
        DB[(PostgreSQL)]
        CACHE[(Redis Cluster)]
    end

    subgraph "Agent Pools"
        AI[AI/LLM Agents]
        MICRO[Microservice Agents]
        IOT[IoT/Edge Agents]
    end

    API --> SCHED
    SCHED --> MQ
    MQ --> AI & MICRO & IOT
    AI & MICRO & IOT --> STATE
    STATE --> CACHE & DB
    SCHED --> DISCO
```

## Components

### Scheduler

Responsible for task distribution using strategies like Round-Robin, Weighted, and Least-Connection.

### Agent Runtime

- **AI Agent**: Handles LLM processing tasks.
- **Worker Agent**: Performs generic compute tasks.
- **Edge Agent**: Lightweight runtime for IoT devices.

### Observability

Integrated with Prometheus for metrics and Jaeger for distributed tracing.
