
from src.inference.schemas import InferenceConfig
from src.inference.providers.base import BaseInferenceProvider


class InferenceProviderFactory:
    """Factory for creating LLM inference providers."""

    _providers = {}

    @classmethod
    def register(
        cls,
        provider_name: str,
        provider_class: type[BaseInferenceProvider],
    ) -> None:
        cls._providers[provider_name.lower()] = provider_class

    @classmethod
    def create(
        cls,
        config: InferenceConfig,
    ) -> BaseInferenceProvider:

        provider_class = cls._providers.get(
            config.provider.lower()
        )

        if provider_class is None:
            raise ValueError(
                f"Unsupported provider: {config.provider}"
            )

        return provider_class(config)
