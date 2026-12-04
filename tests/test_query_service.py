import pytest
from unittest.mock import AsyncMock, MagicMock
from src.services.stats import QueryStats
from src.services.query_service import QueryService
from src.api.exceptions import NoAvailableModelsError
from src.api.schemas import QueryRequest
from src.observability.metrics import MetricsCollector
from src.pipeline.query_logger import QueryLogger
from src.pipeline.statistics import PipelineStats
from src.inference.schemas import (
    InferenceConfig,
    InferenceResponse,
    TokenUsage,
)
from src.classifier.query_classifier import (
    QueryType,
    ClassificationResult,
)


@pytest.mark.asyncio
async def test_execute_success():

    # 1. Mock classifier
    classifier = MagicMock()
    classifier.classify.return_value = ClassificationResult(
        query_type=QueryType.CODE_GENERATION,
        confidence=0.95,
        keywords=["python", "function"],
    )

    # 2. Mock model registry
    model = MagicMock()
    model.model_id = "gpt-4o-mini"
    model.provider.value = "openai"

    model_registry = MagicMock()
    model_registry.get_available_models.return_value = [model]
    model_registry.list_models.return_value = [model]

    # 3. Mock model selector
    model_selector = MagicMock()
    model_selector.select.return_value = model

    # 4. Mock inference provider
    provider = MagicMock()
    provider.generate = AsyncMock(
        return_value=InferenceResponse(
            response="Here is your Python function.",
            model="gpt-4o-mini",
            usage=TokenUsage(
                prompt_tokens=50,
                completion_tokens=100,
            ),
            latency_ms=250.0,
        )
    )
    provider.close = AsyncMock()

    # 5. Mock provider factory
    provider_factory = MagicMock()
    provider_factory.create.return_value = provider

    # 6. Provider configuration
    provider_configs = {
        "openai": InferenceConfig(
            provider="openai",
            model="gpt-4o-mini",
            api_key="test-api-key",
        )
    }

    # 7. Create QueryService
    service = QueryService(
        classifier=classifier,
        model_selector=model_selector,
        model_registry=model_registry,
        provider_factory=provider_factory,
        provider_configs=provider_configs,
        stats=QueryStats(),
        metrics=MetricsCollector(),
        query_logger=AsyncMock(spec=QueryLogger),
        pipeline_stats=PipelineStats(),
    )

    # 8. Execute request
    request = QueryRequest(
        query="Write a Python function",
        user_id="user_123",
        session_id="session_abc",
    )

    result = await service.execute(request)

    # 9. Assertions
    assert result.response == "Here is your Python function."
    assert result.model_used == "gpt-4o-mini"
    assert result.query_type == "CODE_GENERATION"
    assert result.tokens_used == 150
    assert result.latency_ms == 250.0
    
    stats = service.stats.get_stats()

    assert stats["total_requests"] == 1
    assert stats["successful_requests"] == 1
    assert stats["failed_requests"] == 0
    assert stats["total_tokens"] == 150
    assert stats["average_latency_ms"] == 250
    
    # Verify QueryLogger
    service.query_logger.log.assert_awaited_once()

    log_entry = service.query_logger.log.call_args.args[0]

    assert log_entry.request_id
    assert log_entry.user_id == "user_123"
    assert log_entry.session_id == "session_abc"
    assert log_entry.query == "Write a Python function"
    assert log_entry.response == "Here is your Python function."
    assert log_entry.model == "gpt-4o-mini"
    assert log_entry.prompt_tokens == 50
    assert log_entry.completion_tokens == 100
    assert log_entry.total_tokens == 150
    assert log_entry.latency_ms == 250.0
    assert log_entry.timestamp is not None
    
    # Verify Data Pipeline statistics
    pipeline_stats = service.pipeline_stats.get_stats()

    assert pipeline_stats["total_requests"] == 1
    assert pipeline_stats["model_usage"]["gpt-4o-mini"] == 1
    assert pipeline_stats["total_tokens"] == 150
    assert pipeline_stats["avg_latency_ms"] == 250.0

    classifier.classify.assert_called_once_with(
        "Write a Python function"
    )

    model_selector.select.assert_called_once_with(
        query_type="CODE_GENERATION",
        available_models=["gpt-4o-mini"],
    )

    provider.generate.assert_awaited_once_with(
        "Write a Python function"
    )

    provider.close.assert_awaited_once()
    
@pytest.mark.asyncio
async def test_execute_closes_provider_when_generation_fails():

    # Mock classifier
    classifier = MagicMock()
    classifier.classify.return_value = ClassificationResult(
        query_type=QueryType.CODE_GENERATION,
        confidence=0.95,
        keywords=["python"],
    )

    # Mock model
    model = MagicMock()
    model.model_id = "gpt-4o-mini"
    model.provider.value = "openai"

    # Mock registry
    model_registry = MagicMock()
    model_registry.get_available_models.return_value = [model]
    model_registry.list_models.return_value = [model]

    # Mock selector
    model_selector = MagicMock()
    model_selector.select.return_value = model

    # Mock provider
    provider = MagicMock()
    provider.generate = AsyncMock(
        side_effect=RuntimeError("LLM API unavailable")
    )
    provider.close = AsyncMock()

    # Mock factory
    provider_factory = MagicMock()
    provider_factory.create.return_value = provider

    provider_configs = {
        "openai": InferenceConfig(
            provider="openai",
            model="gpt-4o-mini",
            api_key="test-api-key",
        )
    }

    service = QueryService(
        classifier=classifier,
        model_selector=model_selector,
        model_registry=model_registry,
        provider_factory=provider_factory,
        provider_configs=provider_configs,
        stats=QueryStats(),
        metrics=MetricsCollector(),
        query_logger=AsyncMock(spec=QueryLogger),
        pipeline_stats=PipelineStats(),
    )

    request = QueryRequest(
        query="Write a Python function",
        user_id="user_123",
        session_id="session_abc",
    )

    with pytest.raises(
        RuntimeError,
        match="LLM API unavailable",
    ):
        await service.execute(request)

    provider.close.assert_awaited_once()
    stats = service.stats.get_stats()

    assert stats["total_requests"] == 1
    assert stats["successful_requests"] == 0
    assert stats["failed_requests"] == 1
    assert stats["total_tokens"] == 0
    assert stats["average_latency_ms"] == 0.0
    
@pytest.mark.asyncio
async def test_execute_fails_when_no_models_available():

    classifier = MagicMock()
    classifier.classify.return_value = ClassificationResult(
        query_type=QueryType.CODE_GENERATION,
        confidence=0.95,
        keywords=["python"],
    )

    model_registry = MagicMock()
    model_registry.get_available_models.return_value = []

    model_selector = MagicMock()

    provider_factory = MagicMock()

    service = QueryService(
        classifier=classifier,
        model_selector=model_selector,
        model_registry=model_registry,
        provider_factory=provider_factory,
        provider_configs={},
        stats=QueryStats(),
        metrics=MetricsCollector(),
        query_logger=AsyncMock(spec=QueryLogger),
        pipeline_stats=PipelineStats(),
    )

    request = QueryRequest(
        query="Write a Python function",
        user_id="user_123",
        session_id="session_abc",
    )

    with pytest.raises(
        NoAvailableModelsError,
        match="No available models",
    ):
        await service.execute(request)

    model_selector.select.assert_not_called()
    provider_factory.create.assert_not_called()
    
@pytest.mark.asyncio
async def test_execute_fails_when_provider_unsupported():

    classifier = MagicMock()
    classifier.classify.return_value = ClassificationResult(
        query_type=QueryType.CODE_GENERATION,
        confidence=0.95,
        keywords=["python"],
    )

    model = MagicMock()
    model.model_id = "gemini-model"
    model.provider.value = "google"

    model_registry = MagicMock()
    model_registry.get_available_models.return_value = [model]
    model_registry.list_models.return_value = [model]

    model_selector = MagicMock()
    model_selector.select.return_value = model

    provider_factory = MagicMock()
    provider_factory.create.side_effect = ValueError(
        "Unsupported provider: google"
    )

    service = QueryService(
        classifier=classifier,
        model_selector=model_selector,
        model_registry=model_registry,
        provider_factory=provider_factory,
        provider_configs={
            "google": InferenceConfig(
                provider="google",
                model="gemini-model",
                api_key="test-api-key",
            )
        },
        stats=QueryStats(),
        metrics=MetricsCollector(),
        query_logger=AsyncMock(spec=QueryLogger),
        pipeline_stats=PipelineStats(),
    )

    request = QueryRequest(
        query="Write a Python function",
        user_id="user_123",
        session_id="session_abc",
    )

    with pytest.raises(
        ValueError,
        match="Unsupported provider: google",
    ):
        await service.execute(request)

    provider_factory.create.assert_called_once()
    
@pytest.mark.asyncio
async def test_execute_succeeds_when_query_logging_fails():

    classifier = MagicMock()
    classifier.classify.return_value = ClassificationResult(
        query_type=QueryType.CODE_GENERATION,
        confidence=0.95,
        keywords=["python"],
    )

    model = MagicMock()
    model.model_id = "gpt-4o-mini"
    model.provider.value = "openai"

    model_registry = MagicMock()
    model_registry.get_available_models.return_value = [model]
    model_registry.list_models.return_value = [model]

    model_selector = MagicMock()
    model_selector.select.return_value = model

    provider = MagicMock()
    provider.generate = AsyncMock(
        return_value=InferenceResponse(
            response="Here is your Python function.",
            model="gpt-4o-mini",
            usage=TokenUsage(
                prompt_tokens=50,
                completion_tokens=100,
            ),
            latency_ms=250.0,
        )
    )
    provider.close = AsyncMock()

    provider_factory = MagicMock()
    provider_factory.create.return_value = provider

    query_logger = AsyncMock(spec=QueryLogger)
    query_logger.log.side_effect = OSError("Disk write failed")

    pipeline_stats = PipelineStats()

    service = QueryService(
        classifier=classifier,
        model_selector=model_selector,
        model_registry=model_registry,
        provider_factory=provider_factory,
        provider_configs={
            "openai": InferenceConfig(
                provider="openai",
                model="gpt-4o-mini",
                api_key="test-api-key",
            )
        },
        stats=QueryStats(),
        metrics=MetricsCollector(),
        query_logger=query_logger,
        pipeline_stats=pipeline_stats,
    )

    request = QueryRequest(
        query="Write a Python function",
        user_id="user_123",
        session_id="session_abc",
    )

    result = await service.execute(request)

    assert result.response == "Here is your Python function."

    query_logger.log.assert_awaited_once()
    provider.close.assert_awaited_once()

    pipeline_result = pipeline_stats.get_stats()

    assert pipeline_result["total_requests"] == 1
    assert pipeline_result["total_tokens"] == 150