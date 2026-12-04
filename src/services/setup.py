
from src.services.stats import QueryStats
from src.observability.metrics import MetricsCollector
from src.pipeline.query_logger import QueryLogger
from src.pipeline.statistics import PipelineStats

from src.config import settings
from src.classifier.query_classifier import QueryClassifier
from src.inference.factory import InferenceProviderFactory
from src.inference.registration import register_providers
from src.inference.schemas import InferenceConfig
from src.router.models import Provider
from src.router.setup import create_model_components
from src.router.model_registry import ModelRegistry
from src.router.router import ModelSelector
from src.router.routing_strategy import RoutingStrategy
from src.services.query_service import QueryService
from src.router.models import ModelConfig, Provider, Capability
from src.observability.alerting.manager import AlertManager
from src.observability.alerting.notifier import ConsoleAlertNotifier


def create_query_service() -> QueryService:
    # 1. Register all inference providers
    register_providers()

    # 2. Read API keys
    api_keys = {
        Provider.OPENAI: settings.OPENAI_API_KEY,
        Provider.ANTHROPIC: settings.ANTHROPIC_API_KEY,
    }

    # 3. Check whether any real provider is configured
    has_real_provider = any(
        api_key and api_key.strip()
        for api_key in api_keys.values()
    )

    # 4. Initialize models
    if has_real_provider:
        model_registry, model_selector = create_model_components()

        # Disable models whose providers have no API key
        for model in model_registry.list_models():
            api_key = api_keys.get(model.provider)
            model.enabled = bool(api_key and api_key.strip())

        # Build provider configurations
        provider_configs = {}

        for provider, api_key in api_keys.items():
            if not api_key or not api_key.strip():
                continue

            model = next(
                (
                    item
                    for item in model_registry.list_models()
                    if item.provider == provider
                ),
                None,
            )

            if model is None:
                continue

            provider_configs[provider.value] = InferenceConfig(
                provider=provider.value,
                model=model.model_id,
                api_key=api_key,
                timeout=settings.INFERENCE_TIMEOUT,
                max_retries=settings.INFERENCE_MAX_RETRIES,
                temperature=settings.INFERENCE_TEMPERATURE,
                max_tokens=settings.INFERENCE_MAX_TOKENS,
            )

    else:
        # No real API keys: use Mock
        mock_model = ModelConfig(
            model_id="mock-model",
            name="Mock Model",
            provider=Provider.MOCK,
            capabilities=set(Capability),
            priority=1,
            cost_per_1m_tokens=0.0,
            avg_latency_ms=10.0,
        )

        model_registry = ModelRegistry(models=[mock_model])

        model_selector = ModelSelector(
            models=model_registry.list_models(),
            strategy=RoutingStrategy.INTELLIGENT,
        )

        provider_configs = {
            "mock": InferenceConfig(
                provider="mock",
                model="mock-model",
            )
        }

    # 5. Initialize shared components
    components = create_shared_components()

    # 6. Create QueryService
    return QueryService(
        classifier=QueryClassifier(),
        model_selector=model_selector,
        model_registry=model_registry,
        provider_factory=InferenceProviderFactory,
        provider_configs=provider_configs,
        **components,
    )

def create_shared_components():
    stats = QueryStats()
    metrics = MetricsCollector()
    query_logger = QueryLogger()
    pipeline_stats = PipelineStats()
    alert_manager = AlertManager(
        notifier=ConsoleAlertNotifier()
    )

    return {
        "stats": stats,
        "metrics": metrics,
        "query_logger": query_logger,
        "pipeline_stats": pipeline_stats,
        "alert_manager": alert_manager
    }
