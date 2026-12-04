from collections import defaultdict
import statistics
from src.pipeline.schemas import QueryLogEntry
MODEL_PRICING = {
    "gpt-4": {
        "input": 2.50,
        "output": 10.00,
    },
    "claude-3": {
        "input": 3.00,
        "output": 15.00,
    },
}

class PipelineStats:

    def __init__(self):
        self.total_requests = 0
        self.model_usage = defaultdict(int)
        self.total_tokens = 0
        self.estimated_cost = 0.0
        self.latencies: list[float] = []

    def record(self, entry: QueryLogEntry):
        self.total_requests += 1
        self.model_usage[entry.model] += 1
        self.total_tokens += entry.total_tokens
        self.estimated_cost += self.calculate_cost(entry)
        self.latencies.append(entry.latency_ms)
        
    def calculate_cost(self, entry: QueryLogEntry) -> float:
        pricing = MODEL_PRICING.get(entry.model)

        if pricing is None:
            return 0.0

        input_cost = (
            entry.prompt_tokens
            / 1_000_000
            * pricing["input"]
        )

        output_cost = (
            entry.completion_tokens
            / 1_000_000
            * pricing["output"]
        )

        return input_cost + output_cost
    
    @property
    def avg_latency_ms(self) -> float:
        if not self.latencies:
            return 0.0

        return statistics.mean(self.latencies)
    
    def get_latency_percentile(self, percentile: int) -> float:
        if not self.latencies:
            return 0.0

        return statistics.quantiles(
            self.latencies,
            n=100,
            method="inclusive",
        )[percentile - 1]
        
    def get_stats(self) -> dict:
        return {
            "total_requests": self.total_requests,
            "model_usage": dict(self.model_usage),
            "total_tokens": self.total_tokens,
            "estimated_cost": round(self.estimated_cost, 2),
            "avg_latency_ms": round(self.avg_latency_ms, 2),
            "latency_distribution": {
                "p50": round(self.get_latency_percentile(50), 2),
                "p95": round(self.get_latency_percentile(95), 2),
                "p99": round(self.get_latency_percentile(99), 2),
            },
        }