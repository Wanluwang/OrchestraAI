
import time
from typing import AsyncIterator

from openai import AsyncOpenAI

from src.inference.providers.base import BaseInferenceProvider
from src.inference.schemas import (
    InferenceResponse,
    TokenUsage,
)
from openai import (
    AsyncOpenAI,
    APIConnectionError,
    APITimeoutError,
    RateLimitError,
    APIStatusError,
)


class OpenAIProvider(BaseInferenceProvider):
    """OpenAI inference provider."""

    def __init__(self, config):
        super().__init__(config)

        self.client = AsyncOpenAI(
            api_key=config.api_key,
            base_url=config.base_url,
            timeout=config.timeout,
            max_retries=config.max_retries,
        )

    async def generate(self, prompt: str) -> InferenceResponse:
        start_time = time.perf_counter()

        try:
            response = await self.client.chat.completions.create(
                model=self.config.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
            )

            latency_ms = (
                time.perf_counter() - start_time
            ) * 1000

            choice = response.choices[0]
            usage = response.usage

            return InferenceResponse(
                response=choice.message.content or "",
                model=response.model,
                usage=TokenUsage(
                    prompt_tokens=usage.prompt_tokens if usage else 0,
                    completion_tokens=usage.completion_tokens if usage else 0,
                    total_tokens=usage.total_tokens if usage else 0,
                ),
                latency_ms=latency_ms,
            )

        except (
            APIConnectionError,
            APITimeoutError,
            RateLimitError,
            APIStatusError,
        ):
            raise

    async def generate_stream(
        self,
        prompt: str,
    ) -> AsyncIterator[str]:

        stream = await self.client.chat.completions.create(
            model=self.config.model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
            stream=True,
        )

        async for chunk in stream:
            if not chunk.choices:
                continue

            content = chunk.choices[0].delta.content

            if content:
                yield content

    async def health_check(self) -> bool:
        try:
            await self.client.models.list()
            return True
        except Exception:
            return False
    async def close(self) -> None:
        await self.client.close()
