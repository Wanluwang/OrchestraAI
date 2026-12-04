
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Request
from fastapi.responses import JSONResponse
from src.api.routes import router
from fastapi import HTTPException
import time
from contextlib import asynccontextmanager
from src.observability.health import HealthMonitor
from src.services.setup import create_query_service
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    query_service = create_query_service()
    app.state.query_service = query_service

    if not hasattr(app.state, "query_logger"):
        app.state.query_logger = query_service.query_logger

    yield

    # Shutdown
    await app.state.query_logger.flush()
app = FastAPI(
    title="OrchestraAI",
    description=(
        "Intelligent Orchestration for Multi-Model AI Systems"
    ),
    version="0.1.0",
    lifespan=lifespan,
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(router)
from src.api.exceptions import (
    NoAvailableModelsError,
    ProviderConfigurationError,
)
app.state.start_time = time.monotonic()
app.state.health_monitor = HealthMonitor()
@app.exception_handler(NoAvailableModelsError)
async def no_available_models_handler(
    request: Request,
    exc: NoAvailableModelsError,
):
    return JSONResponse(
        status_code=503,
        content={
            "error": "ServiceUnavailable",
            "message": str(exc),
            "details": {},
        },
    )


@app.exception_handler(ProviderConfigurationError)
async def provider_configuration_handler(
    request: Request,
    exc: ProviderConfigurationError,
):
    return JSONResponse(
        status_code=500,
        content={
            "error": "ProviderConfigurationError",
            "message": str(exc),
            "details": {},
        },
    )
    
@app.exception_handler(HTTPException)
async def http_exception_handler(
    request: Request,
    exc: HTTPException,
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "HTTPException",
            "message": str(exc.detail),
            "details": {},
        },
    )

@app.get("/")
async def root():
    return {
        "name": "OrchestraAI",
        "version": "0.1.0",
        "status": "running",
    }
