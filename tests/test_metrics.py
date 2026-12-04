from prometheus_client import CollectorRegistry

from src.observability.metrics import MetricsCollector


def test_record_successful_request():
    metrics = MetricsCollector()

    metrics.record_request(
        status="success",
        model="gpt-4o-mini",
        tokens=350,
        latency_seconds=1.2,
    )

    assert metrics.requests_total.labels(
        status="success",
        model="gpt-4o-mini",
    )._value.get() == 1

    assert metrics.tokens_total.labels(
        model="gpt-4o-mini",
    )._value.get() == 350


def test_record_failed_request():
    metrics = MetricsCollector()

    metrics.record_request(
        status="failure",
        model="gpt-4o-mini",
        tokens=0,
        latency_seconds=0,
    )

    assert metrics.requests_total.labels(
        status="failure",
        model="gpt-4o-mini",
    )._value.get() == 1


def test_request_in_progress():
    metrics = MetricsCollector()

    metrics.start_request()

    assert metrics.requests_in_progress._value.get() == 1

    metrics.finish_request()

    assert metrics.requests_in_progress._value.get() == 0
    
def test_record_model_selection():
    metrics = MetricsCollector()

    metrics.model_selections_total.labels(
        model="gpt-4o-mini"
    ).inc()

    metrics.model_selections_total.labels(
        model="gpt-4o-mini"
    ).inc()

    metrics.model_selections_total.labels(
        model="claude-3-5-sonnet"
    ).inc()

    assert (
        metrics.model_selections_total.labels(
            model="gpt-4o-mini"
        )._value.get()
        == 2
    )

    assert (
        metrics.model_selections_total.labels(
            model="claude-3-5-sonnet"
        )._value.get()
        == 1
    )


def test_record_error():
    metrics = MetricsCollector()

    metrics.errors_total.labels(
        error_type="NoAvailableModelsError"
    ).inc()

    metrics.errors_total.labels(
        error_type="ProviderUnavailableError"
    ).inc()

    metrics.errors_total.labels(
        error_type="NoAvailableModelsError"
    ).inc()

    assert (
        metrics.errors_total.labels(
            error_type="NoAvailableModelsError"
        )._value.get()
        == 2
    )

    assert (
        metrics.errors_total.labels(
            error_type="ProviderUnavailableError"
        )._value.get()
        == 1
    )