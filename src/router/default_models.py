
from src.router.models import ModelConfig, Provider, Capability


def get_default_models() -> list[ModelConfig]:
    return [
        ModelConfig(
            model_id="gpt-4",
            name="GPT-4",
            provider=Provider.OPENAI,
            capabilities={
                Capability.CODE,
                Capability.ANALYSIS,
            },
            priority=1,
            cost_per_1m_tokens=10.0,
            avg_latency_ms=1200,
        ),
        ModelConfig(
            model_id="gpt-4o-mini",
            name="GPT-4o-mini",
            provider=Provider.OPENAI,
            capabilities={
                Capability.CODE,
                Capability.GENERAL,
            },
            priority=2,
            cost_per_1m_tokens=0.15,
            avg_latency_ms=300,
        ),
        ModelConfig(
            model_id="claude-sonnet-4-5",
            name="Claude Sonnet 4.5",
            provider=Provider.ANTHROPIC,
            capabilities={
                Capability.ANALYSIS,
                Capability.GENERAL,
            },
            priority=3,
            cost_per_1m_tokens=3.0,
            avg_latency_ms=600,
        ),
    ]
