from prometheus_client import (
    CollectorRegistry,
    Counter,
    Gauge,
    Histogram,
)
from collections import deque

class MetricsCollector:

    def __init__(
        self,
        registry: CollectorRegistry | None = None,
    ):
        self.registry = registry or CollectorRegistry()

        self.requests_total = Counter(
            "orchestraai_requests_total",
            "Total number of requests",
            ["status", "model"],
            registry=self.registry,
        )

        self.tokens_total = Counter(
            "orchestraai_tokens_total",
            "Total number of tokens consumed",
            ["model"],
            registry=self.registry,
        )

        self.request_latency = Histogram(
            "orchestraai_request_latency_seconds",
            "Request latency in seconds",
            ["model"],
            registry=self.registry,
        )

        self.requests_in_progress = Gauge(
            "orchestraai_requests_in_progress",
            "Number of requests currently being processed",
            registry=self.registry,
        )
        
        self.model_selections_total = Counter(
            "orchestraai_model_selections_total",
            "Total number of model selections",
            ["model"],
            registry=self.registry,
        )

        self.errors_total = Counter(
            "orchestraai_errors_total",
            "Total number of errors",
            ["error_type"],
            registry=self.registry,
        )
        self.recent_requests = deque(maxlen=100)

    def record_request(
        self,
        status: str,
        model: str,
        tokens: int,
        latency_seconds: float,
    ):
        self.requests_total.labels(
            status=status,
            model=model,
        ).inc()
        
        # Store recent request data for alert evaluation
        self.recent_requests.append({
            "status": status,
            "latency_seconds": latency_seconds,
        })

        if status == "success":
            self.tokens_total.labels(model=model).inc(tokens)

        self.request_latency.labels(
            model=model,
        ).observe(latency_seconds)

    def start_request(self):
        self.requests_in_progress.inc()

    def finish_request(self):
        self.requests_in_progress.dec()
        
    def get_alert_metrics(self) -> dict:
        if not self.recent_requests:
            return {
                "avg_latency_ms": 0.0,
                "error_rate": 0.0,
            }

        total_requests = len(self.recent_requests)

        error_count = sum(
            1
            for request in self.recent_requests
            if request["status"] != "success"
        )

        avg_latency_seconds = sum(
            request["latency_seconds"]
            for request in self.recent_requests
        ) / total_requests

        return {
            "avg_latency_ms": avg_latency_seconds * 1000,
            "error_rate": error_count / total_requests,
        }
        
        
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST


def get_metrics_response(metrics: MetricsCollector):
    return generate_latest(metrics.registry)