from src.router.models import ModelConfig, Capability


class ModelRegistry:

    def __init__(self, models: list[ModelConfig] | None = None):
        self._models: dict[str, ModelConfig] = {}

        for model in models or []:
            self.register_model(model)

    def register_model(self, model: ModelConfig) -> None:
        if model.model_id in self._models:
            raise ValueError(
                f"Model already registered: {model.model_id}"
            )

        self._models[model.model_id] = model

    def get_model(self, model_id: str) -> ModelConfig | None:
        return self._models.get(model_id)

    def list_models(self) -> list[ModelConfig]:
        return list(self._models.values())

    def get_models_by_capability(
        self,
        capability: Capability,
    ) -> list[ModelConfig]:
        return [
            model
            for model in self._models.values()
            if capability in model.capabilities
        ]

    def get_available_models(
        self,
        capability: Capability | None = None,
    ) -> list[ModelConfig]:

        return [
            model
            for model in self._models.values()
            if model.enabled
            and (
                capability is None
                or capability in model.capabilities
            )
        ]