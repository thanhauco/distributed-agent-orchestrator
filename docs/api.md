# API Reference

## Base URL

```
http://localhost:8000
```

## Endpoints

### Health Check

```http
GET /health
```

**Response:**

```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

---

### List Agents

```http
GET /api/v1/agents
```

**Response:**

```json
[
  {
    "id": "a1b2c3d4-e5f6-...",
    "name": "AI-Agent-01",
    "type": "ai",
    "status": "ready",
    "capabilities": [{ "name": "llm", "version": "1.0.0" }]
  }
]
```

---

### Submit Task

```http
POST /api/v1/tasks
Content-Type: application/json
```

**Request Body:**

```json
{
  "name": "Analyze Data",
  "type": "llm_analysis",
  "priority": 80,
  "payload": {
    "prompt": "Analyze this text...",
    "required_capability": "llm"
  },
  "dependencies": []
}
```

**Response:**

```json
{
  "task_id": "f8e7d6c5-b4a3-...",
  "status": "queued"
}
```

---

### Get Task Status

```http
GET /api/v1/tasks/{task_id}
```

**Response:**

```json
{
  "task_id": "f8e7d6c5-b4a3-...",
  "status": "completed",
  "result": {
    "analysis": "Positive sentiment detected",
    "confidence": 0.92
  }
}
```

---

## Task Types

| Type             | Description             | Required Capability |
| ---------------- | ----------------------- | ------------------- |
| `llm_analysis`   | LLM-based text analysis | `llm`               |
| `http_request`   | External HTTP call      | `http_request`      |
| `transformation` | Data transformation     | `transformation`    |
| `sensor_read`    | IoT sensor reading      | `sensor_read`       |

## Priority Levels

| Range  | Level    | Description           |
| ------ | -------- | --------------------- |
| 80-100 | Critical | Immediate processing  |
| 50-79  | High     | Priority processing   |
| 20-49  | Normal   | Standard queue        |
| 0-19   | Low      | Background processing |

## Error Responses

```json
{
  "detail": "Task not found"
}
```

| Status Code | Description           |
| ----------- | --------------------- |
| 400         | Invalid request body  |
| 404         | Resource not found    |
| 500         | Internal server error |
