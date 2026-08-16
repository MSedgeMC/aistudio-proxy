"""
Quota Meter API Router

Exposes real-time quota tracking state:
- GET /v1/quota - current token usage per model vs configured limits,
  plus overall soft/hard limits and rotation status.
"""

import logging
import os

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from config.global_state import GlobalState
from config.settings import MODEL_QUOTA_LIMITS, QUOTA_HARD_LIMIT, QUOTA_SOFT_LIMIT
from ..utils_ext.usage_tracker import get_profile_usage

logger = logging.getLogger("QuotaRouter")

router = APIRouter(prefix="/v1/quota", tags=["quota"])


def _resolve_profile_path() -> str:
    """Best-effort current auth profile path from state."""
    from api_utils.server_state import state

    return getattr(state, "current_auth_profile_path", None) or ""


@router.get("")
async def quota_status() -> JSONResponse:
    """Current quota usage vs configured limits."""
    try:
        profile_path = _resolve_profile_path()
        model_usage = dict(GlobalState.current_profile_model_usage)

        total_used = 0
        models = []
        for model_id, used in sorted(model_usage.items()):
            limit = MODEL_QUOTA_LIMITS.get(model_id, QUOTA_HARD_LIMIT)
            total_used += used
            models.append(
                {
                    "model": model_id,
                    "used_tokens": used,
                    "limit_tokens": limit,
                    "percent": round(used / limit * 100, 2) if limit else 0.0,
                }
            )

        profile_usage_total = (
            get_profile_usage(profile_path) if profile_path else 0
        )

        return JSONResponse(
            content={
                "quota_exceeded": bool(GlobalState.IS_QUOTA_EXCEEDED),
                "needs_rotation": bool(GlobalState.NEEDS_ROTATION),
                "last_error_type": GlobalState.last_error_type,
                "soft_limit_tokens": QUOTA_SOFT_LIMIT,
                "hard_limit_tokens": QUOTA_HARD_LIMIT,
                "total_used_tokens": total_used,
                "overall_percent": round(
                    total_used / QUOTA_HARD_LIMIT * 100, 2
                )
                if QUOTA_HARD_LIMIT
                else 0.0,
                "models": models,
                "active_profile": os.path.basename(profile_path) or None,
                "active_profile_usage_tokens": profile_usage_total,
                "profile_count": len(
                    [
                        f
                        for f in (
                            _list_profiles("auth_profiles/active")
                            + _list_profiles("auth_profiles/saved")
                        )
                    ]
                ),
            }
        )
    except Exception as e:
        logger.error(f"[quota] Status failed: {e}")
        return JSONResponse(content={"error": str(e)}, status_code=500)


def _list_profiles(directory: str) -> list:
    import glob

    if not os.path.isdir(directory):
        return []
    return glob.glob(os.path.join(directory, "*.json"))
