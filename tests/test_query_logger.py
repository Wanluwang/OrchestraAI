import pytest
import asyncio
import json
from datetime import datetime, timezone

from src.pipeline.query_logger import QueryLogger
from src.pipeline.schemas import QueryLogEntry


def create_log_entry(request_id: str) -> QueryLogEntry:
    return QueryLogEntry(
        request_id=request_id,
        user_id="user-001",
        session_id="session-001",
        query="What is Python?",
        response="Python is a programming language.",
        model="gpt-4",
        prompt_tokens=10,
        completion_tokens=20,
        total_tokens=30,
        latency_ms=850.0,
        timestamp=datetime.now(timezone.utc),
    )


@pytest.mark.asyncio
async def test_log_is_buffered():
    logger = QueryLogger(batch_size=3)

    await logger.log(create_log_entry("1"))

    assert len(logger.buffer) == 1
    assert len(logger.logs) == 0


@pytest.mark.asyncio
async def test_buffer_flushes_when_batch_size_reached():
    logger = QueryLogger(batch_size=2)

    await logger.log(create_log_entry("1"))
    await logger.log(create_log_entry("2"))

    assert len(logger.buffer) == 0
    assert len(logger.logs) == 2


@pytest.mark.asyncio
async def test_manual_flush():
    logger = QueryLogger(batch_size=10)

    await logger.log(create_log_entry("1"))
    await logger.log(create_log_entry("2"))

    await logger.flush()

    assert len(logger.buffer) == 0
    assert len(logger.logs) == 2


@pytest.mark.asyncio
async def test_concurrent_logging():
    logger = QueryLogger(batch_size=10)

    entries = [
        create_log_entry(str(i))
        for i in range(100)
    ]

    await asyncio.gather(
        *(logger.log(entry) for entry in entries)
    )

    await logger.flush()

    assert len(logger.logs) == 100
    
@pytest.mark.asyncio
async def test_logs_are_persisted_to_jsonl(tmp_path):
    log_file = tmp_path / "query_logs.jsonl"

    logger = QueryLogger(
        batch_size=2,
        log_file=str(log_file),
    )

    await logger.log(create_log_entry("1"))
    await logger.log(create_log_entry("2"))

    assert log_file.exists()

    lines = log_file.read_text(encoding="utf-8").splitlines()

    assert len(lines) == 2

    first_log = json.loads(lines[0])

    assert first_log["request_id"] == "1"
    assert first_log["model"] == "gpt-4"
    assert first_log["total_tokens"] == 30