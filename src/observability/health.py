class HealthMonitor:

    def __init__(self, providers: dict | None = None):
        self.providers = providers or {}

    def check_api(self) -> str:
        return "up"

    async def check_provider(self, provider_name: str) -> str:
        provider = self.providers.get(provider_name)

        if provider is None:
            return "down"

        try:
            is_available = await provider.health_check()
            return "up" if is_available else "down"
        except Exception:
            return "down"

    async def get_health_status(self) -> dict:
        components = {
            "api": self.check_api(),
            "openai": await self.check_provider("openai"),
            "anthropic": await self.check_provider("anthropic"),
        }

        status = (
            "healthy"
            if all(value == "up" for value in components.values())
            else "degraded"
        )

        return {
            "status": status,
            "components": components,
        }