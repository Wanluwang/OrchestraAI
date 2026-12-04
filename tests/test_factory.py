
import pytest

from src.inference.factory import InferenceProviderFactory
from src.inference.providers.base import BaseInferenceProvider
from src.inference.schemas import InferenceConfig


class MockProvider(BaseInferenceProvider):

    async def generate(self, prompt: str):
        pass

    async def generate_stream(self, prompt: str):
        yield ""

    async def close(self):
        pass


def test_register_and_create_provider():
    InferenceProviderFactory.register(
        "mock",
        MockProvider,
    )

    config = InferenceConfig(
        provider="mock",
        model="mock-model",
    )

    provider = InferenceProviderFactory.create(config)

    assert isinstance(provider, MockProvider)


def test_create_unsupported_provider():
    config = InferenceConfig(
        provider="unknown",
        model="unknown-model",
    )

    with pytest.raises(ValueError, match="Unsupported provider"):
        InferenceProviderFactory.create(config)
