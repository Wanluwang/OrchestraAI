from fastapi import APIRouter
from fastapi import Depends
from src.api.dependencies import get_query_service
from src.api.schemas import HealthResponse, QueryRequest, QueryResponse
from src.api.schemas import ModelResponse
from src.api.schemas import StatsResponse
from fastapi import Response
from prometheus_client import CONTENT_TYPE_LATEST
from src.observability.metrics import get_metrics_response
from fastapi import Request
import time
router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check(request: Request):
    health_monitor = request.app.state.health_monitor

    health_status = await health_monitor.get_health_status()

    uptime_seconds = (
        time.monotonic() - request.app.state.start_time
    )

    return HealthResponse(
        status=health_status["status"],
        components=health_status["components"],
        uptime_seconds=uptime_seconds,
    )
    
@router.post("/query", response_model=QueryResponse)
async def create_query(
    request: QueryRequest,
    service=Depends(get_query_service),
):
    return await service.execute(request)

@router.get("/models", response_model=list[ModelResponse], tags=["Models"])
async def list_models(
    service=Depends(get_query_service),
):
    models = service.model_registry.list_models()

    return [
        ModelResponse(
            model_id=model.model_id,
            provider=model.provider.value,
            enabled=model.enabled,
            capabilities=[
                capability.value
                for capability in model.capabilities
            ],
        )
        for model in models
    ]
    
@router.get("/stats", response_model=StatsResponse, tags=["Stats"])
async def get_stats(
    service=Depends(get_query_service),
):
    return service.stats.get_stats()


@router.get("/metrics")
async def get_metrics(
    service=Depends(get_query_service),
):
    metrics_data = get_metrics_response(service.metrics)

    return Response(
        content=metrics_data,
        media_type=CONTENT_TYPE_LATEST,
    )