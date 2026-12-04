from dataclasses import dataclass


@dataclass
class AlertRule:
    name: str
    metric: str
    threshold: float
    comparison: str
    severity: str
    description: str

    def evaluate(self, value: float) -> bool:
        if self.comparison == "gt":
            return value > self.threshold

        if self.comparison == "gte":
            return value >= self.threshold

        if self.comparison == "lt":
            return value < self.threshold

        if self.comparison == "lte":
            return value <= self.threshold

        raise ValueError(
            f"Unsupported comparison: {self.comparison}"
        )


DEFAULT_ALERT_RULES = [
    AlertRule(
        name="high_latency",
        metric="avg_latency_ms",
        threshold=1000,
        comparison="gt",
        severity="warning",
        description="Average request latency is too high",
    ),
    AlertRule(
        name="high_error_rate",
        metric="error_rate",
        threshold=0.05,
        comparison="gt",
        severity="critical",
        description="Request error rate exceeds 5%",
    ),
]