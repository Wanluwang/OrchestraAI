from src.observability.alerting.schemas import (
    Alert,
    AlertSeverity,
)
from src.observability.alerting.rules import (
    AlertRule,
    DEFAULT_ALERT_RULES,
)
from src.observability.alerting.notifier import AlertNotifier
from src.observability.alerting.schemas import AlertStatus

class AlertManager:

    def __init__(
        self,
        rules: list[AlertRule] | None = None,
        notifier: AlertNotifier | None = None,
    ):
        self.rules = rules if rules is not None else DEFAULT_ALERT_RULES.copy()
        self.notifier = notifier
        self.history: list[Alert] = []
        self.active_alerts: dict[str, Alert] = {}

    async def evaluate(self, metrics: dict) -> list[Alert]:
        triggered_alerts = []

        for rule in self.rules:
            value = metrics.get(rule.metric)

            if value is None:
                continue

            is_triggered = rule.evaluate(value)

            if is_triggered:
                # Avoid duplicate alerts
                if rule.name in self.active_alerts:
                    continue

                alert = Alert(
                    name=rule.name,
                    message=rule.description,
                    severity=AlertSeverity(rule.severity),
                )

                self.active_alerts[rule.name] = alert
                self.history.append(alert)
                triggered_alerts.append(alert)

                if self.notifier is not None:
                    await self.notifier.send(alert)

            else:
                # Resolve previously active alerts
                active_alert = self.active_alerts.pop(
                    rule.name,
                    None,
                )

                if active_alert is not None:
                    active_alert.status = AlertStatus.RESOLVED

        return triggered_alerts

    def get_history(self) -> list[Alert]:
        return self.history.copy()