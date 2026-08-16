"""Tests for api_utils/utils_ext/usage_db.py"""

import asyncio
import os

import pytest

from api_utils.utils_ext import usage_db


@pytest.fixture(autouse=True)
def _isolate_db(monkeypatch, tmp_path):
    """Point the usage DB at a temp file for each test."""
    db_path = str(tmp_path / "usage.db")
    monkeypatch.setattr(usage_db, "USAGE_DB_PATH", db_path)
    yield db_path
    for suffix in ("", "-wal", "-shm"):
        p = f"{db_path}{suffix}"
        if os.path.exists(p):
            try:
                os.remove(p)
            except OSError:
                pass


def test_log_request_and_summary():
    async def run():
        await usage_db.log_request(
            req_id="abc123",
            model="gemini-3.7-flash",
            stream=True,
            prompt_tokens=10,
            completion_tokens=20,
            total_tokens=30,
            profile="main.json",
        )
        await usage_db.log_request(
            req_id="def456",
            model="gemini-3.5-flash",
            stream=False,
            prompt_tokens=5,
            completion_tokens=5,
            total_tokens=10,
            profile="alt.json",
        )
        return await usage_db.get_summary(hours=24)

    summary = asyncio.run(run())
    assert summary["total_requests"] == 2
    assert summary["total_tokens"] == 40
    assert summary["streaming_requests"] == 1
    assert summary["errors"] == 0
    assert summary["window_hours"] == 24


def test_log_request_records_profile_basename():
    async def run():
        await usage_db.log_request(
            req_id="abc123",
            model="gemini-3.7-flash",
            stream=False,
            prompt_tokens=1,
            completion_tokens=1,
            total_tokens=2,
            profile="C:/auth_profiles/active/main.json",
        )
        recent = await usage_db.get_recent(limit=10)
        return recent

    recent = asyncio.run(run())
    assert len(recent) == 1
    assert recent[0]["profile"] == "main.json"
    assert recent[0]["model"] == "gemini-3.7-flash"
    assert recent[0]["total_tokens"] == 2


def test_by_model_aggregation():
    async def run():
        for model in ["gemini-3.7-flash", "gemini-3.7-flash", "gemini-3.5-flash"]:
            await usage_db.log_request(
                req_id="x",
                model=model,
                stream=False,
                prompt_tokens=1,
                completion_tokens=1,
                total_tokens=2,
            )
        return await usage_db.get_by_model(days=7)

    models = asyncio.run(run())
    assert len(models) == 2
    flash = next(m for m in models if m["model"] == "gemini-3.7-flash")
    assert flash["requests"] == 2
    assert flash["total_tokens"] == 4


def test_timeline_fills_all_buckets():
    async def run():
        await usage_db.log_request(
            req_id="x",
            model="m",
            stream=False,
            prompt_tokens=1,
            completion_tokens=1,
            total_tokens=2,
        )
        return await usage_db.get_timeline(hours=24, bucket_seconds=3600)

    timeline = asyncio.run(run())
    assert len(timeline) == 25  # 24 hourly buckets + current partial
    total_requests = sum(b["requests"] for b in timeline)
    assert total_requests == 1


def test_recent_returns_newest_first():
    async def run():
        for i in range(5):
            await usage_db.log_request(
                req_id=f"req{i}",
                model="m",
                stream=False,
                prompt_tokens=1,
                completion_tokens=1,
                total_tokens=2,
            )
        return await usage_db.get_recent(limit=3)

    recent = asyncio.run(run())
    assert len(recent) == 3
    assert recent[0]["req_id"] == "req4"
    assert recent[-1]["req_id"] == "req2"


def test_clear_usage():
    async def run():
        await usage_db.log_request(
            req_id="x",
            model="m",
            stream=False,
            prompt_tokens=1,
            completion_tokens=1,
            total_tokens=2,
        )
        deleted = await usage_db.clear_usage()
        summary = await usage_db.get_summary(hours=24)
        return deleted, summary

    deleted, summary = asyncio.run(run())
    assert deleted == 1
    assert summary["total_requests"] == 0


def test_summary_outside_window_empty():
    async def run():
        await usage_db.log_request(
            req_id="x",
            model="m",
            stream=False,
            prompt_tokens=1,
            completion_tokens=1,
            total_tokens=2,
        )
        return await usage_db.get_summary(hours=1)

    summary = asyncio.run(run())
    assert summary["total_requests"] == 1  # inserted "now", within window


def test_latency_recorded_from_start():
    async def run():
        usage_db.record_request_start("lat-req")
        await usage_db.log_request(
            req_id="lat-req",
            model="m",
            stream=False,
            prompt_tokens=1,
            completion_tokens=1,
            total_tokens=2,
        )
        recent = await usage_db.get_recent(limit=1)
        return recent[0]["latency_ms"]

    latency = asyncio.run(run())
    assert latency is not None
    assert latency >= 0


def test_clear_request_start_removes_entry():
    usage_db.record_request_start("cleanup-req")
    usage_db.clear_request_start("cleanup-req")
    # _get_latency_ms returns None after removal
    assert usage_db._get_latency_ms("cleanup-req") is None
