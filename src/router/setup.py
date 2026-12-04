
from src.router.default_models import get_default_models
from src.router.model_registry import ModelRegistry
from src.router.router import ModelSelector
from src.router.routing_strategy import RoutingStrategy


def create_model_components():
    models = get_default_models()

    model_registry = ModelRegistry(models=models)

    model_selector = ModelSelector(
        models=model_registry.list_models(),
        strategy=RoutingStrategy.INTELLIGENT,
    )

    return model_registry, model_selector
