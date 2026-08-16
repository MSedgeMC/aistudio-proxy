"""
Usage Analytics API Router

Endpoints for querying request logs and quota usage:
- GET /v1/usage/summary   - aggregate stats over a time window
- GET /v1/usage/models    - per-model token breakdown
- GET /v1/usage/timeline  - time-bucketed request/token series
- GET /v1/usage/recent    - most recent request records
- DELETE /v1/usage        - clear all usage records
"""

import logging

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse

from ..utils_ext.usage_db import (
    clear_usage,
    get_by_model,
    get_recent,
    get_summary,
    get_timeline,
)

logger = logging.getLogger("UsageRouter")

router = APIRouter(prefix="/v1/usage", tags=["usage"])


@router.get("/summary")
async def usage_summary(
    hours: int = Query(default=24, ge=1, le=24 * 30)
) -> JSONResponse:
    """Aggregate usage statistics for the last N hours."""
    try:
        data = await get_summary(hours)
        return JSONResponse(content=data)
    except Exception as e:
        logger.error(f"[usage] Summary failed: {e}")
        return JSONResponse(content={"error": str(e)}, status_code=500)


@router.get("/models")
async def usage_by_model(days: int = Query(default=7, ge=1, le=90)) -> JSONResponse:
    """Per-model usage breakdown for the last N days."""
    try:
        data = await get_by_model(days)
        return JSONResponse(content={"days": days, "models": data})
    except Exception as e:
        logger.error(f"[usage] By-model failed: {e}")
        return JSONResponse(content={"error": str(e)}, status_code=500)


@router.get("/timeline")
async def usage_timeline(
    hours: int = Query(default=24, ge=1, le=24 * 30),
    bucket_minutes: int = Query(default=60, ge=5, le=1440),
) -> JSONResponse:
    """Request/token counts bucketed over the last N hours."""
    try:
        data = await get_timeline(hours, bucket_minutes * 60)
        return JSONResponse(
            content={"hours": hours, "bucket_minutes": bucket_minutes, "buckets": data}
        )
    except Exception as e:
        logger.error(f"[usage] Timeline failed: {e}")
        return JSONResponse(content={"error": str(e)}, status_code=500)


@router.get("/recent")
async def usage_recent(limit: int = Query(default=50, ge=1, le=500)) -> JSONResponse:
    """Most recent request records."""
    try:
        data = await get_recent(limit)
        return JSONResponse(content={"recent": data})
    except Exception as e:
        logger.error(f"[usage] Recent failed: {e}")
        return JSONResponse(content={"error": str(e)}, status_code=500)


@router.delete("")
async def usage_clear() -> JSONResponse:
    """Delete all usage records."""
    try:
        deleted = await clear_usage()
        return JSONResponse(content={"success": True, "deleted_rows": deleted})
    except Exception as e:
        logger.error(f"[usage] Clear failed: {e}")
        return JSONResponse(content={"success": False, "error": str(e)}, status_code=500)
