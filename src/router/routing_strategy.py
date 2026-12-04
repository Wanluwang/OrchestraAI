from enum import Enum
from src.router.models import ModelConfig

class RoutingStrategy(str, Enum):
    INTELLIGENT = "intelligent"
    ROUND_ROBIN = "round_robin"
    WEIGHTED = "weighted"
    COST_OPTIMIZED = "cost_optimized"
    LATENCY_OPTIMIZED = "latency_optimized"
    
class IntelligentRouter:

    PRIORITY_WEIGHT = 0.3
    COST_WEIGHT = 0.4
    LATENCY_WEIGHT = 0.3

    def select_model(
        self,
        models: list[ModelConfig],
    ) -> ModelConfig:

        if not models:
            raise ValueError("No available models")

        max_priority = max(model.priority for model in models)
        min_cost = min(
            model.cost_per_1m_tokens
            for model in models
        )
        max_cost = max(
            model.cost_per_1m_tokens
            for model in models
        )
        min_latency = min(
            model.avg_latency_ms
            for model in models
        )
        max_latency = max(
            model.avg_latency_ms
            for model in models
        )

        def normalize(value, minimum, maximum):
            if maximum == minimum:
                return 1.0

            return 1 - (value - minimum) / (maximum - minimum)

        def score(model):
            priority_score = normalize(
                model.priority, 1, max_priority
            )
            cost_score = normalize(
                model.cost_per_1m_tokens,
                min_cost,
                max_cost,
            )
            latency_score = normalize(
                model.avg_latency_ms,
                min_latency,
                max_latency,
            )

            return (
                self.PRIORITY_WEIGHT * priority_score
                + self.COST_WEIGHT * cost_score
                + self.LATENCY_WEIGHT * latency_score
            )

        return max(models, key=score)
    
import threading

from src.router.models import ModelConfig


class RoundRobinRouter:

    def __init__(self):
        self._index = 0
        self._lock = threading.Lock()

    def select_model(
        self,
        models: list[ModelConfig],
    ) -> ModelConfig:

        if not models:
            raise ValueError("No available models")

        with self._lock:
            selected = models[self._index % len(models)]
            self._index += 1

        return selected
    
import random

from src.router.models import ModelConfig


class WeightedRouter:

    def select_model(
        self,
        models: list[ModelConfig],
    ) -> ModelConfig:

        if not models:
            raise ValueError("No available models")

        weights = [model.weight for model in models]

        if any(weight <= 0 for weight in weights):
            raise ValueError("Model weights must be positive")

        return random.choices(
            population=models,
            weights=weights,
            k=1,
        )[0]
        
class CostOptimizedRouter:
    def select_model(
        self,
        models: list[ModelConfig],
    ) -> ModelConfig:
        if not models:
            raise ValueError("No available models")

        return min(
            models,
            key=lambda model: model.cost_per_1m_tokens,
        )
        
class LatencyOptimizedRouter:
    def select_model(
        self,
        models: list[ModelConfig],
    ) -> ModelConfig:
        if not models:
            raise ValueError("No available models")

        return min(
            models,
            key=lambda model: model.avg_latency_ms,
        )