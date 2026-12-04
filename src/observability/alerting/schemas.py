from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class AlertSeverity(str, Enum):
    WARNING = "warning"
    CRITICAL = "critical"


class AlertStatus(str, Enum):
    FIRING = "firing"
    RESOLVED = "resolved"


@dataclass
class Alert:
    name: str
    message: str
    severity: AlertSeverity
    status: AlertStatus = AlertStatus.FIRING
    timestamp: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )