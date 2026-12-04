
from src.inference.factory import InferenceProviderFactory
from src.inference.providers.openai_provider import OpenAIProvider
from src.inference.providers.anthropic_provider import AnthropicProvider
from src.inference.providers.mock_provider import MockProvider


def register_providers() -> None:
    InferenceProviderFactory.register(
        "openai",
        OpenAIProvider,
    )

    InferenceProviderFactory.register(
        "anthropic",
        AnthropicProvider,
    )
    
    InferenceProviderFactory.register("mock", MockProvider)
