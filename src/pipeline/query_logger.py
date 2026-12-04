import asyncio

from src.pipeline.schemas import QueryLogEntry
import json
from dataclasses import asdict
from pathlib import Path

class QueryLogger:

    def __init__(self, batch_size: int = 10, log_file: str = "data/query_logs.jsonl",):
        self.batch_size = batch_size
        self.log_file = log_file
        self.buffer: list[QueryLogEntry] = []
        self.logs: list[QueryLogEntry] = []
        self.lock = asyncio.Lock()

    async def log(self, entry: QueryLogEntry):
        batch = None

        async with self.lock:
            self.buffer.append(entry)

            if len(self.buffer) >= self.batch_size:
                batch = self.buffer.copy()
                self.buffer.clear()

        # Lock 已经释放，再执行批量写入
        if batch:
            await asyncio.to_thread(self._write_batch, batch)


    async def flush(self):
        async with self.lock:
            if not self.buffer:
                return

            batch = self.buffer.copy()
            self.buffer.clear()

        # Lock 已经释放，再执行批量写入
        await asyncio.to_thread(self._write_batch, batch)

    def _write_batch(self, batch: list[QueryLogEntry]):
        log_path = Path(self.log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        with log_path.open("a", encoding="utf-8") as file:
            for entry in batch:
                log_data = asdict(entry)

                log_data["timestamp"] = entry.timestamp.isoformat()

                file.write(
                    json.dumps(log_data, ensure_ascii=False) + "\n"
                )

        self.logs.extend(batch)