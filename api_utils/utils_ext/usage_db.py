"""
SQLite-backed usage analytics for request logging and quota tracking.

Provides an append-only request log (requests table) plus aggregation
helpers used by the /v1/usage endpoints. All writes are serialized with
a thread lock and executed off the event loop to avoid blocking.
"""

import asyncio
import logging
import os
import sqlite3
import threading
import time
from typing import Any, Dict, List, Optional

logger = logging.getLogger("UsageDb")

USAGE_DB_PATH = os.path.join("config", "usage.db")

_THREAD_LOCK = threading.Lock()

# Track request start times (req_id -> epoch seconds) so latency can be
# computed when the response completes.
_REQ_START_TIMES: Dict[str, float] = {}
_START_TIMES_LOCK = threading.Lock()

_SCHEMA = """
CREATE TABLE IF NOT EXISTS requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp REAL NOT NULL,
    req_id TEXT NOT NULL,
    model TEXT,
    stream INTEGER NOT NULL DEFAULT 0,
    prompt_tokens INTEGER NOT NULL DEFAULT 0,
    completion_tokens INTEGER NOT NULL DEFAULT 0,
    total_tokens INTEGER NOT NULL DEFAULT 0,
    latency_ms INTEGER,
    status TEXT NOT NULL DEFAULT 'success',
    profile TEXT
);
CREATE INDEX IF NOT EXISTS idx_requests_timestamp ON requests(timestamp);
CREATE INDEX IF NOT EXISTS idx_requests_model ON requests(model);
"""


def _connect() -> sqlite3.Connection:
    """Open a connection to the usage database, creating schema if needed."""
    os.makedirs(os.path.dirname(USAGE_DB_PATH), exist_ok=True)
    conn = sqlite3.connect(USAGE_DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    with conn:
        conn.executescript(_SCHEMA)
    return conn


def record_request_start(req_id: str) -> None:
    """Record the start time of a request for latency computation."""
    with _START_TIMES_LOCK:
        _REQ_START_TIMES[req_id] = time.time()


def clear_request_start(req_id: str) -> None:
    """Remove the recorded start time for a request."""
    with _START_TIMES_LOCK:
        _REQ_START_TIMES.pop(req_id, None)


def _get_latency_ms(req_id: str) -> Optional[int]:
    """Compute elapsed milliseconds since request start (if known)."""
    with _START_TIMES_LOCK:
        start = _REQ_START_TIMES.get(req_id)
        if start is None:
            return None
        elapsed = time.time() - start
        _REQ_START_TIMES.pop(req_id, None)
        return int(elapsed * 1000)


def log_request_sync(
    req_id: str,
    model: str,
    stream: bool,
    prompt_tokens: int,
    completion_tokens: int,
    total_tokens: int,
    status: str = "success",
    profile: Optional[str] = None,
) -> None:
    """Insert a request record. Called from worker threads/event loop."""
    try:
        latency_ms = _get_latency_ms(req_id)
        profile_basename = os.path.basename(profile) if profile else None
        with _THREAD_LOCK:
            conn = _connect()
            try:
                with conn:
                    conn.execute(
                        """
                        INSERT INTO requests (
                            timestamp, req_id, model, stream,
                            prompt_tokens, completion_tokens, total_tokens,
                            latency_ms, status, profile
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            time.time(),
                            req_id,
                            model,
                            1 if stream else 0,
                            prompt_tokens,
                            completion_tokens,
                            total_tokens,
                            latency_ms,
                            status,
                            profile_basename,
                        ),
                    )
            finally:
                conn.close()
    except Exception as e:
        logger.error(f"[usage_db] Failed to log request {req_id}: {e}")


async def log_request(**kwargs: Any) -> None:
    """Async wrapper around log_request_sync."""
    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, lambda: log_request_sync(**kwargs))


def _query(sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
    """Run a read query and return rows as dicts."""
    try:
        with _THREAD_LOCK:
            conn = _connect()
            try:
                with conn:
                    rows = conn.execute(sql, params).fetchall()
                return [dict(row) for row in rows]
            finally:
                conn.close()
    except Exception as e:
        logger.error(f"[usage_db] Query failed: {e}")
        return []


def get_summary_sync(hours: int = 24) -> Dict[str, Any]:
    """Aggregate usage summary for the last N hours."""
    since = time.time() - hours * 3600
    rows = _query(
        """
        SELECT
            COUNT(*) AS total_requests,
            COALESCE(SUM(total_tokens), 0) AS total_tokens,
            COALESCE(AVG(latency_ms), 0) AS avg_latency_ms,
            COALESCE(SUM(stream), 0) AS streaming_requests,
            SUM(CASE WHEN status != 'success' THEN 1 ELSE 0 END) AS errors
        FROM requests WHERE timestamp >= ?
        """,
        (since,),
    )
    summary = rows[0] if rows else {}
    total = int(summary.get("total_requests", 0) or 0)
    errors = int(summary.get("errors", 0) or 0)
    summary["errors"] = errors
    summary["error_rate"] = round(errors / total, 4) if total else 0.0
    summary["window_hours"] = hours
    return summary


def get_by_model_sync(days: int = 7) -> List[Dict[str, Any]]:
    """Per-model usage breakdown for the last N days."""
    since = time.time() - days * 86400
    rows = _query(
        """
        SELECT
            COALESCE(model, 'unknown') AS model,
            COUNT(*) AS requests,
            COALESCE(SUM(prompt_tokens), 0) AS prompt_tokens,
            COALESCE(SUM(completion_tokens), 0) AS completion_tokens,
            COALESCE(SUM(total_tokens), 0) AS total_tokens
        FROM requests WHERE timestamp >= ?
        GROUP BY model ORDER BY total_tokens DESC
        """,
        (since,),
    )
    return rows


def get_timeline_sync(hours: int = 24, bucket_seconds: int = 3600) -> List[Dict[str, Any]]:
    """Requests/tokens bucketed over the last N hours."""
    since = time.time() - hours * 3600
    rows = _query(
        """
        SELECT
            CAST((timestamp - ?) / ? AS INTEGER) AS bucket,
            COUNT(*) AS requests,
            COALESCE(SUM(total_tokens), 0) AS tokens
        FROM requests WHERE timestamp >= ?
        GROUP BY bucket ORDER BY bucket ASC
        """,
        (since, bucket_seconds, since),
    )
    filled = []
    bucket_count = int(hours * 3600 // bucket_seconds)
    by_bucket = {int(r["bucket"]): r for r in rows}
    for i in range(bucket_count + 1):
        if i in by_bucket:
            filled.append(
                {
                    "bucket_index": i,
                    "requests": int(by_bucket[i]["requests"]),
                    "tokens": int(by_bucket[i]["tokens"]),
                }
            )
        else:
            filled.append({"bucket_index": i, "requests": 0, "tokens": 0})
    return filled


def get_recent_sync(limit: int = 50) -> List[Dict[str, Any]]:
    """Most recent request records."""
    rows = _query(
        """
        SELECT id, timestamp, req_id, model, stream, prompt_tokens,
               completion_tokens, total_tokens, latency_ms, status, profile
        FROM requests ORDER BY id DESC LIMIT ?
        """,
        (max(1, min(limit, 500)),),
    )
    return rows


def clear_usage_sync() -> int:
    """Delete all usage records, returning the number of deleted rows."""
    try:
        with _THREAD_LOCK:
            conn = _connect()
            try:
                with conn:
                    cur = conn.execute("DELETE FROM requests")
                return cur.rowcount
            finally:
                conn.close()
    except Exception as e:
        logger.error(f"[usage_db] Clear failed: {e}")
        return 0


async def get_summary(hours: int = 24) -> Dict[str, Any]:
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, lambda: get_summary_sync(hours))


async def get_by_model(days: int = 7) -> List[Dict[str, Any]]:
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, lambda: get_by_model_sync(days))


async def get_timeline(hours: int = 24, bucket_seconds: int = 3600) -> List[Dict[str, Any]]:
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(
        None, lambda: get_timeline_sync(hours, bucket_seconds)
    )


async def get_recent(limit: int = 50) -> List[Dict[str, Any]]:
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, lambda: get_recent_sync(limit))


async def clear_usage() -> int:
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, clear_usage_sync)
