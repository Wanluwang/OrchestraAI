# OrchestraAI Deployment Guide

## 1. Overview

This guide explains how to install, configure, build, and run OrchestraAI locally or inside a Docker container.

OrchestraAI is a FastAPI-based multi-model AI orchestration service.

### Deployment Environment

| Component | Version / Configuration |
|---|---|
| Python | 3.13 |
| FastAPI | 0.100+ |
| Uvicorn | 0.23+ |
| Docker Engine | 27.5.1 (verified environment) |
| Application Port | 8000 |
| Container Base Image | python:3.13-slim |

## 2. Prerequisites

For local deployment:

- Python 3.13 or later
- pip
- Git

For Docker deployment:

- Docker Desktop or Docker Engine
- Docker CLI
- A running Docker daemon

Verify Docker installation:

```bash
docker --version
docker info
```

## 3. Environment Configuration

Create a `.env` file in the project root.

```env
OPENAI_API_KEY=
ANTHROPIC_API_KEY=

INFERENCE_TIMEOUT=30.0
INFERENCE_MAX_RETRIES=3
INFERENCE_TEMPERATURE=0.7
INFERENCE_MAX_TOKENS=1024
```

API keys are optional when running with the Mock Provider.

**Security considerations:**

- Never commit `.env` to Git.
- Use `.env.example` as a configuration template.
- Do not embed API keys in the Docker image.
- Use a secure secrets-management solution for production deployments.

## 4. Local Deployment

### Step 1: Create a Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 3: Start the Application

```bash
python -m uvicorn src.api.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --reload
```

### Step 4: Verify the Application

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

Access the API documentation:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 5. Docker Deployment

### Step 1: Build the Docker Image

Run from the project root:

```bash
docker build -t orchestra-ai:0.1.0 .
```

The Dockerfile:

- Uses Python 3.13 slim as the base image.
- Installs dependencies from requirements.txt.
- Copies application source and configuration.
- Creates runtime directories.
- Exposes port 8000.
- Starts the FastAPI application using Uvicorn.

### Step 2: Run the Container

```bash
docker run \
    --env-file .env \
    -p 8000:8000 \
    orchestra-ai:0.1.0
```

The application listens on port 8000 inside the container.

The port mapping makes it accessible through port 8000 on the host.

### Step 3: Verify the Container

Open another terminal:

```bash
docker ps
```

Verify the application:

```bash
curl http://localhost:8000/
```

Check health:

```bash
curl http://localhost:8000/health
```

Check registered models:

```bash
curl http://localhost:8000/models
```

Check Prometheus metrics:

```bash
curl http://localhost:8000/metrics
```

### Step 4: Stop the Container

Find the container ID:

```bash
docker ps
```

Stop it:

```bash
docker stop <container_id>
```

### Step 5: View Container Logs

```bash
docker logs <container_id>
```

Follow logs continuously:

```bash
docker logs -f <container_id>
```

## 6. Docker Image Management

List local images:

```bash
docker images
```

Remove the application image:

```bash
docker rmi orchestra-ai:0.1.0
```

Rebuild after source changes:

```bash
docker build -t orchestra-ai:0.1.0 .
```

## 7. Testing Before Deployment

Run automated tests:

```bash
pytest
```

Generate coverage reports:

```bash
pytest --cov=src \
    --cov-report=term-missing \
    --cov-report=html
```

Current verified test results:

| Metric | Result |
|---|---:|
| Tests Passed | 105 |
| Code Coverage | 92% |
| Minimum Required Coverage | 70% |

## 8. Troubleshooting

### Docker daemon is not running

Check Docker Desktop and verify:

```bash
docker info
```

### Port 8000 is already in use

Identify the process:

```bash
lsof -i :8000
```

Stop the conflicting process if appropriate, or map another host port:

```bash
docker run --env-file .env -p 8001:8000 orchestra-ai:0.1.0
```

The application will then be accessible at:

http://localhost:8001

### Docker image not found

Build the image before running the container:

```bash
docker build -t orchestra-ai:0.1.0 .
```

### Application fails during startup

Inspect container logs:

```bash
docker logs <container_id>
```

Check dependency installation, environment configuration, and the application entry point:

```text
src.api.main:app
```

### Provider reports unavailable

Check API key configuration and provider connectivity.

If no API keys are configured, OrchestraAI can use its Mock Provider configuration.

## 9. Production Deployment Considerations

Before deploying to production, consider:

- Running without Uvicorn development reload.
- Using HTTPS behind a reverse proxy.
- Managing API keys through secure secrets management.
- Configuring container restart policies.
- Persisting application logs and required runtime data.
- Applying CPU and memory resource limits.
- Setting up centralized monitoring and alert delivery.
- Configuring appropriate network and access controls.
- Adding deployment health checks.

The current Docker deployment is a verified development deployment. Production hardening and cloud deployment require additional configuration.

## 10. Deployment Verification Checklist

- [ ] Python dependencies installed successfully.
- [ ] Environment variables configured.
- [ ] Application starts locally.
- [ ] Docker image builds successfully.
- [ ] Docker container starts successfully.
- [ ] Root endpoint returns HTTP 200.
- [ ] Health endpoint responds.
- [ ] Model registry endpoint responds.
- [ ] Query endpoint executes a Mock Provider request.
- [ ] Statistics endpoint responds.
- [ ] Prometheus metrics endpoint responds.

---

**Deployment Status:** Docker image build and local container startup have been verified for OrchestraAI.