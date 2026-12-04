
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from src.inference.providers.openai_provider import OpenAIProvider
from src.inference.schemas import InferenceConfig, InferenceResponse


@pytest.fixture
def config():
    return InferenceConfig(
        provider="openai",
        model="gpt-4o",
        api_key="test-api-key",
    )


@pytest.fixture
def provider(config):
    return OpenAIProvider(config)


@pytest.mark.asyncio
async def test_generate_returns_inference_response(provider):
    mock_response = SimpleNamespace(
        model="gpt-4o",
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content="Hello, world!")
            )
        ],
        usage=SimpleNamespace(
            prompt_tokens=10,
            completion_tokens=20,
            total_tokens=30,
        ),
    )

    provider.client.chat.completions.create = AsyncMock(
        return_value=mock_response
    )

    result = await provider.generate("Say hello")

    assert isinstance(result, InferenceResponse)
    assert result.response == "Hello, world!"
    assert result.model == "gpt-4o"


@pytest.mark.asyncio
async def test_generate_records_token_usage(provider):
    mock_response = SimpleNamespace(
        model="gpt-4o",
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content="Hello")
            )
        ],
        usage=SimpleNamespace(
            prompt_tokens=10,
            completion_tokens=20,
            total_tokens=30,
        ),
    )

    provider.client.chat.completions.create = AsyncMock(
        return_value=mock_response
    )

    result = await provider.generate("Say hello")

    assert result.usage.prompt_tokens == 10
    assert result.usage.completion_tokens == 20
    assert result.usage.total_tokens == 30


@pytest.mark.asyncio
async def test_generate_records_latency(provider):
    mock_response = SimpleNamespace(
        model="gpt-4o",
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content="Hello")
            )
        ],
        usage=None,
    )

    provider.client.chat.completions.create = AsyncMock(
        return_value=mock_response
    )

    result = await provider.generate("Say hello")

    assert result.latency_ms >= 0


@pytest.mark.asyncio
async def test_generate_handles_empty_content(provider):
    mock_response = SimpleNamespace(
        model="gpt-4o",
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=None)
            )
        ],
        usage=None,
    )

    provider.client.chat.completions.create = AsyncMock(
        return_value=mock_response
    )

    result = await provider.generate("Say hello")

    assert result.response == ""


@pytest.mark.asyncio
async def test_generate_stream_returns_chunks(provider):
    async def mock_stream():
        chunks = [
            SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        delta=SimpleNamespace(content="Hello")
                    )
                ]
            ),
            SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        delta=SimpleNamespace(content=" world")
                    )
                ]
            ),
            SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        delta=SimpleNamespace(content="!")
                    )
                ]
            ),
        ]

        for chunk in chunks:
            yield chunk

    provider.client.chat.completions.create = AsyncMock(
        return_value=mock_stream()
    )

    result = []

    async for chunk in provider.generate_stream("Say hello"):
        result.append(chunk)

    assert result == ["Hello", " world", "!"]


@pytest.mark.asyncio
async def test_generate_stream_skips_empty_chunks(provider):
    async def mock_stream():
        chunks = [
            SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        delta=SimpleNamespace(content="Hello")
                    )
                ]
            ),
            SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        delta=SimpleNamespace(content=None)
                    )
                ]
            ),
            SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        delta=SimpleNamespace(content="!")
                    )
                ]
            ),
        ]

        for chunk in chunks:
            yield chunk

    provider.client.chat.completions.create = AsyncMock(
        return_value=mock_stream()
    )

    result = [
        chunk
        async for chunk in provider.generate_stream("Say hello")
    ]

    assert result == ["Hello", "!"]



from openai import AuthenticationError, RateLimitError


@pytest.mark.asyncio
async def test_generate_propagates_rate_limit_error(provider):
    provider.client.chat.completions.create = AsyncMock(
        side_effect=RateLimitError(
            message="Rate limit exceeded",
            response=MagicMock(status_code=429, headers={}),
            body=None,
        )
    )

    with pytest.raises(RateLimitError):
        await provider.generate("Hello")


@pytest.mark.asyncio
async def test_generate_propagates_authentication_error(provider):
    provider.client.chat.completions.create = AsyncMock(
        side_effect=AuthenticationError(
            message="Invalid API key",
            response=MagicMock(status_code=401, headers={}),
            body=None,
        )
    )

    with pytest.raises(AuthenticationError):
        await provider.generate("Hello")
