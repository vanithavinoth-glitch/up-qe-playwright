"""Flex REST API client for fixture seeding and read-back (no browser turns).

STATUS: UNVERIFIED against the live tenant. The paths below come from the KG API extraction (kg/draft/graph.json,
kg/extracted/src/docs/apis). Request bodies are passed in by the caller because the required fields differ per
resource and have not been exercised here; check the field list in the API Markdown before the first live call.
Every create is logged with records.record_created.
"""
import requests

from framework.utils.flex_auth import api_base_url, get_oauth_token
from framework.utils.records import record_created


class FlexApi:
    def __init__(self) -> None:
        self.base = api_base_url()
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Bearer {get_oauth_token()}", "Accept": "application/json"})

    def _call(self, method: str, path: str, **kw) -> dict:
        r = self.session.request(method, f"{self.base}{path}", timeout=60, **kw)
        if r.status_code >= 400:
            raise RuntimeError(f"{method} {path} -> HTTP {r.status_code}: {r.text[:300]}")
        return r.json() if r.content else {}

    def _create(self, kind: str, path: str, body: dict, id_key: str = "id") -> dict:
        out = self._call("POST", path, json=body)
        record_created(kind, str(body.get(id_key) or out.get(id_key) or out.get("uid") or ""), {"via": "api"})
        return out

    def create_account(self, body: dict) -> dict:
        return self._create("account", "/api/configuration/v1/accounts", body)

    def create_service_point(self, body: dict) -> dict:
        return self._create("service_point", "/api/configuration/v1/service-points", body)

    def create_program(self, body: dict) -> dict:
        return self._create("program", "/api/configuration/v1/programs", body)

    def create_device(self, body: dict) -> dict:
        return self._create("device", "/api/configuration/v1/devices", body)

    def subscribe_resource(self, body: dict) -> dict:
        return self._create("subscription", "/api/configuration/v1/subscriptions", body)

    def create_group(self, body: dict) -> dict:
        return self._create("group", "/api/configuration/v1/groups", body)

    def post_mock_telemetry(self, body: dict) -> dict:
        return self._call("POST", "/api/operations/v1/telemetry/", json=body)

    def get_event_details(self, event_id: str) -> dict:
        return self._call("GET", f"/api/operations/v2/events/{event_id}")

    def get_participation_report(self, event_id: str) -> dict:
        return self._call("GET", f"/api/operations/v1/aggregate_participation_report/{event_id}")
