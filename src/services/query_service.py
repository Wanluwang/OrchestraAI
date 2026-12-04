from src.api.schemas import QueryRequest, QueryResponse
from src.inference.schemas import InferenceConfig
from src.api.exceptions import NoAvailableModelsError
from src.api.exceptions import ProviderConfigurationError
from src.pipeline.query_logger import QueryLogger
from src.pipeline.statistics import PipelineStats
from datetime import datetime, timezone
from src.pipeline.schemas import QueryLogEntry
from src.observability.alerting.manager import AlertManager
import uuid
from src.observability.logging import (
    get_logger,
    bind_request_context,
    clear_request_context,
)
from src.observability.metrics import MetricsCollector

logger = get_logger(__name__)
class QueryService:

    def __init__(
        self,
        classifier,
        model_selector,
        model_registry,
        provider_factory,
        provider_configs: dict[str, InferenceConfig],
        stats,
        metrics: MetricsCollector,
        query_logger: QueryLogger,
        pipeline_stats: PipelineStats,
        alert_manager: AlertManager | None = None,
    ):
        self.classifier = classifier
        self.model_selector = model_selector
        self.model_registry = model_registry
        self.provider_factory = provider_factory
        self.provider_configs = provider_configs
        self.stats = stats
        self.metrics = metrics
        self.query_logger = query_logger
        self.pipeline_stats = pipeline_stats
        self.alert_manager = alert_manager
        
    async def _check_alerts(self):
        try:
            alert_metrics = self.metrics.get_alert_metrics()

            await self.alert_manager.evaluate(alert_metrics)

        except Exception:
            logger.exception("alert_evaluation_failed")

    async def execute(self, request: QueryRequest) -> QueryResponse:
        request_id = str(uuid.uuid4())

        bind_request_context(
            request_id=request_id,
            user_id=request.user_id,
        )

        logger.info(
            "query_started",
            request_id=request_id,
            user_id=request.user_id,
            session_id=request.session_id,
        )

        self.metrics.start_request()

        provider = None
        selected_model = None

        try:
            # 1. Classify the query
            classification = self.classifier.classify(request.query)

            # 2. Get available models from registry
            available_models = self.model_registry.get_available_models()

            if not available_models:
                raise NoAvailableModelsError("No available models")

            # Keep selector synchronized with registry
            self.model_selector.models = self.model_registry.list_models()

            # 3. Convert models to IDs
            available_model_ids = [
                model.model_id for model in available_models
            ]

            # 4. Select the best model
            selected_model = self.model_selector.select(
                query_type=classification.query_type.value,
                available_models=available_model_ids,
            )
            
            self.metrics.model_selections_total.labels(
                model=selected_model.model_id
            ).inc()

            # 5. Get provider configuration
            provider_name = selected_model.provider.value

            base_config = self.provider_configs.get(provider_name)

            if base_config is None:
                raise ProviderConfigurationError(
                    f"Missing provider configuration: {provider_name}"
                )

            config = InferenceConfig(
                provider=provider_name,
                model=selected_model.model_id,
                api_key=base_config.api_key,
                base_url=base_config.base_url,
                timeout=base_config.timeout,
                max_retries=base_config.max_retries,
                temperature=base_config.temperature,
                max_tokens=base_config.max_tokens,
            )

            # 6. Create inference provider
            provider = self.provider_factory.create(config)

            # 7. Generate response
            result = await provider.generate(request.query)

            # 8. Record successful request
            self.stats.record_success(
                tokens_used=result.usage.total_tokens,
                latency_ms=result.latency_ms,
            )
            # 8.1 Create query log entry
            log_entry = QueryLogEntry(
                request_id=request_id,
                user_id=request.user_id,
                session_id=request.session_id,
                query=request.query,
                response=result.response,
                model=result.model,
                prompt_tokens=result.usage.prompt_tokens,
                completion_tokens=result.usage.completion_tokens,
                total_tokens=result.usage.total_tokens,
                latency_ms=result.latency_ms,
                timestamp=datetime.now(timezone.utc),
            )
            # 8.2 Record pipeline statistics
            self.pipeline_stats.record(log_entry)
            
            # 8.3 Persist query log asynchronously
            try:
                await self.query_logger.log(log_entry)
            except Exception:
                logger.exception(
                    "query_log_persistence_failed",
                    request_id=request_id,
                )

            self.metrics.record_request(
                status="success",
                model=result.model,
                tokens=result.usage.total_tokens,
                latency_seconds=result.latency_ms / 1000,
            )
            await self._check_alerts()

            logger.info(
                "query_completed",
                model=result.model,
                query_type=classification.query_type.value,
                tokens_used=result.usage.total_tokens,
                latency_ms=result.latency_ms,
            )

            # 9. Build API response
            return QueryResponse(
                response=result.response,
                model_used=result.model,
                query_type=classification.query_type.value,
                tokens_used=result.usage.total_tokens,
                latency_ms=result.latency_ms,
            )

        except Exception as exc:
            # Record failed request
            self.stats.record_failure()
            self.metrics.errors_total.labels(
                error_type=type(exc).__name__
            ).inc()

            self.metrics.record_request(
                status="failure",
                model=(
                    selected_model.model_id
                    if selected_model is not None
                    else "unknown"
                ),
                tokens=0,
                latency_seconds=0,
            )
            await self._check_alerts()

            logger.exception(
                "query_failed",
                query=request.query[:100],
            )

            raise

        finally:
            # Close provider if it was successfully created
            try:
                if provider is not None:
                    await provider.close()
            finally:
                self.metrics.finish_request()
                clear_request_context()