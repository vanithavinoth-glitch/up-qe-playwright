"""Global log of every record the suite creates, used only for cleanup (never as a fixture source)."""
import json
import time
from datetime import datetime, timezone
from pathlib import Path

RECORDS = Path(".qa-memory/working/qa-auto-records.json")
CREATED_ENTITIES = Path("created_entities.json")


def _append(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = path.read_text() if path.exists() else ""
    rows = json.loads(text) if text.strip() else []
    rows.append(row)
    path.write_text(json.dumps(rows, indent=2))
    json.loads(path.read_text())  # a half-written or hand-edited file must fail here, not later


def record_created(kind: str, uid: str, meta: dict | None = None) -> None:
    """Append one created entity to the cleanup log and to created_entities.json (JSON lists, parsed back after writing)."""
    _append(RECORDS, {"kind": kind, "identifier": uid, "createdAt": int(time.time() * 1000), **({"meta": meta} if meta else {})})
    _append(
        CREATED_ENTITIES,
        {
            "kind": kind,
            "identifier": uid,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "environment": "qe-test",
            **(meta or {}),
        },
    )
