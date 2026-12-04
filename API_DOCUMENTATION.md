# OrchestraAI API Documentation

## 1. Overview

OrchestraAI provides a RESTful API for intelligent multi-model AI orchestration.

**Base URL:** `http://localhost:8000`

**API Framework:** FastAPI

**Data Format:** JSON

**Interactive Documentation:** `/docs`

## 2. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Service health status |
| POST | `/query` | Execute an AI query |
| GET | `/models` | List available models |
| GET | `/stats` | Retrieve query statistics |
| GET | `/metrics` | Prometheus metrics |

## 3. Application Information

### GET /

Returns basic application information.

**Example Response**

```json
{
  "name": "OrchestraAI",
  "version": "0.1.0",
  "status": "running"
}
```

## 4. Health Check

### GET /health

Checks the health status of the application and its components.

**Response Model:** `HealthResponse`

**Example Response**

```json
{
  "status": "degraded",
  "components": {
    "api": "up",
    "openai": "down",
    "anthropic": "down"
  },
  "uptime_seconds": 225.53
}
```

The component values above are illustrative. Actual provider status depends on runtime configuration and availability.

## 5. Execute Query

### POST /query

Submits a query for classification, model selection, and inference.

**Request Model:** `QueryRequest`

**Response Model:** `QueryResponse`

**Example Request**

Refer to the `QueryRequest` schema in `/docs` for the exact supported request fields.

**Example Response**

```json
{
  "response": "This is a mocked response to: string",
  "model_used": "mock-model",
  "query_type": "GENERAL",
  "tokens_used": 8,
  "latency_ms": 1487.22,
  "timestamp": "2026-12-04T02:49:12.647921Z"
}
```

The response above is an example from a successful Mock Provider request.

## 6. List Models

### GET /models

Returns registered models and their configuration.

**Response Model:** `list[ModelResponse]`

**Example Response**

```json
[
  {
    "model_id": "mock-model",
    "provider": "mock",
    "enabled": true,
    "capabilities": [
      "general",
      "analysis",
      "creative_writing",
      "code",
      "summarization"
    ]
  }
]
```

## 7. Query Statistics

### GET /stats

Returns aggregate query statistics.

**Response Model:** `StatsResponse`

**Example Response**

```json
{
  "total_requests": 0,
  "successful_requests": 0,
  "failed_requests": 0,
  "total_tokens": 0,
  "average_latency_ms": 0.0
}
```

Values depend on the requests processed by the application.

## 8. Prometheus Metrics

### GET /metrics

Exposes application metrics in Prometheus text exposition format.

**Content-Type:** `text/plain; version=1.0.0; charset=utf-8`

Available metrics:

| Metric | Type | Description |
|---|---|---|
| `orchestraai_requests_total` | Counter | Total requests |
| `orchestraai_tokens_total` | Counter | Total tokens consumed |
| `orchestraai_request_latency_seconds` | Histogram | Request latency distribution |
| `orchestraai_requests_in_progress` | Gauge | Requests currently being processed |
| `orchestraai_model_selections_total` | Counter | Total model selections |
| `orchestraai_errors_total` | Counter | Total errors |

## 9. HTTP Status Codes

| Status Code | Meaning |
|---|---|
| 200 | Request successful |
| 4xx | Client-side request error |
| 5xx | Server-side error |

Specific error response formats depend on the endpoint and exception handler.

## 10. Interactive API Documentation

Start the application and visit:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI JSON: `http://localhost:8000/openapi.json`