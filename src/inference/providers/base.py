
from abc import ABC, abstractmethod
from typing import AsyncIterator

from src.inference.schemas import (
    InferenceConfig,
    InferenceResponse,
)


class BaseInferenceProvider(ABC):
    """Unified interface for all LLM inference providers."""

    def __init__(self, config: InferenceConfig):
        self.config = config

    @abstractmethod
    async def generate(
        self,
        prompt: str,
    ) -> InferenceResponse:
        """Generate a complete response."""
        pass

    @abstractmethod
    async def generate_stream(
        self,
        prompt: str,
    ) -> AsyncIterator[str]:
        """Generate a response incrementally."""
        pass

    @abstractmethod
    async def close(self) -> None:
        """Release provider resources."""
        pass
