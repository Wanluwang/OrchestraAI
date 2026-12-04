from abc import ABC, abstractmethod

from src.observability.alerting.schemas import Alert


class AlertNotifier(ABC):

    @abstractmethod
    async def send(self, alert: Alert) -> None:
        pass


class ConsoleAlertNotifier(AlertNotifier):

    async def send(self, alert: Alert) -> None:
        print(
            f"[{alert.severity.value.upper()}] "
            f"{alert.name}: {alert.message}"
        )