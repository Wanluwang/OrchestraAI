import pytest

from src.router.models import (
    ModelConfig,
    Provider,
    Capability,
)
from src.router.model_registry import ModelRegistry


@pytest.fixture
def registry():
    models = [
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
        ),
        ModelConfig(
            model_id="claude-haiku",
            name="Claude Haiku",
            provider=Provider.ANTHROPIC,
            capabilities={
                Capability.GENERAL,
                Capability.SUMMARIZATION,
            },
            priority=3,
            cost_per_1m_tokens=0.8,
            enabled=False,
        ),
    ]

    return ModelRegistry(models)


def test_get_model_by_id(registry):
    model = registry.get_model("gpt-4")

    assert model is not None
    assert model.name == "GPT-4"


def test_get_unknown_model_returns_none(registry):
    assert registry.get_model("unknown-model") is None


def test_list_models(registry):
    models = registry.list_models()

    assert len(models) == 3


def test_get_models_by_capability(registry):
    models = registry.get_models_by_capability(Capability.CODE)

    assert len(models) == 2
    assert all(Capability.CODE in model.capabilities for model in models)


def test_disabled_models_are_excluded_by_default(registry):
    models = registry.get_available_models()

    assert len(models) == 2
    assert all(model.enabled for model in models)


def test_get_available_models_by_capability(registry):
    models = registry.get_available_models(Capability.GENERAL)

    assert len(models) == 1
    assert models[0].model_id == "gpt-4o-mini"