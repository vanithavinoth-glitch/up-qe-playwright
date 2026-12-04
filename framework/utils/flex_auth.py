"""REST API authentication (OAuth client credentials). Variable NAMES only; values are never printed."""
import os

import requests


def api_base_url() -> str:
    base = os.environ.get("FLEX_API_BASE_URL")
    if not base:
        raise RuntimeError("FLEX_API_BASE_URL is not set (host of the Flex REST API; no trailing slash).")
    return base.rstrip("/")


def get_oauth_token() -> str:
    """POST /api/oauth2/token with client credentials from the environment."""
    missing = [v for v in ("FLEX_API_BASE_URL", "FLEX_CLIENT_ID", "FLEX_CLIENT_SECRET") if not os.environ.get(v)]
    if missing:
        raise RuntimeError(f"Missing environment variables: {', '.join(missing)} (names only; add them to .env).")
    r = requests.post(
        f"{api_base_url()}/api/oauth2/token",
        data={"grant_type": "client_credentials"},
        auth=(os.environ["FLEX_CLIENT_ID"], os.environ["FLEX_CLIENT_SECRET"]),
        timeout=30,
    )
    r.raise_for_status()
    return r.json()["access_token"]
