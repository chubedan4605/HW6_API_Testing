"""Build HW06_TestCases_23120279.xlsx from Markdown test specs and optional Newman JSON report."""

import json
import re
from pathlib import Path
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
EXCEL_PATH = ROOT / "HW06_TestCases_23120279.xlsx"
NEWMAN_JSON = ROOT / "reports" / "newman_results.json"

APIS = [
    ("API1_Login_FR02", "API 1: POST /api/login (FR-02)", ROOT / "api1_login"),
    ("API2_ApplyCoupon_FR09", "API 2: POST /api/apply-coupon (FR-09)", ROOT / "api2_coupon"),
    ("API3_OrderStatus_FR18", "API 3: PUT /api/admin/orders/:id/status (FR-18/10)", ROOT / "api3_order_status"),
]


def parse_md_tables(path: Path) -> list[dict]:
    """Parse all Markdown tables in a file into lists of row dicts."""
    lines = path.read_text(encoding="utf-8").splitlines()
    rows = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:\-\|]+\|$", lines[i + 1].strip()):
            headers = [h.strip() for h in line.strip("|").split("|")]
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip().strip("`") for c in lines[i].strip().strip("|").split("|")]
                if len(cells) >= len(headers):
                    rows.append(dict(zip(headers, cells)))
                i += 1
        else:
            i += 1
    return rows


def load_newman_results() -> dict[str, dict]:
    """Map base TC_ID (e.g. LOGIN-DP-01) -> {status, http_code, note} from Newman JSON export."""
    if not NEWMAN_JSON.exists():
        return {}
    data = json.loads(NEWMAN_JSON.read_text(encoding="utf-8"))
    executions = data.get("run", {}).get("executions", [])
    agg: dict[str, dict] = {}
    for ex in executions:
        name = ex.get("item", {}).get("name", "")
        m = re.match(r"^\[((?:LOGIN|COUPON|ORDER)-(?:DP|ST|SEC|SCH|EXT)-\d+)[a-z]?\]", name)
        if not m:
            continue
        tc_id = m.group(1)
        code = ex.get("response", {}).get("code", "")
        assertions = ex.get("assertions", [])
        failed_msgs = [
            f"{a.get('assertion', '')}: {a.get('error', {}).get('message', '')}"
            for a in assertions
            if a.get("error")
        ]
        cur = agg.setdefault(tc_id, {"passed": True, "codes": [], "failures": []})
        if code != "":
            cur["codes"].append(str(code))
        if failed_msgs:
            cur["passed"] = False
            cur["failures"].extend(failed_msgs)

    result = {}
    for tc_id, info in agg.items():
        result[tc_id] = {
            "exec_status": "PASS" if info["passed"] else "FAIL",
            "actual_code": " / ".join(dict.fromkeys(info["codes"])),
            "note": "; ".join(info["failures"]) if info["failures"] else "All assertions passed",
        }
    return result


def collect_api_rows(api_dir: Path, newman_map: dict) -> tuple[list[dict], dict]:
    ai_raw = parse_md_tables(api_dir / "01_ai_generated.md")
    audit_raw = parse_md_tables(api_dir / "02_audit.md")
    ext_raw = parse_md_tables(api_dir / "03_extend.md")

    audit_map = {}
    for r in audit_raw:
        if "TC_ID" in r and "Audit Label" in r:
            audit_map[r["TC_ID"]] = {
                "label": r.get("Audit Label", ""),
                "reason": r.get("Lý do đánh giá (Reasoning)", ""),
                "fix": r.get("Chỉnh sửa (Correction)", ""),
            }

    combined = []
    counts = {"ai": 0, "valid": 0, "incomplete": 0, "invalid": 0, "extend": 0, "executed": 0, "passed": 0, "failed": 0}

    for r in ai_raw:
        tc_id = r.get("TC_ID", "")
        if not tc_id:
            continue
        counts["ai"] += 1
        au = audit_map.get(tc_id, {"label": "", "reason": "", "fix": ""})
        lbl = au["label"].upper()
        if lbl == "VALID":
            counts["valid"] += 1
        elif lbl == "INCOMPLETE":
            counts["incomplete"] += 1
        elif lbl == "INVALID":
            counts["invalid"] += 1

        nm = newman_map.get(tc_id)
        if nm:
            counts["executed"] += 1
            counts["passed" if nm["exec_status"] == "PASS" else "failed"] += 1

        combined.append({
            "TC_ID": tc_id,
            "Source": "AI-Generated",
            "Category": r.get("Category", ""),
            "Technique": r.get("Technique", ""),
            "Precondition": r.get("Precondition / State", r.get("Scenario", "")),
            "Request": r.get("Action / Request Body", r.get("Request Body", "")),
            "Expected Status": r.get("Expected Status", ""),
            "Expected Result": r.get("Expected Result", ""),
            "Audit Label": au["label"],
            "Audit / Why AI Missed": f"{au['reason']} | Fix: {au['fix']}".strip(" |"),
            "Execution Status": nm["exec_status"] if nm else "PENDING",
            "Actual HTTP Status": nm["actual_code"] if nm else "",
            "Execution Notes": nm["note"] if nm else "Run Newman to populate",
        })

    for r in ext_raw:
        tc_id = r.get("TC_ID", "")
        if not tc_id:
            continue
        counts["extend"] += 1
        nm = newman_map.get(tc_id)
        if nm:
            counts["executed"] += 1
            counts["passed" if nm["exec_status"] == "PASS" else "failed"] += 1

        combined.append({
            "TC_ID": tc_id,
            "Source": "Manual Extend",
            "Category": r.get("Category", ""),
            "Technique": r.get("Technique", ""),
            "Precondition": r.get("Precondition / State", ""),
            "Request": r.get("Action / Request Body", ""),
            "Expected Status": r.get("Expected Status", ""),
            "Expected Result": r.get("Expected Result", ""),
            "Audit Label": "EXTEND",
            "Audit / Why AI Missed": r.get("Lý do AI bỏ sót (Why AI Missed It)", ""),
            "Execution Status": nm["exec_status"] if nm else "PENDING",
            "Actual HTTP Status": nm["actual_code"] if nm else "",
            "Execution Notes": nm["note"] if nm else "Run Newman to populate",
        })

    return combined, counts


def style_sheet(ws, col_widths: list[int], status_col_idx: int | None = None, audit_col_idx: int | None = None):
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    thin = Side(style="thin", color="D9D9D9")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    fills = {
        "PASS": PatternFill("solid", fgColor="C6EFCE"),
        "FAIL": PatternFill("solid", fgColor="FFC7CE"),
        "PENDING": PatternFill("solid", fgColor="FFEB9C"),
        "VALID": PatternFill("solid", fgColor="E2EFDA"),
        "INCOMPLETE": PatternFill("solid", fgColor="FFF2CC"),
        "INVALID": PatternFill("solid", fgColor="FCE4D6"),
        "EXTEND": PatternFill("solid", fgColor="DDEBF7"),
    }

    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.row_dimensions[1].height = 28

    for row in ws.iter_rows(min_row=2):
        for idx, cell in enumerate(row, start=1):
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = border
            val = str(cell.value or "").upper()
            if idx == status_col_idx and val in fills:
                cell.fill = fills[val]
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal="center", vertical="top")
            elif idx == audit_col_idx and val in fills:
                cell.fill = fills[val]
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal="center", vertical="top")

    for i, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def main():
    newman_map = load_newman_results()
    wb = openpyxl.Workbook()
    ws_sum = wb.active
    ws_sum.title = "Summary"

    sum_headers = [
        "API",
        "AI Generated",
        "Audit VALID",
        "Audit INCOMPLETE",
        "Audit INVALID",
        "Manual Extend",
        "Total TCs",
        "Executed",
        "Passed",
        "Failed",
    ]
    ws_sum.append(sum_headers)

    detail_headers = [
        "TC_ID",
        "Source",
        "Category",
        "Technique",
        "Precondition",
        "Request",
        "Expected Status",
        "Expected Result",
        "Audit Label",
        "Audit Reasoning / Why AI Missed",
        "Execution Status",
        "Actual HTTP Status",
        "Execution Notes",
    ]

    total_tcs = 0
    for sheet_name, label, api_dir in APIS:
        rows, c = collect_api_rows(api_dir, newman_map)
        total_tcs += len(rows)
        ws_sum.append([
            label, c["ai"], c["valid"], c["incomplete"], c["invalid"],
            c["extend"], c["ai"] + c["extend"], c["executed"], c["passed"], c["failed"],
        ])

        ws = wb.create_sheet(sheet_name)
        ws.append(detail_headers)
        for r in rows:
            ws.append([
                r["TC_ID"], r["Source"], r["Category"], r["Technique"],
                r["Precondition"], r["Request"], r["Expected Status"], r["Expected Result"],
                r["Audit Label"], r["Audit / Why AI Missed"],
                r["Execution Status"], r["Actual HTTP Status"], r["Execution Notes"],
            ])
        style_sheet(ws, [16, 14, 18, 22, 34, 42, 14, 38, 14, 44, 16, 16, 40], status_col_idx=11, audit_col_idx=9)

    ws_sum.append([
        "TOTAL",
        "=SUM(B2:B4)", "=SUM(C2:C4)", "=SUM(D2:D4)", "=SUM(E2:E4)",
        "=SUM(F2:F4)", "=SUM(G2:G4)", "=SUM(H2:H4)", "=SUM(I2:I4)", "=SUM(J2:J4)",
    ])
    for cell in ws_sum[5]:
        cell.font = Font(bold=True)
    style_sheet(ws_sum, [44, 14, 14, 18, 14, 15, 12, 12, 12, 12])
    ws_sum["A7"] = "Student: Nguyễn Lê Quang Kan — MSSV: 23120279"
    ws_sum["A7"].font = Font(italic=True, color="1F4E78")

    assert total_tcs == 134, f"Expected 134 total TCs in Excel, got {total_tcs}"
    wb.save(EXCEL_PATH)
    mode = f"with Newman results ({len(newman_map)} TCs matched)" if newman_map else "pending Newman run"
    print(f"OK: Generated {EXCEL_PATH.name} ({total_tcs} TCs, {mode})")


if __name__ == "__main__":
    main()
