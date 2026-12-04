import pytest

from src.observability.health import HealthMonitor


class FakeProvider:

    def __init__(self, available: bool):
        self.available = available

    async def health_check(self) -> bool:
        return self.available


@pytest.mark.asyncio
async def test_all_providers_healthy():
    providers = {
        "openai": FakeProvider(True),
        "anthropic": FakeProvider(True),
    }

    monitor = HealthMonitor(providers)

    result = await monitor.get_health_status()

    assert result["status"] == "healthy"
    assert result["components"] == {
        "api": "up",
        "openai": "up",
        "anthropic": "up",
    }


@pytest.mark.asyncio
async def test_one_provider_down():
    providers = {
        "openai": FakeProvider(True),
        "anthropic": FakeProvider(False),
    }

    monitor = HealthMonitor(providers)

    result = await monitor.get_health_status()

    assert result["status"] == "degraded"
    assert result["components"]["openai"] == "up"
    assert result["components"]["anthropic"] == "down"


@pytest.mark.asyncio
async def test_provider_missing():
    providers = {
        "openai": FakeProvider(True),
    }

    monitor = HealthMonitor(providers)

    result = await monitor.get_health_status()

    assert result["status"] == "degraded"
    assert result["components"]["anthropic"] == "down"