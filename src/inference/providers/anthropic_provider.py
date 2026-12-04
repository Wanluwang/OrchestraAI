
import time
from typing import AsyncIterator

from anthropic import AsyncAnthropic

from src.inference.providers.base import BaseInferenceProvider
from src.inference.schemas import (
    InferenceResponse,
    TokenUsage,
)
from anthropic import (
    APIConnectionError,
    APITimeoutError,
    RateLimitError,
    APIStatusError,
)

class AnthropicProvider(BaseInferenceProvider):
    """Anthropic Claude inference provider."""

    def __init__(self, config):
        super().__init__(config)

        self.client = AsyncAnthropic(
            api_key=config.api_key,
            base_url=config.base_url,
            timeout=config.timeout,
            max_retries=config.max_retries,
        )

    async def generate(self, prompt: str) -> InferenceResponse:
        start_time = time.perf_counter()

        try:
            response = await self.client.messages.create(
                model=self.config.model,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
                messages=[{"role": "user", "content": prompt}],
            )

            latency_ms = (
                time.perf_counter() - start_time
            ) * 1000

            text_content = "".join(
                block.text
                for block in response.content
                if block.type == "text"
            )

            return InferenceResponse(
                response=text_content,
                model=response.model,
                usage=TokenUsage(
                    prompt_tokens=response.usage.input_tokens,
                    completion_tokens=response.usage.output_tokens,
                    total_tokens=(
                        response.usage.input_tokens
                        + response.usage.output_tokens
                    ),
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

        async with self.client.messages.stream(
            model=self.config.model,
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature,
            messages=[
                {"role": "user", "content": prompt}
            ],
        ) as stream:

            async for text in stream.text_stream:
                if text:
                    yield text
    async def health_check(self) -> bool:
        try:
            await self.client.models.list()
            return True
        except Exception:
            return False
        
    async def close(self) -> None:
        await self.client.close()
