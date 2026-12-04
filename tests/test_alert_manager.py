import pytest
from unittest.mock import AsyncMock
from src.observability.alerting.schemas import AlertStatus
from src.observability.alerting.manager import AlertManager
from src.observability.alerting.notifier import ConsoleAlertNotifier
from src.observability.alerting.schemas import AlertSeverity


@pytest.mark.asyncio
async def test_manager_triggers_high_latency_alert():

    notifier = AsyncMock(spec=ConsoleAlertNotifier)
    manager = AlertManager(notifier=notifier)

    metrics = {
        "avg_latency_ms": 1500,
        "error_rate": 0.01,
    }

    alerts = await manager.evaluate(metrics)

    assert len(alerts) == 1
    assert alerts[0].name == "high_latency"
    assert alerts[0].severity == AlertSeverity.WARNING

    notifier.send.assert_awaited_once_with(alerts[0])


@pytest.mark.asyncio
async def test_manager_triggers_high_error_rate_alert():

    notifier = AsyncMock(spec=ConsoleAlertNotifier)
    manager = AlertManager(notifier=notifier)

    metrics = {
        "avg_latency_ms": 500,
        "error_rate": 0.08,
    }

    alerts = await manager.evaluate(metrics)

    assert len(alerts) == 1
    assert alerts[0].name == "high_error_rate"
    assert alerts[0].severity == AlertSeverity.CRITICAL


@pytest.mark.asyncio
async def test_manager_triggers_multiple_alerts():

    manager = AlertManager()

    metrics = {
        "avg_latency_ms": 1500,
        "error_rate": 0.08,
    }

    alerts = await manager.evaluate(metrics)

    assert len(alerts) == 2


@pytest.mark.asyncio
async def test_manager_does_not_trigger_alert_when_metrics_normal():

    manager = AlertManager()

    metrics = {
        "avg_latency_ms": 500,
        "error_rate": 0.01,
    }

    alerts = await manager.evaluate(metrics)

    assert alerts == []


@pytest.mark.asyncio
async def test_manager_skips_missing_metrics():

    manager = AlertManager()

    alerts = await manager.evaluate({})

    assert alerts == []


@pytest.mark.asyncio
async def test_manager_records_alert_history():

    manager = AlertManager()

    metrics = {
        "avg_latency_ms": 1500,
        "error_rate": 0.01,
    }

    await manager.evaluate(metrics)

    history = manager.get_history()

    assert len(history) == 1
    assert history[0].name == "high_latency"
    
@pytest.mark.asyncio
async def test_manager_does_not_send_duplicate_alerts():
    notifier = AsyncMock()
    manager = AlertManager(notifier=notifier)

    metrics = {"avg_latency_ms": 1500}

    first_result = await manager.evaluate(metrics)
    second_result = await manager.evaluate(metrics)

    assert len(first_result) == 1
    assert second_result == []
    assert len(manager.history) == 1
    notifier.send.assert_awaited_once()
    
@pytest.mark.asyncio
async def test_manager_resolves_alert_when_metric_recovers():
    manager = AlertManager()

    await manager.evaluate({"avg_latency_ms": 1500})

    alert = manager.history[0]
    assert alert.status == AlertStatus.FIRING

    await manager.evaluate({"avg_latency_ms": 500})

    assert alert.status == AlertStatus.RESOLVED
    assert "high_latency" not in manager.active_alerts
    
@pytest.mark.asyncio
async def test_manager_can_retrigger_after_alert_resolved():
    notifier = AsyncMock()
    manager = AlertManager(notifier=notifier)

    await manager.evaluate({"avg_latency_ms": 1500})
    await manager.evaluate({"avg_latency_ms": 500})
    result = await manager.evaluate({"avg_latency_ms": 1500})

    assert len(result) == 1
    assert len(manager.history) == 2
    assert notifier.send.await_count == 2