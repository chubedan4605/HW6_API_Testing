"""Build CI/CD Newman regression collection for GitHub Actions 2-commit demonstration.

Usage:
  Commit 1 (ALL PASS):       python hw06/scripts/build_ci_collection.py
  Commit 2 (FAIL 1 TC):      python hw06/scripts/build_ci_collection.py --include-failing-bug
"""

import argparse
import json
from pathlib import Path

from build_postman_collection import (
    COLLECTION_PREREQUEST,
    STUDENT_ID,
    create_order_req,
    make_req,
    register_user_req,
    t_has_error,
    t_json_ct,
    t_not_500,
    t_status,
    t_status_in,
)

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "postman" / "EShop_CI_Regression.postman_collection.json"


def build_ci_collection(include_failing_bug: bool = False):
    items = [
        # Setup
        make_req(
            "[CI-SETUP] Login Admin & init run_id",
            "POST",
            "/api/login",
            body={"email": "admin@eshop.com", "password": "Admin123!"},
            prereq=['pm.collectionVariables.set("run_id", String(Date.now()));'],
            tests=[
                t_status(200),
                'const d = pm.response.json(); pm.collectionVariables.set("admin_token", d.token);',
            ],
        ),
        make_req(
            "[CI-SETUP] Login User",
            "POST",
            "/api/login",
            body={"email": "test@eshop.com", "password": "Test1234!"},
            tests=[
                t_status(200),
                'const d = pm.response.json(); pm.collectionVariables.set("user_token", d.token); pm.collectionVariables.set("user_id", d.user.id);',
            ],
        ),
        # API 1 passing regression checks
        make_req(
            "[CI-LOGIN-01] Valid user login returns 200 and JWT",
            "POST",
            "/api/login",
            body={"email": "test@eshop.com", "password": "Test1234!"},
            tests=[
                t_status(200),
                t_json_ct(),
                'pm.test("JWT has 3 parts and matches user", () => { const d = pm.response.json(); pm.expect(d.token.split(".")).to.have.lengthOf(3); pm.expect(d.user.role).to.eql("user"); });',
            ],
        ),
        make_req(
            "[CI-LOGIN-02] SQL Injection in email rejected (401)",
            "POST",
            "/api/login",
            body={"email": "' OR '1'='1' --", "password": "any"},
            tests=[t_status(401), t_not_500()],
        ),
        make_req(
            "[CI-LOGIN-03] Tampered JWT rejected on /api/users/me (403)",
            "GET",
            "/api/users/me",
            auth_var="ci_tampered_tok",
            prereq=['pm.collectionVariables.set("ci_tampered_tok", (pm.collectionVariables.get("user_token") || "").slice(0, -4) + "AAAA");'],
            tests=[t_status(403)],
        ),
        make_req(
            "[CI-LOGIN-04] JWT alg=none forgery rejected on Admin API",
            "GET",
            "/api/admin/users",
            raw_auth="Bearer eyJhbGciOiJub25lIiwidHlwIjoiSldUIn0.eyJpZCI6MSwicm9sZSI6ImFkbWluIn0.",
            content_type="",
            tests=[t_status_in([401, 403])],
        ),
        # API 2 passing regression checks
        make_req(
            "[CI-COUPON-01] Valid fixed coupon BIGBUY above min (600,000 -> 550,000)",
            "POST",
            "/api/apply-coupon",
            auth_var="user_token",
            raw_body='{"code":"BIGBUY","total_amount":600000,"user_id":{{user_id}}}',
            tests=[
                t_status(200),
                t_json_ct(),
                'pm.test("BIGBUY discount=50000, final=550000", () => { const d = pm.response.json(); pm.expect(d.discount_amount).to.eql(50000); pm.expect(d.final_amount).to.eql(550000); });',
            ],
        ),
        make_req(
            "[CI-COUPON-02] Below min order amount rejected (400)",
            "POST",
            "/api/apply-coupon",
            auth_var="user_token",
            raw_body='{"code":"BIGBUY","total_amount":499999,"user_id":{{user_id}}}',
            tests=[t_status(400), t_has_error()],
        ),
        make_req(
            "[CI-COUPON-03] Expired coupon EXPIRED rejected (400)",
            "POST",
            "/api/apply-coupon",
            auth_var="user_token",
            raw_body='{"code":"EXPIRED","total_amount":200000,"user_id":{{user_id}}}',
            tests=[t_status(400), t_has_error()],
        ),
        make_req(
            "[CI-COUPON-04] Non-existent coupon rejected (404)",
            "POST",
            "/api/apply-coupon",
            auth_var="user_token",
            raw_body='{"code":"NOTEXIST99","total_amount":500000,"user_id":{{user_id}}}',
            tests=[t_status(404), t_has_error()],
        ),
        # API 3 passing regression checks (full valid lifecycle + invalid transitions)
        create_order_req("CI order for valid lifecycle", "ci_ord_life"),
        make_req("[CI-ORDER-01] pending -> confirmed (200)", "PUT", "/api/admin/orders/{{ci_ord_life}}/status", auth_var="admin_token", body={"status": "confirmed"}, tests=[t_status(200)]),
        make_req("[CI-ORDER-02] Invalid backward confirmed -> pending (400)", "PUT", "/api/admin/orders/{{ci_ord_life}}/status", auth_var="admin_token", body={"status": "pending"}, tests=[t_status(400), t_has_error()]),
        make_req("[CI-ORDER-03] confirmed -> shipping (200)", "PUT", "/api/admin/orders/{{ci_ord_life}}/status", auth_var="admin_token", body={"status": "shipping"}, tests=[t_status(200)]),
        make_req("[CI-ORDER-04] shipping -> delivered (200)", "PUT", "/api/admin/orders/{{ci_ord_life}}/status", auth_var="admin_token", body={"status": "delivered"}, tests=[t_status(200)]),
        make_req("[CI-ORDER-05] Final state delivered -> canceled rejected (400)", "PUT", "/api/admin/orders/{{ci_ord_life}}/status", auth_var="admin_token", body={"status": "canceled"}, tests=[t_status(400), t_has_error()]),
        make_req("[CI-ORDER-06] Missing JWT rejected (401)", "PUT", "/api/admin/orders/{{ci_ord_life}}/status", body={"status": "pending"}, tests=[t_status(401), t_has_error()]),
        create_order_req("CI order for cancel check", "ci_ord_cancel"),
        make_req("[CI-ORDER-07] pending -> canceled (200)", "PUT", "/api/admin/orders/{{ci_ord_cancel}}/status", auth_var="admin_token", body={"status": "canceled"}, tests=[t_status(200)]),
        make_req("[CI-ORDER-08] Final state canceled -> confirmed rejected (400)", "PUT", "/api/admin/orders/{{ci_ord_cancel}}/status", auth_var="admin_token", body={"status": "confirmed"}, tests=[t_status(400), t_has_error()]),
    ]

    if include_failing_bug:
        # Commit 2: Enable exactly 1 real bug-catching test case (BUG-12 / ORDER-EXT-01)
        items.append(
            make_req(
                "[ORDER-EXT-01] Cross-Final-State: canceled -> delivered MUST be rejected (400, BUG-12)",
                "PUT",
                "/api/admin/orders/{{ci_ord_cancel}}/status",
                auth_var="admin_token",
                body={"status": "delivered"},
                tests=[t_status(400, "Per FR-10, canceled is a FINAL state; canceled -> delivered MUST return 400")],
            )
        )

    return {
        "info": {
            "name": f"EShop_HW06_{STUDENT_ID}_CI_Regression",
            "description": (
                "CI/CD Newman regression suite for GitHub Actions. "
                "Mode: " + ("FAILING-BUG-DEMO (enables BUG-12 / ORDER-EXT-01)" if include_failing_bug else "ALL-PASSING-BASELINE")
            ),
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "event": [
            {"listen": "prerequest", "script": {"type": "text/javascript", "exec": COLLECTION_PREREQUEST}},
        ],
        "variable": [
            {"key": "baseUrl", "value": "http://127.0.0.1:3000"},
            {"key": "student_id", "value": STUDENT_ID},
            {"key": "run_id", "value": ""},
        ],
        "item": items,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--include-failing-bug", action="store_true", help="Include ORDER-EXT-01 (BUG-12) so CI fails exactly 1 test case")
    args = parser.parse_args()

    col = build_ci_collection(include_failing_bug=args.include_failing_bug)
    OUT_PATH.write_text(json.dumps(col, indent=2, ensure_ascii=False), encoding="utf-8")
    mode = "1-FAIL DEMO (BUG-12 enabled)" if args.include_failing_bug else "ALL-PASSING BASELINE"
    print(f"OK: Generated {OUT_PATH.name} ({len(col['item'])} requests) [{mode}]")


if __name__ == "__main__":
    main()
