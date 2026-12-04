from dataclasses import dataclass
from enum import Enum
from typing import Optional
from src.router.models import ModelConfig, Capability
from src.classifier.query_classifier import QueryType
from src.router.mapping import QUERY_CAPABILITY_MAP
from src.router.routing_strategy import (
    RoutingStrategy,
    IntelligentRouter,
    CostOptimizedRouter,
    LatencyOptimizedRouter,
    RoundRobinRouter,
    WeightedRouter
)
class ModelSelector:
    """Select the most suitable model using a routing strategy."""

    def __init__(
        self,
        models: list[ModelConfig],
        strategy: RoutingStrategy,
    ):
        self.models = models
        self.strategy = strategy

        self._routers = {
            RoutingStrategy.INTELLIGENT: IntelligentRouter(),
            RoutingStrategy.ROUND_ROBIN: RoundRobinRouter(),
            RoutingStrategy.WEIGHTED: WeightedRouter(),
            RoutingStrategy.COST_OPTIMIZED: CostOptimizedRouter(),
            RoutingStrategy.LATENCY_OPTIMIZED: LatencyOptimizedRouter(),
        }

    def select(
        self,
        query_type: str,
        available_models: Optional[list[str]] = None,
    ) -> ModelConfig:

        # 1. Filter enabled models
        candidates = [
            model for model in self.models
            if model.enabled
        ]

        # 2. Filter available models
        if available_models is not None:
            candidates = [
                model for model in candidates
                if model.model_id in available_models
            ]

        # 3. Filter models supporting query type
        capability = QUERY_CAPABILITY_MAP[QueryType(query_type)]

        matched_candidates = [
            model for model in candidates
            if capability in model.capabilities
        ]

        # 4. Fallback to GENERAL capability if no match
        if not matched_candidates:
            matched_candidates = [
                model for model in candidates
                if Capability.GENERAL in model.capabilities
            ]

        # 5. Final fallback: use all available candidates
        if not matched_candidates:
            matched_candidates = candidates
            
        if not candidates:
            raise ValueError(
                f"No available models for query type: {query_type}"
            )

        # 4. Delegate selection to routing strategy
        router = self._routers.get(self.strategy)

        if router is None:
            raise ValueError(
                f"Unsupported routing strategy: {self.strategy}"
            )

        return router.select_model(matched_candidates)