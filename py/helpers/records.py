"""Global log of every record the suite creates, used only for cleanup (never as a fixture source)."""
import json
import time
from pathlib import Path

RECORDS = Path(".qa-memory/working/qa-auto-records.json")


def record_created(kind: str, uid: str, meta: dict | None = None) -> None:
    """Append one created entity to the cleanup log. The file is a JSON list; it is parsed back before writing."""
    RECORDS.parent.mkdir(parents=True, exist_ok=True)
    rows = json.loads(RECORDS.read_text()) if RECORDS.exists() and RECORDS.read_text().strip() else []
    rows.append({"kind": kind, "identifier": uid, "createdAt": int(time.time() * 1000), **({"meta": meta} if meta else {})})
    RECORDS.write_text(json.dumps(rows, indent=2))
    json.loads(RECORDS.read_text())  # parse check: a hand-edited or half-written file must fail here, not later
