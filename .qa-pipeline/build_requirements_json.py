"""Build extracted_requirements.json from 'Flex Platform - Test Cases.xlsx'.

Faithful extraction: no fabricated fields; unspecified values -> "unknown".
Preserves original row order and records source sheet + Excel row number.
"""
import json
from pathlib import Path

import openpyxl

SRC = Path("/Users/Vanitha.Vinoth/uplight_QE_Repo/up-qe-playwright/Flex Platform - Test Cases.xlsx")
OUT = Path("/Users/Vanitha.Vinoth/uplight_QE_Repo/up-qe-playwright/extracted_requirements.json")

wb = openpyxl.load_workbook(SRC, data_only=True)


def clean(v):
    if v is None:
        return ""
    return str(v).replace("\r\n", "\n").replace("\r", "\n").strip()


def val(row_map, header):
    t = clean(row_map.get(header))
    return t if t else "unknown"


records = []
sheets_meta = []

for sheet_name in wb.sheetnames:
    ws = wb[sheet_name]
    rows = list(ws.iter_rows(values_only=True))
    # locate header row (contains "Test ID" and "Test Case Title")
    header_idx = None
    for i, r in enumerate(rows):
        cells = [clean(c) for c in r]
        if "Test ID" in cells and "Test Case Title" in cells:
            header_idx = i
            break
    sheets_meta.append({"sheet": sheet_name, "rows_total": len(rows)})
    if header_idx is None:
        continue
    headers = [clean(c) for c in rows[header_idx]]
    for i in range(header_idx + 1, len(rows)):
        excel_row = i + 1  # 1-based Excel row number
        raw = rows[i]
        if not any(clean(c) for c in raw):
            continue  # fully empty row
        row_map = {headers[j]: raw[j] if j < len(raw) else None for j in range(len(headers)) if headers[j]}
        rec = {
            "case_id": val(row_map, "Test ID"),
            "title": val(row_map, "Test Case Title"),
            "module": val(row_map, "Category"),
            "priority": val(row_map, "Priority"),
            "preconditions": "unknown",  # no preconditions column in source workbook
            "test_steps": val(row_map, "Test Steps"),
            "expected_results": "unknown",  # no separate column; Given/When/Then outcomes are embedded in test_steps
            "test_data": "unknown",  # no test data column in source workbook
            "tags": {
                "dispatch_type": val(row_map, "Dispatch Type"),
                "dispatch_timing": val(row_map, "Dispatch Timing"),
                "creation_method": val(row_map, "Creation Method"),
                "dispatch_scope": val(row_map, "Dispatch Scope"),
                "verifies_dispatch_feedback": val(row_map, "Verifies Dispatch Feedback"),
                "platform": val(row_map, "Platform"),
                "environments": val(row_map, "Environments"),
            },
            "tenants": val(row_map, "Tenants"),
            "tenant_count": val(row_map, "Tenant Count"),
            "source": {"file": SRC.name, "sheet": sheet_name, "row": excel_row},
        }
        records.append(rec)

payload = {
    "source_file": SRC.name,
    "extracted_at": "2026-12-01",
    "extractor": "scripts/parse_excel.py + openpyxl direct read",
    "sheets_read": sheets_meta,
    "total_test_cases": len(records),
    "notes": [
        "Header row in sheet 'Unique_Test_Cases' is Excel row 3; data starts at row 4.",
        "Source workbook has no explicit Preconditions, Expected Results, or Test Data columns; these are marked 'unknown'. Expected outcomes are embedded in the Given/When/Then text of 'test_steps'.",
        "Rows without a Test ID value have case_id 'unknown' (present in source).",
    ],
    "test_cases": records,
}

OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"Wrote {OUT} with {len(records)} test cases from {len(wb.sheetnames)} sheet(s): {wb.sheetnames}")
for r in records:
    print(f"  row {r['source']['row']:>3} | {r['case_id']:<8} | {r['title'][:60]}")
