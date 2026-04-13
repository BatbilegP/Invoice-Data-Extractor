"""API key authentication via Lemon Squeezy license validation."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi import Header, HTTPException

# Add project root to path so we can import utils
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils.auth import validate_license


async def verify_api_key(x_api_key: str = Header(..., description="Lemon Squeezy license key")) -> dict:
    """Validate API key via Lemon Squeezy.

    Raises HTTPException(401) on invalid key.
    Returns license_info dict on success.
    """
    license_info = validate_license(x_api_key)
    if not license_info["valid"]:
        raise HTTPException(
            status_code=401,
            detail=license_info.get("error", "Invalid API key."),
        )
    remaining = license_info["limit"] - license_info["usage"]
    if remaining <= 0:
        raise HTTPException(
            status_code=429,
            detail=f"Usage limit reached ({license_info['usage']}/{license_info['limit']}). Upgrade your plan.",
        )
    license_info["_key"] = x_api_key
    return license_info
