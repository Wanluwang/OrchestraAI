# OrchestraAI

**Intelligent Orchestration for Multi-Model AI Systems**

OrchestraAI is a modular, asynchronous AI orchestration platform built with FastAPI. It provides a unified interface for interacting with multiple LLM providers, intelligently classifying user queries, selecting appropriate models, and monitoring inference performance.

The platform is designed to simplify multi-model integration and provide a scalable foundation for AI-powered applications.

## 1. Key Features

- **Multi-Provider Inference**: Unified inference interface supporting OpenAI, Anthropic, and Mock providers.
- **Query Classification**: Automatically classifies incoming queries into categories such as code generation, analysis, summarization, and creative writing.
- **Intelligent Model Routing**: Selects suitable models based on query types, model capabilities, and routing strategies.
- **Asynchronous API**: Built with FastAPI and asynchronous Python for efficient request handling.
- **Observability**: Tracks request counts, token usage, latency, and errors through Prometheus metrics.
- **Health Monitoring**: Monitors API and inference provider health.
- **Alert Management**: Supports configurable alert rules and notification interfaces.
- **Structured Logging**: Provides request-level logging and execution tracking.
- **Docker Support**: Containerized deployment for consistent development and runtime environments.

## 2. System Architecture

```text
                    Client Applications
                            |
                            v
                    FastAPI API Gateway
                            |
             +--------------+--------------+
             |              |              |
             v              v              v
          /query          /models        /health
             |
             v
       Query Service
             |
             v
     Query Classification
             |
             v
       Model Selection
             |
             v
       Model Registry
             |
             v
      Provider Factory
             |
       +-----+------+
       |     |      |
       v     v      v
     OpenAI Claude  Mock
       |     |      |
       +-----+------+
             |
             v
      Inference Response
             |
             v
       Statistics & Logging
             |
       +-----+------+
       |            |
       v            v
   Prometheus    Alert Manager
     Metrics
```

## 3. Technology Stack

| Category | Technologies |
|---|---|
| Language | Python 3.13 |
| API Framework | FastAPI |
| ASGI Server | Uvicorn |
| Data Validation | Pydantic |
| Configuration | Pydantic Settings |
| HTTP Clients | HTTPX, AIOHTTP |
| LLM Providers | OpenAI, Anthropic |
| Monitoring | Prometheus Client |
| Logging | Structlog |
| Testing | Pytest, Pytest-Asyncio, Pytest-Cov |
| Containerization | Docker |

## 4. Project Structure

```text
OrchestraAI/
├── src/
│   ├── api/
│   │   ├── dependencies.py
│   │   ├── exceptions.py
│   │   ├── main.py
│   │   ├── routes.py
│   │   └── schemas.py
│   ├── classifier/
│   ├── inference/
│   │   ├── providers/
│   │   ├── factory.py
│   │   ├── registration.py
│   │   └── schemas.py
│   ├── observability/
│   │   ├── alerting/
│   │   ├── health.py
│   │   ├── logging.py
│   │   └── metrics.py
│   ├── pipeline/
│   ├── router/
│   ├── services/
│   └── config.py
├── tests/
├── config/
├── data/
├── logs/
├── models/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .dockerignore
└── README.md
```

## 5. Installation

### Prerequisites

- Python 3.13+
- pip
- Docker (optional, for containerized deployment)

### Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd OrchestraAI
```

### Create a Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## 6. Configuration

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=
ANTHROPIC_API_KEY=

INFERENCE_TIMEOUT=30.0
INFERENCE_MAX_RETRIES=3
INFERENCE_TEMPERATURE=0.7
INFERENCE_MAX_TOKENS=1024
```

API keys are optional when using the Mock provider.

**Security:** Never commit `.env` or expose API keys in source code or public repositories.

## 7. Running the Application

### Local Development

Start the FastAPI server:

```bash
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

The application will be available at:

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Docker Deployment

Build the Docker image:

```bash
docker build -t orchestra-ai:0.1.0 .
```

Run the container:

```bash
docker run --env-file .env -p 8000:8000 orchestra-ai:0.1.0
```

Verify the application:

```bash
curl http://localhost:8000/
```

Expected response:

```json
{
  "name": "OrchestraAI",
  "version": "0.1.0",
  "status": "running"
}
```

## 8. API Documentation

The application currently exposes the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Health status and component monitoring |
| POST | `/query` | Execute an AI query |
| GET | `/models` | List registered models |
| GET | `/stats` | Retrieve inference statistics |
| GET | `/metrics` | Expose Prometheus metrics |

### Example: Health Check

```bash
curl http://localhost:8000/health
```

### Example: List Available Models

```bash
curl http://localhost:8000/models
```

### Example: Execute a Query

Use the interactive Swagger documentation at:

http://localhost:8000/docs

Open `POST /query` to inspect the request schema and execute an inference request.

### Example: Retrieve Statistics

```bash
curl http://localhost:8000/stats
```

### Example: Prometheus Metrics

```bash
curl http://localhost:8000/metrics
```

## 9. Testing

OrchestraAI uses Pytest for automated testing and Pytest-Cov for code coverage measurement.

Run the test suite:

```bash
pytest
```

Run tests with coverage:

```bash
pytest --cov=src --cov-report=term-missing --cov-report=html
```

### Test Results

Latest verified test results:

| Metric | Result |
|---|---:|
| Total Tests Passed | 105 |
| Failed Tests | 0 |
| Total Statements | 842 |
| Code Coverage | **92%** |
| Required Coverage | 70% |

The project currently exceeds the minimum coverage requirement by 22 percentage points.

View the HTML coverage report:

```bash
open htmlcov/index.html
```

## 10. Monitoring and Observability

OrchestraAI exposes Prometheus-compatible metrics, including:

- `orchestraai_requests_total`
- `orchestraai_tokens_total`
- `orchestraai_request_latency_seconds`
- `orchestraai_requests_in_progress`
- `orchestraai_model_selections_total`
- `orchestraai_errors_total`

Additional observability capabilities include:

- Structured application logging
- Request-level execution tracking
- Provider health monitoring
- Configurable alert rules
- Alert history management

## 11. Deployment

The project includes a Dockerfile for containerized deployment.

Build:

```bash
docker build -t orchestra-ai:0.1.0 .
```

Run:

```bash
docker run --env-file .env -p 8000:8000 orchestra-ai:0.1.0
```

The container exposes port `8000`.

For production deployment, additional considerations include:

- Secure API key management
- Persistent storage for logs and runtime data
- Container restart policies
- Reverse proxy and HTTPS configuration
- Resource limits and monitoring
- Production-grade logging and alert delivery

## 12. Future Improvements

Potential future enhancements include:

- Advanced routing strategies based on latency, cost, and model capabilities
- Redis-based caching and distributed state management
- Streaming inference responses
- Rate limiting and request throttling
- Distributed tracing
- Enhanced provider fallback and retry mechanisms
- Docker Compose deployment with monitoring services
- Production deployment on cloud infrastructure

## 13. License

Add your chosen license before publishing this project publicly.

---

**OrchestraAI — One Unified Interface, Multiple AI Models, Intelligent Orchestration.**