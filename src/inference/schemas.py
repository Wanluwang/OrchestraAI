
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TokenUsage:
    """Token usage statistics for an inference request."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0

    def __post_init__(self):
        if self.total_tokens == 0:
            self.total_tokens = (
                self.prompt_tokens + self.completion_tokens
            )


@dataclass
class InferenceResponse:
    """Unified response format across different LLM providers."""

    response: str
    model: str
    usage: TokenUsage = field(default_factory=TokenUsage)
    latency_ms: float = 0.0


@dataclass
class InferenceConfig:
    """Configuration for an LLM provider."""

    provider: str
    model: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    timeout: float = 30.0
    max_retries: int = 3
    temperature: float = 0.7
    max_tokens: int = 1024
