import pytest

from src.router.models import (
    ModelConfig,
    Provider,
    Capability,
)
from src.router.routing_strategy import RoutingStrategy
from src.router.router import ModelSelector


@pytest.fixture
def models():
    return [
        ModelConfig(
            model_id="gpt-4",
            name="GPT-4",
            provider=Provider.OPENAI,
            capabilities={Capability.CODE, Capability.ANALYSIS},
            priority=1,
            cost_per_1m_tokens=10.0,
            avg_latency_ms=1200,
        ),
        ModelConfig(
            model_id="gpt-4o-mini",
            name="GPT-4o-mini",
            provider=Provider.OPENAI,
            capabilities={Capability.CODE, Capability.GENERAL},
            priority=2,
            cost_per_1m_tokens=0.15,
            avg_latency_ms=300,
        ),
        ModelConfig(
            model_id="claude-sonnet",
            name="Claude Sonnet",
            provider=Provider.ANTHROPIC,
            capabilities={Capability.ANALYSIS, Capability.GENERAL},
            priority=3,
            cost_per_1m_tokens=3.0,
            avg_latency_ms=600,
        ),
    ]
    
    
def test_select_filters_by_query_type(models):
    selector = ModelSelector(
        models,
        RoutingStrategy.COST_OPTIMIZED,
    )

    selected = selector.select("CODE_GENERATION")

    assert selected.model_id == "gpt-4o-mini"
    
def test_select_filters_available_models(models):
    selector = ModelSelector(
        models,
        RoutingStrategy.COST_OPTIMIZED,
    )

    selected = selector.select(
        query_type="CODE_GENERATION",
        available_models=["gpt-4"],
    )

    assert selected.model_id == "gpt-4"
    
def test_select_excludes_disabled_models(models):
    models[1].enabled = False

    selector = ModelSelector(
        models,
        RoutingStrategy.COST_OPTIMIZED,
    )

    selected = selector.select("CODE_GENERATION")

    assert selected.model_id == "gpt-4"
    
def test_select_raises_when_no_suitable_model(models):
    for model in models:
        model.enabled = False

    selector = ModelSelector(
        models,
        RoutingStrategy.COST_OPTIMIZED,
    )

    with pytest.raises(ValueError, match="No available models"):
        selector.select("CODE_GENERATION")