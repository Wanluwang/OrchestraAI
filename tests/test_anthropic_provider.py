
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from src.inference.providers.anthropic_provider import AnthropicProvider
from src.inference.schemas import InferenceConfig, InferenceResponse


@pytest.fixture
def config():
    return InferenceConfig(
        provider="anthropic",
        model="claude-sonnet-4-5",
        api_key="test-api-key",
    )


@pytest.fixture
def provider(config):
    return AnthropicProvider(config)


@pytest.mark.asyncio
async def test_generate_returns_inference_response(provider):
    mock_response = SimpleNamespace(
        model="claude-sonnet-4-5",
        content=[
            SimpleNamespace(type="text", text="Hello, "),
            SimpleNamespace(type="text", text="world!"),
        ],
        usage=SimpleNamespace(
            input_tokens=10,
            output_tokens=20,
        ),
    )

    provider.client.messages.create = AsyncMock(
        return_value=mock_response
    )

    result = await provider.generate("Say hello")

    assert isinstance(result, InferenceResponse)
    assert result.response == "Hello, world!"
    assert result.model == "claude-sonnet-4-5"


@pytest.mark.asyncio
async def test_generate_records_token_usage(provider):
    mock_response = SimpleNamespace(
        model="claude-sonnet-4-5",
        content=[
            SimpleNamespace(type="text", text="Hello")
        ],
        usage=SimpleNamespace(
            input_tokens=10,
            output_tokens=20,
        ),
    )

    provider.client.messages.create = AsyncMock(
        return_value=mock_response
    )

    result = await provider.generate("Say hello")

    assert result.usage.prompt_tokens == 10
    assert result.usage.completion_tokens == 20
    assert result.usage.total_tokens == 30


@pytest.mark.asyncio
async def test_generate_records_latency(provider):
    mock_response = SimpleNamespace(
        model="claude-sonnet-4-5",
        content=[
            SimpleNamespace(type="text", text="Hello")
        ],
        usage=SimpleNamespace(
            input_tokens=10,
            output_tokens=20,
        ),
    )

    provider.client.messages.create = AsyncMock(
        return_value=mock_response
    )

    result = await provider.generate("Say hello")

    assert result.latency_ms >= 0


@pytest.mark.asyncio
async def test_generate_stream_returns_chunks(provider):
    class MockStream:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            pass

        @property
        def text_stream(self):
            async def generate():
                yield "Hello"
                yield " world"
                yield "!"

            return generate()

    provider.client.messages.stream = lambda **kwargs: MockStream()

    result = [
        chunk
        async for chunk in provider.generate_stream("Say hello")
    ]

    assert result == ["Hello", " world", "!"]



from unittest.mock import MagicMock
from anthropic import RateLimitError, AuthenticationError


@pytest.mark.asyncio
async def test_generate_propagates_rate_limit_error(provider):
    provider.client.messages.create = AsyncMock(
        side_effect=RateLimitError(
            message="Rate limit exceeded",
            response=MagicMock(
                status_code=429,
                headers={},
            ),
            body=None,
        )
    )

    with pytest.raises(RateLimitError):
        await provider.generate("Hello")


@pytest.mark.asyncio
async def test_generate_propagates_authentication_error(provider):
    provider.client.messages.create = AsyncMock(
        side_effect=AuthenticationError(
            message="Invalid API key",
            response=MagicMock(
                status_code=401,
                headers={},
            ),
            body=None,
        )
    )

    with pytest.raises(AuthenticationError):
        await provider.generate("Hello")
