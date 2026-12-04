from src.router.models import (
    ModelConfig,
    Provider,
    Capability,
)


def test_create_model_config():
    model = ModelConfig(
        model_id="gpt-4",
        name="GPT-4",
        provider=Provider.OPENAI,
        capabilities={
            Capability.CODE,
            Capability.ANALYSIS,
        },
        priority=1,
        cost_per_1m_tokens=30.0,
    )

    assert model.model_id == "gpt-4"
    assert model.provider == Provider.OPENAI
    assert Capability.CODE in model.capabilities
    assert model.priority == 1
    assert model.enabled is True


def test_model_can_be_disabled():
    model = ModelConfig(
        model_id="claude-haiku",
        name="Claude Haiku",
        provider=Provider.ANTHROPIC,
        capabilities={Capability.GENERAL},
        priority=2,
        cost_per_1m_tokens=4.0,
        enabled=False,
    )

    assert model.enabled is False