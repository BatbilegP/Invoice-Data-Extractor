"""Lemon Squeezy license key validation and usage tracking."""

import os

import requests

LEMONSQUEEZY_API_BASE = "https://api.lemonsqueezy.com/v1"

# Plan limits — keyed by Lemon Squeezy variant ID
PLAN_LIMITS: dict[str, int] = {}  # populated from env at runtime


def _get_plan_limits() -> dict[str, int]:
    """Build variant_id → monthly doc limit mapping from env vars."""
    return {
        os.environ.get("VARIANT_STARTER_ID", ""): 50,
        os.environ.get("VARIANT_PRO_ID", ""): 300,
        os.environ.get("VARIANT_BUSINESS_ID", ""): 999_999,  # unlimited
    }


def _api_headers() -> dict[str, str]:
    api_key = os.environ.get("LEMONSQUEEZY_API_KEY", "")
    return {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/vnd.api+json",
        "Content-Type": "application/vnd.api+json",
    }


def validate_license(key: str) -> dict:
    """Validate a Lemon Squeezy license key.

    Returns:
        {
            "valid": bool,
            "plan": str,        # "starter", "pro", or "business"
            "usage": int,       # current month usage
            "limit": int,       # monthly document limit
            "error": str|None
        }
    """
    try:
        resp = requests.post(
            f"{LEMONSQUEEZY_API_BASE}/licenses/validate",
            json={"license_key": key},
            headers=_api_headers(),
            timeout=10,
        )
        data = resp.json()

        if not data.get("valid", False):
            return {
                "valid": False,
                "plan": "",
                "usage": 0,
                "limit": 0,
                "error": data.get("error", "Invalid license key."),
            }

        meta = data.get("meta", {})
        variant_id = str(meta.get("variant_id", ""))
        plan_limits = _get_plan_limits()
        limit = plan_limits.get(variant_id, 0)

        # Usage stored in license meta activation_usage or custom meta
        usage = meta.get("activation_usage", 0)

        # Determine plan name
        plan_name = "unknown"
        if limit == 50:
            plan_name = "starter"
        elif limit == 300:
            plan_name = "pro"
        elif limit >= 999_999:
            plan_name = "business"

        return {
            "valid": True,
            "plan": plan_name,
            "usage": usage,
            "limit": limit,
            "error": None,
        }

    except requests.RequestException as e:
        return {
            "valid": False,
            "plan": "",
            "usage": 0,
            "limit": 0,
            "error": f"Could not reach Lemon Squeezy API: {e}",
        }


def increment_usage(key: str) -> bool:
    """Increment the usage counter for a license key.

    Returns True if the increment succeeded.
    """
    try:
        resp = requests.post(
            f"{LEMONSQUEEZY_API_BASE}/licenses/increment-usage",
            json={"license_key": key, "increment": 1},
            headers=_api_headers(),
            timeout=10,
        )
        return resp.status_code == 200
    except requests.RequestException:
        return False
