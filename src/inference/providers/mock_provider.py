from typing import AsyncIterator

from src.inference.providers.base import BaseInferenceProvider
from src.inference.schemas import (
    InferenceResponse,
    TokenUsage,
)
import random

class MockProvider(BaseInferenceProvider):
    """Mock inference provider for local development and testing."""

    async def generate(self, prompt: str) -> InferenceResponse:
        answer = f"This is a mocked response to: {prompt}"

        prompt_tokens = len(prompt.split())
        completion_tokens = len(answer.split())
        latency_ms = random.uniform(100, 2000)
        return InferenceResponse(
            response=answer,
            model=self.config.model,
            usage=TokenUsage(
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=prompt_tokens + completion_tokens,
            ),
            latency_ms=latency_ms,
        )

    async def generate_stream(
        self,
        prompt: str,
    ) -> AsyncIterator[str]:
        answer = f"This is a mocked response to: {prompt}"

        for word in answer.split():
            yield word + " "

    async def close(self) -> None:
        pass