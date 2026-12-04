import pytest
from unittest.mock import patch

from src.observability.alerting.schemas import (
    Alert,
    AlertSeverity,
)
from src.observability.alerting.notifier import (
    AlertNotifier,
    ConsoleAlertNotifier,
)


@pytest.mark.asyncio
async def test_console_notifier_sends_alert():

    notifier = ConsoleAlertNotifier()

    alert = Alert(
        name="high_latency",
        message="Average latency exceeded 1000ms",
        severity=AlertSeverity.WARNING,
    )

    with patch("builtins.print") as mock_print:
        await notifier.send(alert)

    mock_print.assert_called_once_with(
        "[WARNING] high_latency: Average latency exceeded 1000ms"
    )


def test_alert_notifier_is_abstract():

    with pytest.raises(TypeError):
        AlertNotifier()