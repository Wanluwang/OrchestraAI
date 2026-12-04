
from datetime import datetime, timezone
from pydantic import BaseModel, Field, ConfigDict


class QueryRequest(BaseModel):
    """Incoming query request."""

    query: str = Field(
        ...,
        min_length=1,
        max_length=10000,
        description="User's query text",
    )

    user_id: str = Field(
        ...,
        min_length=1,
        max_length=128,
    )

    session_id: str = Field(
        ...,
        min_length=1,
        max_length=128,
    )


class QueryResponse(BaseModel):
    """Unified query response."""

    response: str
    model_used: str
    query_type: str
    tokens_used: int
    latency_ms: float
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class ModelResponse(BaseModel):
    """Model information returned by API."""

    model_id: str
    provider: str
    enabled: bool
    capabilities: list[str]


class HealthResponse(BaseModel):
    """Detailed system health status."""

    status: str
    components: dict[str, str]
    uptime_seconds: float
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class StatsResponse(BaseModel):
    """System query statistics."""

    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    total_tokens: int = 0
    average_latency_ms: float = 0.0


class ErrorResponse(BaseModel):
    """Unified API error response."""

    error: str
    message: str
    details: dict = Field(default_factory=dict)
