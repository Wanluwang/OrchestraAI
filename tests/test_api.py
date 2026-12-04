from src.api.main import app
from src.api.dependencies import get_query_service
from fastapi.testclient import TestClient

client = TestClient(app)
def test_query_returns_503_when_no_models_available():

    class FailingQueryService:
        async def execute(self, request):
            from src.api.exceptions import NoAvailableModelsError
            raise NoAvailableModelsError("No available models")

    app.dependency_overrides[get_query_service] = (
        lambda: FailingQueryService()
    )

    response = client.post(
        "/query",
        json={
            "query": "Write a Python function",
            "user_id": "user_123",
            "session_id": "session_abc",
        },
    )

    assert response.status_code == 503

    data = response.json()
    assert data["error"] == "ServiceUnavailable"
    assert data["message"] == "No available models"
    
def test_query_returns_500_when_provider_config_missing():

    class FailingQueryService:
        async def execute(self, request):
            from src.api.exceptions import ProviderConfigurationError
            raise ProviderConfigurationError(
                "Missing provider configuration: anthropic"
            )

    app.dependency_overrides[get_query_service] = (
        lambda: FailingQueryService()
    )

    response = client.post(
        "/query",
        json={
            "query": "Explain neural networks",
            "user_id": "user_123",
            "session_id": "session_abc",
        },
    )

    assert response.status_code == 500

    data = response.json()
    assert data["error"] == "ProviderConfigurationError"
    assert data["message"] == (
        "Missing provider configuration: anthropic"
    )

    app.dependency_overrides.pop(get_query_service, None)
    
def test_list_models():
    from unittest.mock import MagicMock

    class FakeModel:
        model_id = "gpt-4o-mini"
        provider = MagicMock(value="openai")
        enabled = True
        capabilities = [
            MagicMock(value="code"),
            MagicMock(value="analysis"),
        ]

    class FakeRegistry:
        def list_models(self):
            return [FakeModel()]

    class FakeQueryService:
        model_registry = FakeRegistry()

    app.dependency_overrides[get_query_service] = (
        lambda: FakeQueryService()
    )

    response = client.get("/models")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["model_id"] == "gpt-4o-mini"
    assert data[0]["provider"] == "openai"
    assert data[0]["enabled"] is True
    assert data[0]["capabilities"] == ["code", "analysis"]

    app.dependency_overrides.pop(get_query_service, None)
    
def test_get_stats():
    from src.services.stats import QueryStats

    class FakeQueryService:
        def __init__(self):
            self.stats = QueryStats()
            self.stats.record_success(
                tokens_used=350,
                latency_ms=1200.5,
            )
            self.stats.record_failure()

    app.dependency_overrides[get_query_service] = (
        lambda: FakeQueryService()
    )

    response = client.get("/stats")

    assert response.status_code == 200

    data = response.json()

    assert data["total_requests"] == 2
    assert data["successful_requests"] == 1
    assert data["failed_requests"] == 1
    assert data["total_tokens"] == 350
    assert data["average_latency_ms"] == 1200.5

    app.dependency_overrides.pop(get_query_service, None)
    
from unittest.mock import AsyncMock, MagicMock
from src.api.main import app

import pytest
@pytest.mark.asyncio
async def test_lifespan_flushes_query_logger_on_shutdown():
    query_logger = MagicMock()
    query_logger.flush = AsyncMock()

    app.state.query_logger = query_logger

    async with app.router.lifespan_context(app):
        pass

    query_logger.flush.assert_awaited_once()

    del app.state.query_logger