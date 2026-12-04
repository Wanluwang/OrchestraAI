from src.router.models import (
    ModelConfig,
    Provider,
    Capability,
)
from src.router.routing_strategy import (
    RoutingStrategy,
    IntelligentRouter,
    CostOptimizedRouter,
    LatencyOptimizedRouter
)
import pytest

def test_intelligent_router_selects_best_model():
    models = [
        ModelConfig(
            model_id="gpt-4",
            name="GPT-4",
            provider=Provider.OPENAI,
            capabilities={Capability.CODE},
            priority=1,
            cost_per_1m_tokens=10.0,
            avg_latency_ms=1200,
        ),
        ModelConfig(
            model_id="gpt-4o-mini",
            name="GPT-4o-mini",
            provider=Provider.OPENAI,
            capabilities={Capability.CODE},
            priority=2,
            cost_per_1m_tokens=0.15,
            avg_latency_ms=300,
        ),
    ]

    router = IntelligentRouter()

    selected = router.select_model(models)

    assert selected.model_id == "gpt-4o-mini"
    
from src.router.routing_strategy import RoundRobinRouter


def test_round_robin_cycles_through_models():
    models = [
        ModelConfig(
            model_id="gpt-4",
            name="GPT-4",
            provider=Provider.OPENAI,
            capabilities={Capability.CODE},
            priority=1,
            cost_per_1m_tokens=10.0,
        ),
        ModelConfig(
            model_id="gpt-4o-mini",
            name="GPT-4o-mini",
            provider=Provider.OPENAI,
            capabilities={Capability.CODE},
            priority=2,
            cost_per_1m_tokens=0.15,
        ),
        ModelConfig(
            model_id="claude-sonnet",
            name="Claude Sonnet",
            provider=Provider.ANTHROPIC,
            capabilities={Capability.CODE},
            priority=3,
            cost_per_1m_tokens=3.0,
        ),
    ]

    router = RoundRobinRouter()

    selections = [
        router.select_model(models).model_id
        for _ in range(6)
    ]

    assert selections == [
        "gpt-4",
        "gpt-4o-mini",
        "claude-sonnet",
        "gpt-4",
        "gpt-4o-mini",
        "claude-sonnet",
    ]
    
from collections import Counter

from src.router.routing_strategy import WeightedRouter


def test_weighted_router_respects_model_weights():
    models = [
        ModelConfig(
            model_id="gpt-4",
            name="GPT-4",
            provider=Provider.OPENAI,
            capabilities={Capability.CODE},
            priority=1,
            cost_per_1m_tokens=10.0,
            weight=5.0,
        ),
        ModelConfig(
            model_id="gpt-4o-mini",
            name="GPT-4o-mini",
            provider=Provider.OPENAI,
            capabilities={Capability.CODE},
            priority=2,
            cost_per_1m_tokens=0.15,
            weight=3.0,
        ),
        ModelConfig(
            model_id="claude-sonnet",
            name="Claude Sonnet",
            provider=Provider.ANTHROPIC,
            capabilities={Capability.CODE},
            priority=3,
            cost_per_1m_tokens=3.0,
            weight=2.0,
        ),
    ]

    router = WeightedRouter()

    selections = [
        router.select_model(models).model_id
        for _ in range(10000)
    ]

    counts = Counter(selections)

    assert counts["gpt-4"] / 10000 == pytest.approx(
        0.5, abs=0.03
    )
    assert counts["gpt-4o-mini"] / 10000 == pytest.approx(
        0.3, abs=0.03
    )
    assert counts["claude-sonnet"] / 10000 == pytest.approx(
        0.2, abs=0.03
    )
    
def test_cost_optimized_router_selects_cheapest_model():
    models = [
        ModelConfig(
            model_id="gpt-4",
            name="GPT-4",
            provider=Provider.OPENAI,
            capabilities={Capability.CODE},
            priority=1,
            cost_per_1m_tokens=10.0,
        ),
        ModelConfig(
            model_id="gpt-4o-mini",
            name="GPT-4o-mini",
            provider=Provider.OPENAI,
            capabilities={Capability.CODE},
            priority=2,
            cost_per_1m_tokens=0.15,
        ),
    ]

    selected = CostOptimizedRouter().select_model(models)

    assert selected.model_id == "gpt-4o-mini"
    
    
def test_latency_optimized_router_selects_fastest_model():
    models = [
        ModelConfig(
            model_id="gpt-4",
            name="GPT-4",
            provider=Provider.OPENAI,
            capabilities={Capability.CODE},
            priority=1,
            cost_per_1m_tokens=10.0,
            avg_latency_ms=1200,
        ),
        ModelConfig(
            model_id="gpt-4o-mini",
            name="GPT-4o-mini",
            provider=Provider.OPENAI,
            capabilities={Capability.CODE},
            priority=2,
            cost_per_1m_tokens=0.15,
            avg_latency_ms=300,
        ),
        ModelConfig(
            model_id="claude-sonnet",
            name="Claude Sonnet",
            provider=Provider.ANTHROPIC,
            capabilities={Capability.CODE},
            priority=3,
            cost_per_1m_tokens=3.0,
            avg_latency_ms=600,
        ),
    ]

    router = LatencyOptimizedRouter()
    selected = router.select_model(models)

    assert selected.model_id == "gpt-4o-mini"