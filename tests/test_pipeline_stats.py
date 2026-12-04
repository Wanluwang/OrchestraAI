from datetime import datetime, timezone

from src.pipeline.schemas import QueryLogEntry
from src.pipeline.statistics import PipelineStats


def create_log_entry(
    request_id: str,
    model: str = "gpt-4",
    prompt_tokens: int = 100_000,
    completion_tokens: int = 50_000,
    latency_ms: float = 850.0,
) -> QueryLogEntry:
    return QueryLogEntry(
        request_id=request_id,
        user_id="user-001",
        session_id="session-001",
        query="Test query",
        response="Test response",
        model=model,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        total_tokens=prompt_tokens + completion_tokens,
        latency_ms=latency_ms,
        timestamp=datetime.now(timezone.utc),
    )


def test_total_requests():
    stats = PipelineStats()

    stats.record(create_log_entry("1"))
    stats.record(create_log_entry("2"))

    assert stats.total_requests == 2


def test_model_usage():
    stats = PipelineStats()

    stats.record(create_log_entry("1", model="gpt-4"))
    stats.record(create_log_entry("2", model="claude-3"))
    stats.record(create_log_entry("3", model="gpt-4"))

    assert dict(stats.model_usage) == {
        "gpt-4": 2,
        "claude-3": 1,
    }


def test_total_tokens():
    stats = PipelineStats()

    stats.record(create_log_entry("1"))
    stats.record(create_log_entry("2"))

    assert stats.total_tokens == 300_000


def test_estimated_cost():
    stats = PipelineStats()

    stats.record(create_log_entry("1"))

    # Input: 100,000 / 1M * $2.50 = $0.25
    # Output: 50,000 / 1M * $10 = $0.50
    assert round(stats.estimated_cost, 2) == 0.75


def test_average_latency():
    stats = PipelineStats()

    stats.record(create_log_entry("1", latency_ms=100))
    stats.record(create_log_entry("2", latency_ms=200))
    stats.record(create_log_entry("3", latency_ms=300))

    assert stats.avg_latency_ms == 200


def test_latency_percentile():
    stats = PipelineStats()

    for i in range(1, 101):
        stats.record(
            create_log_entry(
                str(i),
                latency_ms=float(i),
            )
        )

    assert stats.get_latency_percentile(50) == 50.5
    assert stats.get_latency_percentile(95) == 95.05


def test_get_stats():
    stats = PipelineStats()

    stats.record(create_log_entry("1", latency_ms=100))
    stats.record(create_log_entry("2", latency_ms=200))

    result = stats.get_stats()

    assert result["total_requests"] == 2
    assert result["total_tokens"] == 300_000
    assert result["avg_latency_ms"] == 150
    assert result["estimated_cost"] == 1.5
    assert result["model_usage"]["gpt-4"] == 2
    assert "latency_distribution" in result


def test_empty_stats():
    stats = PipelineStats()

    result = stats.get_stats()

    assert result["total_requests"] == 0
    assert result["total_tokens"] == 0
    assert result["estimated_cost"] == 0
    assert result["avg_latency_ms"] == 0