"""Authentication helpers: UI session for the browser, OAuth token for the REST API.

A saved Playwright storage state is NOT used for the UI: FlexPlus ends the server session when the logged-in tab
closes and rejects a replayed saved session (see products/flexplus/standards.md). conftest.py keeps one anchor tab
open for the whole session instead.
"""
import os

import requests
from playwright.sync_api import BrowserContext, Page

from helpers.flexplus import login


def ensure_flexplus_session(context: BrowserContext) -> Page:
    """Log in once on a new anchor tab and return it. The caller must keep it open until the session ends."""
    anchor = context.new_page()
    login(anchor)
    return anchor


def api_base_url() -> str:
    base = os.environ.get("FLEX_API_BASE_URL")
    if not base:
        raise RuntimeError("FLEX_API_BASE_URL is not set (host of the Flex REST API; no trailing slash).")
    return base.rstrip("/")


def get_oauth_token() -> str:
    """POST /api/oauth2/token with client credentials from the environment (variable names only; never printed)."""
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
