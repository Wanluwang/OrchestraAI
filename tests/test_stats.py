from src.services.stats import QueryStats


def test_initial_stats():
    stats = QueryStats()

    result = stats.get_stats()

    assert result["total_requests"] == 0
    assert result["successful_requests"] == 0
    assert result["failed_requests"] == 0
    assert result["total_tokens"] == 0
    assert result["average_latency_ms"] == 0.0


def test_record_success():
    stats = QueryStats()

    stats.record_success(
        tokens_used=100,
        latency_ms=200.0,
    )

    result = stats.get_stats()

    assert result["total_requests"] == 1
    assert result["successful_requests"] == 1
    assert result["total_tokens"] == 100
    assert result["average_latency_ms"] == 200.0


def test_record_failure():
    stats = QueryStats()

    stats.record_failure()

    result = stats.get_stats()

    assert result["total_requests"] == 1
    assert result["failed_requests"] == 1