"""Render per-bug Newman execution evidence screenshots from real hw06/reports/newman_results.json."""

import html
import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NEWMAN_JSON = ROOT / "reports" / "newman_results.json"
OUT_DIR = ROOT / "screenshots" / "issues"
OUT_DIR.mkdir(parents=True, exist_ok=True)

BROWSER = next(
    b for b in [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    ] if b.exists()
)

# Map each BUG-01..BUG-12 to the primary failing TC ID(s) in real newman_results.json
BUG_TO_TCS = {
    "bug01": ("BUG-01", "POST /api/login — login_attempts increments +2 (locks after 2 failures)", ["LOGIN-EXT-01", "LOGIN-ST-03"]),
    "bug02": ("BUG-02", "POST /api/login — Lockout lasts 180s instead of 30s (FR-02)", ["LOGIN-ST-07", "LOGIN-EXT-02"]),
    "bug03": ("BUG-03", "POST /api/login — Exposes plaintext password & internal fields (SEC-01)", ["LOGIN-SEC-03", "LOGIN-EXT-06"]),
    "bug04": ("BUG-04", "POST /api/login — JWT missing expiration claim exp (AI Missed)", ["LOGIN-EXT-04"]),
    "bug05": ("BUG-05", "Validation/Error Handling — Missing 400, 500 crash on text/plain, HTML stack leak", ["LOGIN-DP-10", "LOGIN-SEC-08", "LOGIN-SEC-09"]),
    "bug06": ("BUG-06", "POST /api/apply-coupon — Wrong percent formula total*(1-value) -> -4,500,000", ["COUPON-DP-01", "COUPON-EXT-05"]),
    "bug07": ("BUG-07", "POST /api/apply-coupon — BVA off-by-one (> instead of >= on min_order_amount)", ["COUPON-DP-04", "COUPON-DP-07"]),
    "bug08": ("BUG-08", "POST /api/apply-coupon — Missing JWT authentication (SEC-02 & FR-09 C4)", ["COUPON-SEC-01", "COUPON-SEC-02"]),
    "bug09": ("BUG-09", "POST /api/apply-coupon — IDOR & C5 usage limit bypass via fake/omitted user_id", ["COUPON-SEC-03", "COUPON-SEC-04", "COUPON-EXT-06"]),
    "bug10": ("BUG-10", "POST /api/apply-coupon — Negative final_amount (-300k) & wrong error priority (AI Missed)", ["COUPON-EXT-01", "COUPON-EXT-02"]),
    "bug11": ("BUG-11", "PUT /api/admin/orders/:id/status — Missing admin role check SEC-03 + Cross-User IDOR", ["ORDER-SEC-03", "ORDER-EXT-05"]),
    "bug12": ("BUG-12", "PUT /api/admin/orders/:id/status — Allows Final State canceled -> delivered (AI Missed)", ["ORDER-EXT-01"]),
}


def decode_stream(stream_obj) -> str:
    if not stream_obj:
        return ""
    data = stream_obj.get("data")
    if isinstance(data, list):
        return bytes(data).decode("utf-8", errors="replace")
    return str(stream_obj)


def format_url(url_obj) -> str:
    if isinstance(url_obj, str):
        return url_obj
    proto = url_obj.get("protocol", "http")
    host = ".".join(url_obj.get("host", []))
    port = f":{url_obj['port']}" if url_obj.get("port") else ""
    path = "/" + "/".join(url_obj.get("path", []))
    return f"{proto}://{host}{port}{path}"


def load_executions():
    raw = json.loads(NEWMAN_JSON.read_text(encoding="utf-8"))
    by_tc: dict[str, list[dict]] = {}
    for ex in raw["run"]["executions"]:
        name = ex["item"]["name"]
        m = re.match(r"^\[((?:LOGIN|COUPON|ORDER)-(?:DP|ST|SEC|SCH|EXT)-\d+)[a-z]?\]", name)
        if m:
            by_tc.setdefault(m.group(1), []).append(ex)
    return by_tc


def render_bug_png(key: str, bug_id: str, title: str, tcs: list[str], by_tc: dict):
    cards = []
    for tc in tcs:
        exs = by_tc.get(tc, [])
        # Pick the failing execution if multiple sub-parts
        ex = next((e for e in exs if any(a.get("error") for a in e.get("assertions", []))), exs[0])
        req = ex.get("request", {})
        resp = ex.get("response", {})
        headers = {h["key"]: h["value"] for h in req.get("header", []) if not h.get("disabled")}
        req_body = (req.get("body") or {}).get("raw", "")
        resp_body = decode_stream(resp.get("stream"))
        if len(resp_body) > 700:
            resp_body = resp_body[:700] + "\n... (truncated)"
        fails = [
            f"FAIL: {a['assertion']} — {a['error']['message']}"
            for a in ex.get("assertions", [])
            if a.get("error")
        ]
        cards.append(f"""
        <div class="card">
          <div class="card-hdr">
            <span class="badge fail">FAILED</span>
            <span class="tc-name">{html.escape(ex['item']['name'])}</span>
            <span class="status">HTTP {resp.get('code')} {html.escape(resp.get('status', ''))} ({resp.get('responseTime', 0)} ms)</span>
          </div>
          <div class="meta"><b>Request:</b> <code>{html.escape(req.get('method', ''))} {html.escape(format_url(req.get('url', {})))}</code> | <b>X-Student-Id:</b> <code>{html.escape(str(headers.get('X-Student-Id', '23120279')))}</code> | <b>Content-Type:</b> <code>{html.escape(str(headers.get('Content-Type', 'none')))}</code></div>
          {f'<div class="blk"><b>Request Body:</b><pre>{html.escape(req_body)}</pre></div>' if req_body else ''}
          <div class="blk"><b>Actual Response Body:</b><pre>{html.escape(resp_body)}</pre></div>
          <div class="err">{'<br/>'.join(html.escape(f) for f in fails)}</div>
        </div>""")

    html_doc = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"/><style>
  body {{ font-family: "Segoe UI", Arial, sans-serif; background: #0d1117; color: #e6edf3; margin: 0; padding: 18px; width: 960px; }}
  .top {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #f85149; padding-bottom: 10px; margin-bottom: 14px; }}
  .top h1 {{ font-size: 16px; margin: 0; color: #ff7b72; }}
  .top .sub {{ font-size: 12px; color: #8b949e; }}
  .card {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 12px 14px; margin-bottom: 12px; }}
  .card-hdr {{ display: flex; align-items: center; gap: 10px; margin-bottom: 8px; flex-wrap: wrap; }}
  .badge.fail {{ background: #da3633; color: #fff; font-weight: 700; font-size: 11px; padding: 2px 8px; border-radius: 4px; }}
  .tc-name {{ font-weight: 600; font-size: 13px; color: #f0f6fc; }}
  .status {{ margin-left: auto; font-family: Consolas, monospace; font-size: 12px; color: #ffa657; }}
  .meta {{ font-size: 12px; color: #8b949e; margin-bottom: 8px; }}
  code {{ background: #21262d; padding: 1px 5px; border-radius: 3px; color: #79c0ff; font-family: Consolas, monospace; }}
  .blk b {{ font-size: 12px; color: #c9d1d9; }}
  pre {{ background: #0d1117; border: 1px solid #30363d; border-radius: 5px; padding: 8px; font-size: 11.5px; font-family: Consolas, monospace; color: #a5d6ff; margin: 4px 0 8px; white-space: pre-wrap; word-break: break-all; }}
  .err {{ background: rgba(248,81,73,0.14); border-left: 3px solid #f85149; padding: 7px 10px; font-family: Consolas, monospace; font-size: 12px; color: #ff7b72; border-radius: 3px; }}
</style></head>
<body>
  <div class="top">
    <h1>{html.escape(bug_id)}: {html.escape(title)}</h1>
    <div class="sub">Newman Execution Evidence | Host: localhost:3000 | Student: 23120279</div>
  </div>
  {''.join(cards)}
</body></html>"""

    out_png = OUT_DIR / f"{key}_evidence.png"
    height = 300 + 280 * len(tcs)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(html_doc)
        tmp_path = Path(tmp.name)
    try:
        subprocess.run(
            [
                str(BROWSER),
                "--headless",
                "--disable-gpu",
                "--hide-scrollbars",
                f"--window-size=1020,{height}",
                f"--screenshot={out_png.resolve()}",
                tmp_path.resolve().as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    finally:
        tmp_path.unlink(missing_ok=True)
    assert out_png.exists() and out_png.stat().st_size > 2048
    return out_png


def main():
    by_tc = load_executions()
    for key, (bug_id, title, tcs) in BUG_TO_TCS.items():
        p = render_bug_png(key, bug_id, title, tcs, by_tc)
        print(f"OK: {p.name} ({p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
