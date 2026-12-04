class QueryStats:

    def __init__(self):
        self.total_requests = 0
        self.successful_requests = 0
        self.failed_requests = 0
        self.total_tokens = 0
        self.total_latency_ms = 0.0

    def record_success(
        self,
        tokens_used: int,
        latency_ms: float,
    ):
        self.total_requests += 1
        self.successful_requests += 1
        self.total_tokens += tokens_used
        self.total_latency_ms += latency_ms

    def record_failure(self):
        self.total_requests += 1
        self.failed_requests += 1

    def get_stats(self) -> dict:
        average_latency = (
            self.total_latency_ms / self.successful_requests
            if self.successful_requests > 0
            else 0.0
        )

        return {
            "total_requests": self.total_requests,
            "successful_requests": self.successful_requests,
            "failed_requests": self.failed_requests,
            "total_tokens": self.total_tokens,
            "average_latency_ms": average_latency,
        }