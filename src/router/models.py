from dataclasses import dataclass
from enum import Enum


class Provider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    MOCK = "mock"


class Capability(str, Enum):
    CODE = "code"
    ANALYSIS = "analysis"
    SUMMARIZATION = "summarization"
    CREATIVE_WRITING = "creative_writing"
    GENERAL = "general"


@dataclass
class ModelConfig:
    model_id: str
    name: str
    provider: Provider
    capabilities: set[Capability]

    priority: int
    cost_per_1m_tokens: float
    
    weight: float = 1.0
    avg_latency_ms: float = 1000.0
    enabled: bool = True