from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass
class QueryLogEntry:
    request_id: str
    user_id: str
    session_id: str

    query: str
    response: str

    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

    latency_ms: float

    timestamp: datetime