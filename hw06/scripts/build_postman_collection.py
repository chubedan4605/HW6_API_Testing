"""Build Postman v2.1 collections, environments, and data-driven CSV for HW06 (23120279)."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POSTMAN_DIR = ROOT / "postman"
DATA_DIR = POSTMAN_DIR / "data"
POSTMAN_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

STUDENT_ID = "23120279"

COLLECTION_PREREQUEST = [
    f'const studentId = pm.environment.get("student_id") || pm.collectionVariables.get("student_id") || "{STUDENT_ID}";',
    'pm.request.headers.upsert({ key: "X-Student-Id", value: studentId });',
    'console.log(`[HW06] ${pm.info.requestName} | ${pm.request.method} ${pm.request.url.toString()} | X-Student-Id: ${studentId}`);',
]


def make_req(
    name: str,
    method: str,
    path: str,
    body=None,
    auth_var: str | None = None,
    raw_auth: str | None = None,
    content_type: str = "application/json",
    raw_body: str | None = None,
    prereq: list[str] | None = None,
    tests: list[str] | None = None,
):
    headers = []
    if content_type:
        headers.append({"key": "Content-Type", "value": content_type})
    if raw_auth is not None:
        headers.append({"key": "Authorization", "value": raw_auth})
    elif auth_var:
        headers.append({"key": "Authorization", "value": f"Bearer {{{{{auth_var}}}}}"})

    # Parse path + query string cleanly for Postman v2.1 URL object
    if "?" in path:
        route, qs = path.split("?", 1)
        query_items = []
        for pair in qs.split("&"):
            k, v = pair.split("=", 1) if "=" in pair else (pair, "")
            query_items.append({"key": k, "value": v})
    else:
        route, query_items = path, []

    url_obj = {
        "raw": f"{{{{baseUrl}}}}{path}",
        "host": ["{{baseUrl}}"],
        "path": [seg for seg in route.strip("/").split("/") if seg],
    }
    if query_items:
        url_obj["query"] = query_items

    req_obj = {
        "method": method,
        "header": headers,
        "url": url_obj,
    }

    if raw_body is not None:
        lang = "json" if content_type == "application/json" else "text"
        req_obj["body"] = {
            "mode": "raw",
            "raw": raw_body,
            "options": {"raw": {"language": lang}},
        }
    elif body is not None:
        req_obj["body"] = {
            "mode": "raw",
            "raw": json.dumps(body, ensure_ascii=False),
            "options": {"raw": {"language": "json"}},
        }

    events = []
    if prereq:
        events.append({"listen": "prerequest", "script": {"type": "text/javascript", "exec": prereq}})
    if tests:
        events.append({"listen": "test", "script": {"type": "text/javascript", "exec": tests}})

    item = {"name": name, "request": req_obj}
    if events:
        item["event"] = events
    return item


def t_status(code: int, label: str = ""):
    desc = label or f"Status code is {code}"
    return f'pm.test("{desc}", () => pm.response.to.have.status({code}));'


def t_status_in(codes: list[int], label: str = ""):
    desc = label or f"Status code is in {codes}"
    return f'pm.test("{desc}", () => pm.expect({json.dumps(codes)}).to.include(pm.response.code));'


def t_not_500():
    return 'pm.test("Server does not crash (status != 500)", () => pm.expect(pm.response.code).to.not.eql(500));'


def t_json_ct():
    return 'pm.test("Content-Type is application/json", () => pm.expect(pm.response.headers.get("Content-Type") || "").to.include("application/json"));'


def t_has_error():
    return 'pm.test("Response JSON has non-empty error string", () => { const d = pm.response.json(); pm.expect(d.error).to.be.a("string").and.not.empty; });'


def register_user_req(setup_name: str, email_var: str, prefix: str, pwd: str = "Test1234!"):
    return make_req(
        f"[SETUP] {setup_name}",
        "POST",
        "/api/register",
        body={"name": f"User {prefix}", "email": f"{prefix}_{{{{run_id}}}}@eshop.com", "password": pwd},
        prereq=[f'pm.collectionVariables.set("{email_var}", "{prefix}_" + pm.collectionVariables.get("run_id") + "@eshop.com");'],
        tests=[
            t_status(200, "Setup user registered"),
            f'pm.collectionVariables.set("{email_var}_id", pm.response.json().id);',
        ],
    )


def create_order_req(setup_name: str, id_var: str, auth_var: str = "user_token", amount: int = 300000):
    return make_req(
        f"[SETUP] {setup_name}",
        "POST",
        "/api/checkout",
        auth_var=auth_var,
        body={"total_amount": amount, "shipping_address": "123 Le Loi, Q1, TP.HCM"},
        tests=[
            t_status(200, "Setup order created"),
            f'pm.collectionVariables.set("{id_var}", pm.response.json().orderId);',
        ],
    )


def set_order_status_setup(setup_name: str, id_var: str, status_val: str):
    return make_req(
        f"[SETUP] {setup_name}",
        "PUT",
        f"/api/admin/orders/{{{{{id_var}}}}}/status",
        auth_var="admin_token",
        body={"status": status_val},
        tests=[t_status(200, f"Setup order moved to {status_val}")],
    )


def build_main_collection():
    # ============================================================
    # 00_Setup
    # ============================================================
    setup_folder = {
        "name": "00_Setup",
        "item": [
            make_req(
                "[SETUP] Initialize run_id and login Admin",
                "POST",
                "/api/login",
                body={"email": "admin@eshop.com", "password": "Admin123!"},
                prereq=['pm.collectionVariables.set("run_id", String(Date.now()));'],
                tests=[
                    t_status(200, "Admin login succeeds"),
                    'const d = pm.response.json(); pm.collectionVariables.set("admin_token", d.token); pm.collectionVariables.set("admin_id", d.user.id);',
                ],
            ),
            make_req(
                "[SETUP] Login default User (test@eshop.com)",
                "POST",
                "/api/login",
                body={"email": "test@eshop.com", "password": "Test1234!"},
                tests=[
                    t_status(200, "Default user login succeeds"),
                    'const d = pm.response.json(); pm.collectionVariables.set("user_token", d.token); pm.collectionVariables.set("user_id", d.user.id);',
                ],
            ),
        ],
    }

    # ============================================================
    # 01_API1_Login_FR02 (39 AI + 6 Extend = 45 TC)
    # ============================================================
    api1_dp = {
        "name": "1.1_Domain_Partitions",
        "item": [
            make_req(
                "[LOGIN-DP-01] Valid user login",
                "POST",
                "/api/login",
                body={"email": "test@eshop.com", "password": "Test1234!"},
                tests=[
                    t_status(200),
                    'pm.test("Returns JWT token and user role=user", () => { const d = pm.response.json(); pm.expect(d.token).to.be.a("string").and.not.empty; pm.expect(d.user.email).to.eql("test@eshop.com"); pm.expect(d.user.role).to.eql("user"); });',
                ],
            ),
            make_req(
                "[LOGIN-DP-02] Valid admin login",
                "POST",
                "/api/login",
                body={"email": "admin@eshop.com", "password": "Admin123!"},
                tests=[
                    t_status(200),
                    'pm.test("Returns JWT token and user role=admin", () => { const d = pm.response.json(); pm.expect(d.token).to.be.a("string").and.not.empty; pm.expect(d.user.role).to.eql("admin"); });',
                ],
            ),
            register_user_req("Create isolated user for DP-03", "u_dp03", "dp03"),
            make_req(
                "[LOGIN-DP-03] Existing email with wrong password",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_dp03}}","password":"WrongPassword1!"}',
                tests=[t_status(401), t_has_error()],
            ),
            make_req(
                "[LOGIN-DP-04] Non-existent valid email",
                "POST",
                "/api/login",
                body={"email": "unknown@eshop.com", "password": "Test1234!"},
                tests=[t_status(401), t_has_error()],
            ),
            make_req(
                "[LOGIN-DP-05] Invalid email format (missing @/domain)",
                "POST",
                "/api/login",
                body={"email": "invalid-email", "password": "Test1234!"},
                tests=[t_status(400, "Expect 400 Bad Request for invalid email format"), t_not_500()],
            ),
            make_req(
                "[LOGIN-DP-06] Empty email string",
                "POST",
                "/api/login",
                body={"email": "", "password": "Test1234!"},
                tests=[t_status(400, "Expect 400 Bad Request for empty email"), t_not_500()],
            ),
            register_user_req("Create isolated user for DP-07", "u_dp07", "dp07"),
            make_req(
                "[LOGIN-DP-07] Empty password string",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_dp07}}","password":""}',
                tests=[t_status(400, "Expect 400 Bad Request for empty password"), t_not_500()],
            ),
            make_req(
                "[LOGIN-DP-08] Missing email field",
                "POST",
                "/api/login",
                body={"password": "Test1234!"},
                tests=[t_status(400, "Expect 400 Bad Request for missing email"), t_not_500()],
            ),
            register_user_req("Create isolated user for DP-09", "u_dp09", "dp09"),
            make_req(
                "[LOGIN-DP-09] Missing password field",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_dp09}}"}',
                tests=[t_status(400, "Expect 400 Bad Request for missing password"), t_not_500()],
            ),
            make_req(
                "[LOGIN-DP-10] Empty JSON body",
                "POST",
                "/api/login",
                body={},
                tests=[t_status(400, "Expect 400 Bad Request for empty body"), t_not_500()],
            ),
            make_req(
                "[LOGIN-DP-11] Null email and password",
                "POST",
                "/api/login",
                body={"email": None, "password": None},
                tests=[t_status(400, "Expect 400 Bad Request for null values"), t_not_500()],
            ),
            make_req(
                "[LOGIN-DP-12] Wrong data types (number email, boolean password)",
                "POST",
                "/api/login",
                body={"email": 12345, "password": True},
                tests=[t_status(400, "Expect 400 Bad Request for wrong types"), t_not_500()],
            ),
            make_req(
                "[LOGIN-DP-13] Email with leading/trailing whitespace",
                "POST",
                "/api/login",
                body={"email": "  test@eshop.com  ", "password": "Test1234!"},
                tests=[t_status_in([400, 401], "Reject email with leading/trailing spaces")],
            ),
            make_req(
                "[LOGIN-DP-14] Uppercase email consistency (Audited)",
                "POST",
                "/api/login",
                body={"email": "TEST@ESHOP.COM", "password": "Test1234!"},
                tests=[t_status(401, "Audited: spec does not guarantee case-insensitive email; rejected cleanly"), t_not_500()],
            ),
            make_req(
                "[LOGIN-DP-15] Very long email and password (300 chars)",
                "POST",
                "/api/login",
                raw_body='{"email":"{{long_email}}","password":"{{long_pass}}"}',
                prereq=[
                    'pm.collectionVariables.set("long_email", "a".repeat(285) + "@eshop.com");',
                    'pm.collectionVariables.set("long_pass", "P".repeat(300));',
                ],
                tests=[t_status_in([400, 401]), t_not_500()],
            ),
        ],
    }

    api1_st = {
        "name": "1.2_State_Transitions",
        "item": [
            register_user_req("Create isolated user st1 for ST-01..03", "u_st1", "st1"),
            make_req(
                "[LOGIN-ST-01] 1st failed attempt (0 -> 1, not locked)",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_st1}}","password":"Wrong1!"}',
                tests=[t_status(401)],
            ),
            make_req(
                "[LOGIN-ST-02] 2nd failed attempt (1 -> 2, not locked)",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_st1}}","password":"Wrong2!"}',
                tests=[t_status(401)],
            ),
            make_req(
                "[LOGIN-ST-03] Valid login after 2 failures must succeed and reset counter",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_st1}}","password":"Test1234!"}',
                tests=[t_status(200, "Per FR-02, 2 failures must NOT lock account (catches +2 increment bug)")],
            ),
            register_user_req("Create isolated user st2 for ST-04..09", "u_st2", "st2"),
            make_req(
                "[SETUP] st2 wrong attempt #1",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_st2}}","password":"Wrong1!"}',
                tests=[t_status(401)],
            ),
            make_req(
                "[SETUP] st2 wrong attempt #2",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_st2}}","password":"Wrong2!"}',
                tests=[t_status(401)],
            ),
            make_req(
                "[LOGIN-ST-04] 3rd consecutive wrong attempt triggers 30s lock",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_st2}}","password":"Wrong3!"}',
                tests=[t_status(401, "3rd failure returns 401 and locks account (fails if already locked 403 after 2nd)")],
            ),
            make_req(
                "[LOGIN-ST-05] Valid password rejected (403) while account is locked",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_st2}}","password":"Test1234!"}',
                tests=[t_status(403), t_has_error()],
            ),
            make_req(
                "[LOGIN-ST-06] Wrong password still returns 403 while account is locked",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_st2}}","password":"Wrong4!"}',
                tests=[t_status(403), t_has_error()],
            ),
            make_req(
                "[LOGIN-ST-09] Lockout on Account A does not affect Account B",
                "POST",
                "/api/login",
                body={"email": "admin@eshop.com", "password": "Admin123!"},
                tests=[t_status(200, "Account B logs in unaffected while Account A is locked")],
            ),
            make_req(
                "[LOGIN-ST-07] Valid login succeeds after 30s lockout expires (waits 31s)",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_st2}}","password":"Test1234!"}',
                prereq=['console.log("[HW06] Waiting 31 seconds to verify FR-02 30s lockout expiry..."); setTimeout(() => {}, 31000);'],
                tests=[t_status(200, "Per FR-02, account must unlock after 30s (catches 180s lockout bug)")],
            ),
            make_req(
                "[LOGIN-ST-08] Post-expiry wrong attempt check (Audited)",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_st2}}","password":"WrongAfterUnlock!"}',
                tests=[t_status(401, "After 30s unlock window, wrong password should return 401 not 403")],
            ),
        ],
    }

    api1_sec = {
        "name": "1.3_Security",
        "item": [
            make_req(
                "[LOGIN-SEC-01] SQL Injection in email (SEC-05)",
                "POST",
                "/api/login",
                body={"email": "' OR '1'='1' --", "password": "any"},
                tests=[t_status(401), t_not_500()],
            ),
            register_user_req("Create isolated user for SEC-02", "u_sec02", "sec02"),
            make_req(
                "[LOGIN-SEC-02] SQL Injection in password (SEC-05)",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_sec02}}","password":"\' OR \'1\'=\'1"}',
                tests=[t_status(401), t_not_500()],
            ),
            make_req(
                "[LOGIN-SEC-03] Response must NOT expose plaintext password or reset_token (SEC-01)",
                "POST",
                "/api/login",
                body={"email": "test@eshop.com", "password": "Test1234!"},
                tests=[
                    t_status(200),
                    'pm.test("User object must NOT contain password field (SEC-01)", () => pm.expect(pm.response.json().user).to.not.have.property("password"));',
                    'pm.test("User object must NOT contain reset_token", () => pm.expect(pm.response.json().user).to.not.have.property("reset_token"));',
                ],
            ),
            make_req(
                "[SETUP] SEC-04 Part A: Non-existent email error capture",
                "POST",
                "/api/login",
                body={"email": "nonexistent_enum@eshop.com", "password": "Test1234!"},
                tests=[
                    t_status(401),
                    'pm.collectionVariables.set("sec04_err_a", pm.response.json().error);',
                ],
            ),
            register_user_req("Create isolated user for SEC-04", "u_sec04", "sec04"),
            make_req(
                "[LOGIN-SEC-04] Generic error message prevents User Enumeration",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_sec04}}","password":"WrongPassword!"}',
                tests=[
                    t_status(401),
                    'pm.test("Error message identical to non-existent email", () => pm.expect(pm.response.json().error).to.eql(pm.collectionVariables.get("sec04_err_a")));',
                ],
            ),
            make_req(
                "[LOGIN-SEC-05] Tampered JWT signature rejected on protected endpoint (SEC-02)",
                "GET",
                "/api/users/me",
                auth_var="tampered_user_token",
                prereq=[
                    'const tok = pm.collectionVariables.get("user_token") || "";',
                    'const tampered = tok.slice(0, -4) + "AAAA";',
                    'pm.collectionVariables.set("tampered_user_token", tampered);',
                ],
                tests=[t_status(403, "Tampered JWT must be rejected with 403")],
            ),
            make_req(
                "[LOGIN-SEC-06] Extra role=admin field ignored during login",
                "POST",
                "/api/login",
                body={"email": "test@eshop.com", "password": "Test1234!", "role": "admin"},
                tests=[
                    t_status(200),
                    'pm.test("User role remains user (no escalation)", () => pm.expect(pm.response.json().user.role).to.eql("user"));',
                ],
            ),
            make_req(
                "[LOGIN-SEC-07] Reject GET /api/login method tampering",
                "GET",
                "/api/login?email=test@eshop.com&password=Test1234!",
                content_type="",
                tests=[t_status_in([404, 405])],
            ),
            make_req(
                "[LOGIN-SEC-08] Reject text/plain Content-Type without 500 crash",
                "POST",
                "/api/login",
                content_type="text/plain",
                raw_body="email=test@eshop.com&password=Test1234!",
                tests=[t_status_in([400, 415]), t_not_500()],
            ),
            make_req(
                "[LOGIN-SEC-09] Malformed JSON returns 400 JSON error without HTML stack trace",
                "POST",
                "/api/login",
                content_type="application/json",
                raw_body='{"email":"test@eshop.com","password":',
                tests=[
                    t_status(400),
                    t_json_ct(),
                    'pm.test("Response does not leak HTML stack trace", () => pm.expect(pm.response.text()).to.not.include("<html"));',
                ],
            ),
        ],
    }

    api1_sch = {
        "name": "1.4_Schema_Validation",
        "item": [
            make_req(
                "[LOGIN-SCH-01] 200 OK headers and top-level JSON schema",
                "POST",
                "/api/login",
                body={"email": "test@eshop.com", "password": "Test1234!"},
                tests=[
                    t_status(200),
                    t_json_ct(),
                    'pm.test("Matches top-level 200 schema", () => { pm.response.to.have.jsonSchema({ type: "object", required: ["message", "token", "user"], properties: { message: { type: "string", minLength: 1 }, token: { type: "string", minLength: 10 }, user: { type: "object" } } }); });',
                ],
            ),
            make_req(
                "[LOGIN-SCH-02] Nested user object field types",
                "POST",
                "/api/login",
                body={"email": "test@eshop.com", "password": "Test1234!"},
                tests=[
                    t_status(200),
                    'pm.test("User nested fields match schema types", () => { const u = pm.response.json().user; pm.expect(u.id).to.be.a("number").and.above(0); pm.expect(u.name).to.be.a("string"); pm.expect(u.email).to.eql("test@eshop.com"); pm.expect(["user", "admin"]).to.include(u.role); });',
                ],
            ),
            make_req(
                "[LOGIN-SCH-03] Forbidden sensitive/internal fields absent from user object",
                "POST",
                "/api/login",
                body={"email": "test@eshop.com", "password": "Test1234!"},
                tests=[
                    t_status(200),
                    'pm.test("No password, reset_token, login_attempts, locked_until in response", () => { const u = pm.response.json().user; ["password", "reset_token", "login_attempts", "locked_until"].forEach(k => pm.expect(u).to.not.have.property(k)); });',
                ],
            ),
            make_req(
                "[LOGIN-SCH-04] JWT 3-part structure and decoded id/role claims",
                "POST",
                "/api/login",
                body={"email": "test@eshop.com", "password": "Test1234!"},
                tests=[
                    t_status(200),
                    'pm.test("JWT has 3 Base64URL parts and valid header/payload claims", () => { const d = pm.response.json(); const parts = d.token.split("."); pm.expect(parts).to.have.lengthOf(3); const b64 = s => { let p = s.replace(/-/g,"+").replace(/_/g,"/"); while (p.length % 4) p += "="; return typeof atob === "function" ? atob(p) : Buffer.from(p, "base64").toString("utf8"); }; const hdr = JSON.parse(b64(parts[0])); const pay = JSON.parse(b64(parts[1])); pm.expect(hdr.typ).to.eql("JWT"); pm.expect(pay.id).to.eql(d.user.id); pm.expect(pay.role).to.eql(d.user.role); });',
                ],
            ),
            register_user_req("Create isolated user for SCH-05", "u_sch05", "sch05"),
            make_req(
                "[LOGIN-SCH-05] 401 Unauthorized error schema",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_sch05}}","password":"WrongPassword!"}',
                tests=[
                    t_status(401),
                    t_json_ct(),
                    'pm.test("401 schema has error only, no token/user/stack", () => { const d = pm.response.json(); pm.expect(d.error).to.be.a("string").and.not.empty; pm.expect(d).to.not.have.property("token"); pm.expect(d).to.not.have.property("user"); pm.expect(d).to.not.have.property("stack"); });',
                ],
            ),
            register_user_req("Create isolated user for SCH-06 locked schema", "u_sch06", "sch06"),
            make_req("[SETUP] SCH-06 wrong attempt #1", "POST", "/api/login", raw_body='{"email":"{{u_sch06}}","password":"Bad1!"}', tests=[t_status(401)]),
            make_req("[SETUP] SCH-06 wrong attempt #2", "POST", "/api/login", raw_body='{"email":"{{u_sch06}}","password":"Bad2!"}', tests=[t_status(401)]),
            make_req("[SETUP] SCH-06 wrong attempt #3", "POST", "/api/login", raw_body='{"email":"{{u_sch06}}","password":"Bad3!"}', tests=[t_status_in([401, 403])]),
            make_req(
                "[LOGIN-SCH-06] 403 Forbidden locked account error schema",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_sch06}}","password":"Test1234!"}',
                tests=[
                    t_status(403),
                    t_json_ct(),
                    'pm.test("403 schema has error only, no token/user/stack", () => { const d = pm.response.json(); pm.expect(d.error).to.be.a("string").and.not.empty; pm.expect(d).to.not.have.property("token"); pm.expect(d).to.not.have.property("user"); pm.expect(d).to.not.have.property("stack"); });',
                ],
            ),
        ],
    }

    api1_ext = {
        "name": "1.5_Extended_Manual",
        "item": [
            register_user_req("Create isolated user for EXT-01", "u_ext01", "ext01"),
            make_req("[SETUP] EXT-01 wrong attempt #1", "POST", "/api/login", raw_body='{"email":"{{u_ext01}}","password":"Bad1!"}', tests=[t_status(401)]),
            make_req("[SETUP] EXT-01 wrong attempt #2", "POST", "/api/login", raw_body='{"email":"{{u_ext01}}","password":"Bad2!"}', tests=[t_status(401)]),
            make_req(
                "[LOGIN-EXT-01] Exact +1 increment check: valid login immediately after 2 failures",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_ext01}}","password":"Test1234!"}',
                tests=[t_status(200, "Must succeed after only 2 failures (detects +2 step bug)")],
            ),
            make_req(
                "[LOGIN-EXT-02] Exact 30s lockout duration boundary check (t >= 31s on st2)",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_st2}}","password":"Test1234!"}',
                tests=[t_status(200, "Account locked >31s ago must be unlocked per FR-02 30s rule (detects 180s bug)")],
            ),
            register_user_req("Create isolated user for EXT-03", "u_ext03", "ext03"),
            make_req("[SETUP] EXT-03 cycle1 fail #1", "POST", "/api/login", raw_body='{"email":"{{u_ext03}}","password":"Bad1!"}', tests=[t_status(401)]),
            make_req("[SETUP] EXT-03 cycle1 fail #2", "POST", "/api/login", raw_body='{"email":"{{u_ext03}}","password":"Bad2!"}', tests=[t_status(401)]),
            make_req(
                "[LOGIN-EXT-03] Multi-switch reset (Fail->Fail->Success->Fail->Fail->Success)",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_ext03}}","password":"Test1234!"}',
                tests=[t_status(200, "Mid-cycle valid login must succeed to reset counter (blocked early by +2 bug)")],
            ),
            make_req(
                "[LOGIN-EXT-04] JWT payload must include exp (expiration claim)",
                "POST",
                "/api/login",
                body={"email": "test@eshop.com", "password": "Test1234!"},
                tests=[
                    t_status(200),
                    'pm.test("JWT payload contains exp > iat (tokens must expire)", () => { const parts = pm.response.json().token.split("."); const b64 = s => { let p = s.replace(/-/g,"+").replace(/_/g,"/"); while (p.length % 4) p += "="; return typeof atob === "function" ? atob(p) : Buffer.from(p, "base64").toString("utf8"); }; const pay = JSON.parse(b64(parts[1])); pm.expect(pay.exp).to.be.a("number"); pm.expect(pay.exp).to.be.above(pay.iat || 0); });',
                ],
            ),
            make_req(
                "[LOGIN-EXT-05] JWT alg=none forgery attack rejected on Admin endpoint",
                "GET",
                "/api/admin/users",
                raw_auth="Bearer eyJhbGciOiJub25lIiwidHlwIjoiSldUIn0.eyJpZCI6MSwicm9sZSI6ImFkbWluIn0.",
                content_type="",
                tests=[t_status_in([401, 403], "Server must reject unsigned alg:none JWT")],
            ),
            make_req(
                "[LOGIN-EXT-06a] Password case-sensitivity check (lowercase admin password rejected)",
                "POST",
                "/api/login",
                body={"email": "admin@eshop.com", "password": "admin123!"},
                tests=[t_status(401, "Password must be case-sensitive")],
            ),
            make_req(
                "[LOGIN-EXT-06b] Admin login response must NOT expose plaintext password (SEC-01)",
                "POST",
                "/api/login",
                body={"email": "admin@eshop.com", "password": "Admin123!"},
                tests=[
                    t_status(200),
                    'pm.test("Admin login must NOT return plaintext password", () => pm.expect(pm.response.json().user).to.not.have.property("password"));',
                ],
            ),
        ],
    }

    # ============================================================
    # 02_API2_ApplyCoupon_FR09 (38 AI + 6 Extend = 44 TC)
    # ============================================================
    api2_dp = {
        "name": "2.1_Domain_Partitions",
        "item": [
            make_req(
                "[COUPON-DP-01] Valid percent coupon (SAVE10 on 500,000)",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"SAVE10","total_amount":500000,"user_id":{{user_id}}}',
                tests=[
                    t_status(200),
                    'pm.test("SAVE10 10% of 500000 -> discount=50000, final=450000", () => { const d = pm.response.json(); pm.expect(d.discount_amount).to.eql(50000); pm.expect(d.final_amount).to.eql(450000); });',
                ],
            ),
            make_req(
                "[COUPON-DP-02] Valid fixed coupon (BIGBUY on 600,000)",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"BIGBUY","total_amount":600000,"user_id":{{user_id}}}',
                tests=[
                    t_status(200),
                    'pm.test("BIGBUY fixed 50000 on 600000 -> final=550000", () => { const d = pm.response.json(); pm.expect(d.discount_amount).to.eql(50000); pm.expect(d.final_amount).to.eql(550000); });',
                ],
            ),
            make_req(
                "[COUPON-DP-03] BVA below min for SAVE10 (299,999)",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"SAVE10","total_amount":299999,"user_id":{{user_id}}}',
                tests=[t_status(400), t_has_error()],
            ),
            make_req(
                "[COUPON-DP-04] BVA exact min for SAVE10 (300,000, C3 >=)",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"SAVE10","total_amount":300000,"user_id":{{user_id}}}',
                tests=[
                    t_status(200, "Per FR-09 C3 (>=), total_amount == 300000 must succeed (catches > bug)"),
                    'pm.test("Discount is 30000, final is 270000", () => { const d = pm.response.json(); pm.expect(d.discount_amount).to.eql(30000); pm.expect(d.final_amount).to.eql(270000); });',
                ],
            ),
            make_req(
                "[COUPON-DP-05] BVA above min for SAVE10 (300,001)",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"SAVE10","total_amount":300001,"user_id":{{user_id}}}',
                tests=[
                    t_status(200),
                    'pm.test("Discount is ~30000 (10%) and final=270001", () => { const d = pm.response.json(); pm.expect(d.discount_amount).to.be.closeTo(30000, 1); pm.expect(d.final_amount).to.eql(300001 - d.discount_amount); });',
                ],
            ),
            make_req(
                "[COUPON-DP-06] BVA below min for BIGBUY (499,999)",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"BIGBUY","total_amount":499999,"user_id":{{user_id}}}',
                tests=[t_status(400), t_has_error()],
            ),
            make_req(
                "[COUPON-DP-07] BVA exact min for BIGBUY (500,000, C3 >=)",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"BIGBUY","total_amount":500000,"user_id":{{user_id}}}',
                tests=[
                    t_status(200, "Per FR-09 C3 (>=), total_amount == 500000 must succeed (catches > bug)"),
                    'pm.test("Discount=50000, final=450000", () => { const d = pm.response.json(); pm.expect(d.discount_amount).to.eql(50000); pm.expect(d.final_amount).to.eql(450000); });',
                ],
            ),
            make_req(
                "[COUPON-DP-08] BVA above min for BIGBUY (500,001)",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"BIGBUY","total_amount":500001,"user_id":{{user_id}}}',
                tests=[
                    t_status(200),
                    'pm.test("Discount=50000, final=450001", () => { const d = pm.response.json(); pm.expect(d.discount_amount).to.eql(50000); pm.expect(d.final_amount).to.eql(450001); });',
                ],
            ),
            make_req(
                "[COUPON-DP-09] Non-existent coupon code (C1 False)",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"NOTEXIST99","total_amount":500000,"user_id":{{user_id}}}',
                tests=[t_status(404), t_has_error()],
            ),
            make_req(
                "[COUPON-DP-10a] Empty coupon code string",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"","total_amount":500000,"user_id":{{user_id}}}',
                tests=[t_status(400), t_has_error()],
            ),
            make_req(
                "[COUPON-DP-10b] Missing coupon code key",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"total_amount":500000,"user_id":{{user_id}}}',
                tests=[t_status(400), t_has_error()],
            ),
            make_req(
                "[COUPON-DP-11] total_amount equals 0",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"SAVE10","total_amount":0,"user_id":{{user_id}}}',
                tests=[t_status(400), t_has_error()],
            ),
            make_req(
                "[COUPON-DP-12] Negative total_amount (-100,000)",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"SAVE10","total_amount":-100000,"user_id":{{user_id}}}',
                tests=[t_status(400), t_has_error()],
            ),
            make_req(
                "[COUPON-DP-13a] Wrong type total_amount (string 'abc')",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"SAVE10","total_amount":"abc","user_id":{{user_id}}}',
                tests=[t_status(400), t_not_500()],
            ),
            make_req(
                "[COUPON-DP-13b] Missing total_amount key",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"SAVE10","user_id":{{user_id}}}',
                tests=[t_status(400), t_not_500()],
            ),
            make_req(
                "[COUPON-DP-14] Empty JSON body",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                body={},
                tests=[t_status(400), t_has_error()],
            ),
        ],
    }

    api2_st = {
        "name": "2.2_State_Transitions",
        "item": [
            register_user_req("Create User A for coupon lifecycle", "u_cpn_a", "cpna"),
            make_req(
                "[SETUP] Login Coupon User A",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_cpn_a}}","password":"Test1234!"}',
                tests=[
                    t_status(200),
                    'const d = pm.response.json(); pm.collectionVariables.set("cpn_a_token", d.token); pm.collectionVariables.set("cpn_a_id", d.user.id);',
                ],
            ),
            register_user_req("Create User B for coupon isolation", "u_cpn_b", "cpnb"),
            make_req(
                "[SETUP] Login Coupon User B",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_cpn_b}}","password":"Test1234!"}',
                tests=[
                    t_status(200),
                    'const d = pm.response.json(); pm.collectionVariables.set("cpn_b_token", d.token); pm.collectionVariables.set("cpn_b_id", d.user.id);',
                ],
            ),
            make_req(
                "[COUPON-ST-01] SAVE10 first use (usage=0 < max 1)",
                "POST",
                "/api/apply-coupon",
                auth_var="cpn_a_token",
                raw_body='{"code":"SAVE10","total_amount":500000,"user_id":{{cpn_a_id}}}',
                tests=[
                    t_status(200),
                    'pm.collectionVariables.set("save10_id", pm.response.json().coupon_id);',
                    'pm.test("SAVE10 discount=50000, final=450000", () => { const d = pm.response.json(); pm.expect(d.discount_amount).to.eql(50000); pm.expect(d.final_amount).to.eql(450000); });',
                ],
            ),
            make_req(
                "[SETUP] Record SAVE10 usage #1 for User A",
                "POST",
                "/api/coupon-usage",
                auth_var="cpn_a_token",
                raw_body='{"coupon_id":{{save10_id}}}',
                tests=[t_status(200)],
            ),
            make_req(
                "[COUPON-ST-02] SAVE10 rejected after 1st use (usage=1 == max 1)",
                "POST",
                "/api/apply-coupon",
                auth_var="cpn_a_token",
                raw_body='{"code":"SAVE10","total_amount":500000,"user_id":{{cpn_a_id}}}',
                tests=[t_status(400), t_has_error()],
            ),
            make_req(
                "[COUPON-ST-03] VIP100 1st use (usage=0 < max 2)",
                "POST",
                "/api/apply-coupon",
                auth_var="cpn_a_token",
                raw_body='{"code":"VIP100","total_amount":500000,"user_id":{{cpn_a_id}}}',
                tests=[
                    t_status(200),
                    'pm.collectionVariables.set("vip100_id", pm.response.json().coupon_id);',
                    'pm.test("VIP100 discount=100000, final=400000", () => { const d = pm.response.json(); pm.expect(d.discount_amount).to.eql(100000); pm.expect(d.final_amount).to.eql(400000); });',
                ],
            ),
            make_req(
                "[SETUP] Record VIP100 usage #1 for User A",
                "POST",
                "/api/coupon-usage",
                auth_var="cpn_a_token",
                raw_body='{"coupon_id":{{vip100_id}}}',
                tests=[t_status(200)],
            ),
            make_req(
                "[COUPON-ST-04] VIP100 2nd use still valid (usage=1 < max 2)",
                "POST",
                "/api/apply-coupon",
                auth_var="cpn_a_token",
                raw_body='{"code":"VIP100","total_amount":500000,"user_id":{{cpn_a_id}}}',
                tests=[
                    t_status(200),
                    'pm.test("VIP100 2nd use discount=100000", () => pm.expect(pm.response.json().discount_amount).to.eql(100000));',
                ],
            ),
            make_req(
                "[SETUP] Record VIP100 usage #2 for User A",
                "POST",
                "/api/coupon-usage",
                auth_var="cpn_a_token",
                raw_body='{"coupon_id":{{vip100_id}}}',
                tests=[t_status(200)],
            ),
            make_req(
                "[COUPON-ST-05] VIP100 3rd use rejected (usage=2 == max 2)",
                "POST",
                "/api/apply-coupon",
                auth_var="cpn_a_token",
                raw_body='{"code":"VIP100","total_amount":500000,"user_id":{{cpn_a_id}}}',
                tests=[t_status(400), t_has_error()],
            ),
            make_req(
                "[COUPON-ST-06] Per-user isolation: User B can still use SAVE10",
                "POST",
                "/api/apply-coupon",
                auth_var="cpn_b_token",
                raw_body='{"code":"SAVE10","total_amount":500000,"user_id":{{cpn_b_id}}}',
                tests=[
                    t_status(200),
                    'pm.test("User B allowed and discount=50000", () => pm.expect(pm.response.json().discount_amount).to.eql(50000));',
                ],
            ),
            make_req(
                "[COUPON-ST-07] Expired coupon EXPIRED rejected (C2 False)",
                "POST",
                "/api/apply-coupon",
                auth_var="cpn_a_token",
                raw_body='{"code":"EXPIRED","total_amount":200000,"user_id":{{cpn_a_id}}}',
                tests=[t_status(400), t_has_error()],
            ),
            make_req(
                "[SETUP] Admin creates temp coupon for ST-08",
                "POST",
                "/api/admin/coupons",
                auth_var="admin_token",
                raw_body='{"code":"TEMP_{{run_id}}","type":"fixed","discount_value":20000,"min_order_amount":100000,"expired_at":"2099-12-31","max_uses_per_user":1}',
                tests=[
                    t_status(200),
                    'pm.collectionVariables.set("temp_cpn_id", pm.response.json().id);',
                ],
            ),
            make_req(
                "[SETUP] Admin deletes temp coupon for ST-08",
                "DELETE",
                "/api/admin/coupons/{{temp_cpn_id}}",
                auth_var="admin_token",
                tests=[t_status(200)],
            ),
            make_req(
                "[COUPON-ST-08] Deleted/inactive coupon rejected with 404 (C1 False)",
                "POST",
                "/api/apply-coupon",
                auth_var="cpn_a_token",
                raw_body='{"code":"TEMP_{{run_id}}","total_amount":500000,"user_id":{{cpn_a_id}}}',
                tests=[t_status(404), t_has_error()],
            ),
        ],
    }

    api2_sec = {
        "name": "2.3_Security",
        "item": [
            make_req(
                "[COUPON-SEC-01] Missing JWT Token rejected (C4 & SEC-02)",
                "POST",
                "/api/apply-coupon",
                raw_body='{"code":"BIGBUY","total_amount":600000,"user_id":{{user_id}}}',
                tests=[t_status(401, "Per FR-09 C4 & SEC-02, unauthenticated call must return 401")],
            ),
            make_req(
                "[COUPON-SEC-02] Invalid JWT Token rejected (C4 & SEC-02)",
                "POST",
                "/api/apply-coupon",
                raw_auth="Bearer invalid.jwt.token",
                raw_body='{"code":"BIGBUY","total_amount":600000,"user_id":{{user_id}}}',
                tests=[t_status_in([401, 403], "Invalid JWT must be rejected")],
            ),
            make_req(
                "[SETUP] Fetch BIGBUY coupon_id and exhaust it for User A",
                "POST",
                "/api/apply-coupon",
                auth_var="cpn_a_token",
                raw_body='{"code":"BIGBUY","total_amount":600000,"user_id":{{cpn_a_id}}}',
                tests=[
                    t_status(200),
                    'pm.collectionVariables.set("bigbuy_id", pm.response.json().coupon_id);',
                ],
            ),
            make_req(
                "[SETUP] Record BIGBUY usage #1 for User A",
                "POST",
                "/api/coupon-usage",
                auth_var="cpn_a_token",
                raw_body='{"coupon_id":{{bigbuy_id}}}',
                tests=[t_status(200)],
            ),
            make_req(
                "[COUPON-SEC-03] IDOR: Exhausted User A spoofs User B user_id to bypass C5",
                "POST",
                "/api/apply-coupon",
                auth_var="cpn_a_token",
                raw_body='{"code":"BIGBUY","total_amount":600000,"user_id":{{cpn_b_id}}}',
                tests=[t_status_in([400, 403], "Must use JWT user_id (User A exhausted), NOT body user_id (catches IDOR)")],
            ),
            make_req(
                "[COUPON-SEC-04] Exhausted User A omits user_id to bypass C5",
                "POST",
                "/api/apply-coupon",
                auth_var="cpn_a_token",
                raw_body='{"code":"BIGBUY","total_amount":600000}',
                tests=[t_status(400, "Omitting user_id must NOT skip C5 usage limit check")],
            ),
            make_req(
                "[COUPON-SEC-05] SQL Injection in code (SEC-05)",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"\' OR \'1\'=\'1\' --","total_amount":600000,"user_id":{{user_id}}}',
                tests=[t_status(404), t_not_500()],
            ),
            make_req(
                "[COUPON-SEC-06] SQLi/wrong type in user_id on exhausted User A must not bypass C5",
                "POST",
                "/api/apply-coupon",
                auth_var="cpn_a_token",
                raw_body='{"code":"BIGBUY","total_amount":600000,"user_id":"1 OR 1=1"}',
                tests=[t_status(400, "Malicious user_id string must NOT bypass C5 usage check"), t_not_500()],
            ),
            make_req(
                "[COUPON-SEC-07] Very large total_amount handled safely without overflow/500 (Audited)",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"BIGBUY","total_amount":999999999999,"user_id":{{user_id}}}',
                tests=[
                    t_status(200),
                    'pm.test("No NaN/overflow and final_amount = total - discount", () => { const d = pm.response.json(); pm.expect(d.final_amount).to.eql(999999999999 - 50000); });',
                ],
            ),
            make_req(
                "[COUPON-SEC-08] Reject GET /api/apply-coupon method tampering",
                "GET",
                "/api/apply-coupon?code=BIGBUY&total_amount=600000",
                content_type="",
                tests=[t_status_in([404, 405])],
            ),
            make_req(
                "[COUPON-SEC-09] Reject text/plain Content-Type without 500 crash",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                content_type="text/plain",
                raw_body="code=BIGBUY&total_amount=600000",
                tests=[t_status_in([400, 415]), t_not_500()],
            ),
            make_req(
                "[COUPON-SEC-10] Malformed JSON returns 400 JSON error without HTML stack trace",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                content_type="application/json",
                raw_body='{"code":"BIGBUY","total_amount":',
                tests=[
                    t_status(400),
                    t_json_ct(),
                    'pm.test("No HTML stack trace leaked", () => pm.expect(pm.response.text()).to.not.include("<html"));',
                ],
            ),
        ],
    }

    api2_sch = {
        "name": "2.4_Schema_Validation",
        "item": [
            make_req(
                "[COUPON-SCH-01] 200 OK headers and full JSON schema",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"BIGBUY","total_amount":600000,"user_id":{{user_id}}}',
                tests=[
                    t_status(200),
                    t_json_ct(),
                    'pm.test("Matches 200 OK coupon schema", () => { pm.response.to.have.jsonSchema({ type: "object", required: ["success", "coupon_id", "discount_amount", "final_amount", "message"], properties: { success: { type: "boolean", enum: [true] }, coupon_id: { type: "integer", minimum: 1 }, discount_amount: { type: "number" }, final_amount: { type: "number" }, message: { type: "string", minLength: 1 } } }); });',
                ],
            ),
            make_req(
                "[COUPON-SCH-02] Formula verification for percent coupon (SAVE10)",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"SAVE10","total_amount":500000,"user_id":{{user_id}}}',
                tests=[
                    t_status(200),
                    'pm.test("percent formula: 500000 * 10 / 100 = 50000, final = 450000", () => { const d = pm.response.json(); pm.expect(d.discount_amount).to.eql(50000); pm.expect(d.final_amount).to.eql(450000); });',
                ],
            ),
            make_req(
                "[COUPON-SCH-03] Formula verification for fixed coupon (BIGBUY at 500,000)",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"BIGBUY","total_amount":500000,"user_id":{{user_id}}}',
                tests=[
                    t_status(200),
                    'pm.test("fixed formula: discount=50000, final=450000", () => { const d = pm.response.json(); pm.expect(d.discount_amount).to.eql(50000); pm.expect(d.final_amount).to.eql(450000); });',
                ],
            ),
            make_req(
                "[COUPON-SCH-04a] Mathematical invariants on percent coupon (0 <= discount <= total)",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"SAVE10","total_amount":600000,"user_id":{{user_id}}}',
                tests=[
                    t_status(200),
                    'pm.test("Invariants: 0 <= discount <= 600000 and final == 600000 - discount", () => { const d = pm.response.json(); pm.expect(d.discount_amount).to.be.at.least(0).and.at.most(600000); pm.expect(d.final_amount).to.eql(600000 - d.discount_amount); pm.expect(d.final_amount).to.be.at.least(0); });',
                ],
            ),
            make_req(
                "[COUPON-SCH-04b] Mathematical invariants on fixed coupon (0 <= discount <= total)",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"BIGBUY","total_amount":600000,"user_id":{{user_id}}}',
                tests=[
                    t_status(200),
                    'pm.test("Invariants: 0 <= discount <= 600000 and final == 600000 - discount", () => { const d = pm.response.json(); pm.expect(d.discount_amount).to.be.at.least(0).and.at.most(600000); pm.expect(d.final_amount).to.eql(600000 - d.discount_amount); pm.expect(d.final_amount).to.be.at.least(0); });',
                ],
            ),
            make_req(
                "[COUPON-SCH-05] 400 Bad Request error schema",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"SAVE10","total_amount":100000,"user_id":{{user_id}}}',
                tests=[
                    t_status(400),
                    t_json_ct(),
                    'pm.test("400 schema has error only, no discount/final/success", () => { const d = pm.response.json(); pm.expect(d.error).to.be.a("string").and.not.empty; pm.expect(d).to.not.have.property("success"); pm.expect(d).to.not.have.property("discount_amount"); pm.expect(d).to.not.have.property("final_amount"); });',
                ],
            ),
            make_req(
                "[COUPON-SCH-06] 404 Not Found error schema",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"NOTEXIST99","total_amount":500000,"user_id":{{user_id}}}',
                tests=[
                    t_status(404),
                    t_json_ct(),
                    'pm.test("404 schema has error only", () => { const d = pm.response.json(); pm.expect(d.error).to.be.a("string").and.not.empty; pm.expect(d).to.not.have.property("success"); });',
                ],
            ),
        ],
    }

    api2_ext = {
        "name": "2.5_Extended_Manual",
        "item": [
            make_req(
                "[SETUP] Create BIGFIXED coupon (discount 500k > min 100k) for EXT-01",
                "POST",
                "/api/admin/coupons",
                auth_var="admin_token",
                raw_body='{"code":"BIGFIX_{{run_id}}","type":"fixed","discount_value":500000,"min_order_amount":100000,"expired_at":"2099-12-31","max_uses_per_user":5}',
                tests=[t_status(200)],
            ),
            make_req(
                "[COUPON-EXT-01] Fixed discount > total_amount must NOT produce negative final_amount",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"BIGFIX_{{run_id}}","total_amount":200000,"user_id":{{user_id}}}',
                tests=[
                    'pm.test("final_amount must be >= 0 (never negative)", () => { const d = pm.response.json(); if (pm.response.code === 200) { pm.expect(d.final_amount).to.be.at.least(0); } else { pm.expect(pm.response.code).to.eql(400); } });',
                ],
            ),
            make_req(
                "[COUPON-EXT-02] Multi-fault priority: EXPIRED + below min should report expired",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"EXPIRED","total_amount":50000,"user_id":{{user_id}}}',
                tests=[
                    t_status(400),
                    'pm.test("Error message prioritizes expiration (hết hạn) over min order amount", () => pm.expect((pm.response.json().error || "").toLowerCase()).to.include("hết hạn"));',
                ],
            ),
            make_req(
                "[COUPON-EXT-03a] Lowercase coupon code 'save10' rejected cleanly",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"save10","total_amount":500000,"user_id":{{user_id}}}',
                tests=[t_status(404)],
            ),
            make_req(
                "[COUPON-EXT-03b] Whitespace-padded coupon code ' SAVE10 ' rejected cleanly",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":" SAVE10 ","total_amount":500000,"user_id":{{user_id}}}',
                tests=[t_status(404)],
            ),
            register_user_req("Create isolated user for EXT-04 idempotency", "u_cpn_idemp", "cpnidemp"),
            make_req(
                "[SETUP] Login idempotency user",
                "POST",
                "/api/login",
                raw_body='{"email":"{{u_cpn_idemp}}","password":"Test1234!"}',
                tests=[
                    t_status(200),
                    'const d = pm.response.json(); pm.collectionVariables.set("cpn_idemp_token", d.token); pm.collectionVariables.set("cpn_idemp_id", d.user.id);',
                ],
            ),
            make_req(
                "[SETUP] EXT-04 preview call #1 (BIGBUY without coupon-usage)",
                "POST",
                "/api/apply-coupon",
                auth_var="cpn_idemp_token",
                raw_body='{"code":"BIGBUY","total_amount":600000,"user_id":{{cpn_idemp_id}}}',
                tests=[t_status(200)],
            ),
            make_req(
                "[COUPON-EXT-04] Preview idempotency: 2nd apply-coupon call before checkout still 200",
                "POST",
                "/api/apply-coupon",
                auth_var="cpn_idemp_token",
                raw_body='{"code":"BIGBUY","total_amount":600000,"user_id":{{cpn_idemp_id}}}',
                tests=[
                    t_status(200),
                    'pm.test("Same fixed discount=50000 returned", () => pm.expect(pm.response.json().discount_amount).to.eql(50000));',
                ],
            ),
            make_req(
                "[SETUP] Create PCT1 (1%) coupon for EXT-05",
                "POST",
                "/api/admin/coupons",
                auth_var="admin_token",
                raw_body='{"code":"PCT1_{{run_id}}","type":"percent","discount_value":1,"min_order_amount":100000,"expired_at":"2099-12-31","max_uses_per_user":5}',
                tests=[t_status(200)],
            ),
            make_req(
                "[SETUP] Create PCT25 (25%) coupon for EXT-05",
                "POST",
                "/api/admin/coupons",
                auth_var="admin_token",
                raw_body='{"code":"PCT25_{{run_id}}","type":"percent","discount_value":25,"min_order_amount":100000,"expired_at":"2099-12-31","max_uses_per_user":5}',
                tests=[t_status(200)],
            ),
            make_req(
                "[COUPON-EXT-05a] Multi-percent coefficient check: 1% of 400,000 = 4,000",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"PCT1_{{run_id}}","total_amount":400000,"user_id":{{user_id}}}',
                tests=[
                    t_status(200),
                    'pm.test("1% of 400000 = 4000, final = 396000", () => { const d = pm.response.json(); pm.expect(d.discount_amount).to.eql(4000); pm.expect(d.final_amount).to.eql(396000); });',
                ],
            ),
            make_req(
                "[COUPON-EXT-05b] Multi-percent coefficient check: 25% of 400,000 = 100,000",
                "POST",
                "/api/apply-coupon",
                auth_var="user_token",
                raw_body='{"code":"PCT25_{{run_id}}","total_amount":400000,"user_id":{{user_id}}}',
                tests=[
                    t_status(200),
                    'pm.test("25% of 400000 = 100000, final = 300000", () => { const d = pm.response.json(); pm.expect(d.discount_amount).to.eql(100000); pm.expect(d.final_amount).to.eql(300000); });',
                ],
            ),
            make_req(
                "[COUPON-EXT-06] Arbitrary non-existent user_id=999999 must NOT bypass C5 for exhausted User A",
                "POST",
                "/api/apply-coupon",
                auth_var="cpn_a_token",
                raw_body='{"code":"BIGBUY","total_amount":600000,"user_id":999999}',
                tests=[t_status_in([400, 403], "Fake user_id=999999 must NOT allow unlimited coupon reuse")],
            ),
        ],
    }

    # ============================================================
    # 03_API3_OrderStatus_FR18_FR10 (39 AI + 6 Extend = 45 TC)
    # ============================================================
    api3_dp = {
        "name": "3.1_Domain_Partitions",
        "item": [
            create_order_req("Create order for DP-01", "ord_dp01"),
            make_req(
                "[ORDER-DP-01] Valid order ID and valid transition (pending -> confirmed)",
                "PUT",
                "/api/admin/orders/{{ord_dp01}}/status",
                auth_var="admin_token",
                body={"status": "confirmed"},
                tests=[t_status(200)],
            ),
            make_req(
                "[ORDER-DP-02] Non-existent order ID (999999)",
                "PUT",
                "/api/admin/orders/999999/status",
                auth_var="admin_token",
                body={"status": "confirmed"},
                tests=[t_status(404), t_has_error()],
            ),
            make_req(
                "[ORDER-DP-03] Boundary order ID = 0",
                "PUT",
                "/api/admin/orders/0/status",
                auth_var="admin_token",
                body={"status": "confirmed"},
                tests=[t_status_in([400, 404]), t_not_500()],
            ),
            make_req(
                "[ORDER-DP-04] Negative order ID = -1",
                "PUT",
                "/api/admin/orders/-1/status",
                auth_var="admin_token",
                body={"status": "confirmed"},
                tests=[t_status_in([400, 404]), t_not_500()],
            ),
            make_req(
                "[ORDER-DP-05] Non-numeric order ID = 'abc'",
                "PUT",
                "/api/admin/orders/abc/status",
                auth_var="admin_token",
                body={"status": "confirmed"},
                tests=[t_status_in([400, 404]), t_not_500()],
            ),
            create_order_req("Create pending order for DP-06..11 & invalid checks", "ord_pending"),
            make_req(
                "[ORDER-DP-06] Invalid status outside enum ('processing')",
                "PUT",
                "/api/admin/orders/{{ord_pending}}/status",
                auth_var="admin_token",
                body={"status": "processing"},
                tests=[t_status(400), t_has_error()],
            ),
            make_req(
                "[ORDER-DP-07] Uppercase status ('CONFIRMED')",
                "PUT",
                "/api/admin/orders/{{ord_pending}}/status",
                auth_var="admin_token",
                body={"status": "CONFIRMED"},
                tests=[t_status(400), t_has_error()],
            ),
            make_req(
                "[ORDER-DP-08] Empty status string",
                "PUT",
                "/api/admin/orders/{{ord_pending}}/status",
                auth_var="admin_token",
                body={"status": ""},
                tests=[t_status(400), t_has_error()],
            ),
            make_req(
                "[ORDER-DP-09] Missing status field (wrong key 'state')",
                "PUT",
                "/api/admin/orders/{{ord_pending}}/status",
                auth_var="admin_token",
                body={"state": "confirmed"},
                tests=[t_status(400), t_has_error()],
            ),
            make_req(
                "[ORDER-DP-10a] Null status value",
                "PUT",
                "/api/admin/orders/{{ord_pending}}/status",
                auth_var="admin_token",
                body={"status": None},
                tests=[t_status(400), t_not_500()],
            ),
            make_req(
                "[ORDER-DP-10b] Numeric status value (123)",
                "PUT",
                "/api/admin/orders/{{ord_pending}}/status",
                auth_var="admin_token",
                body={"status": 123},
                tests=[t_status(400), t_not_500()],
            ),
            make_req(
                "[ORDER-DP-11] Empty JSON body",
                "PUT",
                "/api/admin/orders/{{ord_pending}}/status",
                auth_var="admin_token",
                body={},
                tests=[t_status(400), t_has_error()],
            ),
        ],
    }

    api3_st = {
        "name": "3.2_State_Transitions",
        "item": [
            # Invalid transitions from pending (using ord_pending)
            make_req("[ORDER-ST-06] Invalid skip: pending -> shipping", "PUT", "/api/admin/orders/{{ord_pending}}/status", auth_var="admin_token", body={"status": "shipping"}, tests=[t_status(400), t_has_error()]),
            make_req("[ORDER-ST-07] Invalid skip: pending -> delivered", "PUT", "/api/admin/orders/{{ord_pending}}/status", auth_var="admin_token", body={"status": "delivered"}, tests=[t_status(400), t_has_error()]),
            make_req("[ORDER-ST-12] Invalid self-loop: pending -> pending", "PUT", "/api/admin/orders/{{ord_pending}}/status", auth_var="admin_token", body={"status": "pending"}, tests=[t_status(400), t_has_error()]),
            # Full valid chain on ord_life: pending -> confirmed -> shipping -> delivered (testing invalid transitions at each state!)
            create_order_req("Create order for full lifecycle chain", "ord_life"),
            make_req("[ORDER-ST-01] Valid transition: pending -> confirmed", "PUT", "/api/admin/orders/{{ord_life}}/status", auth_var="admin_token", body={"status": "confirmed"}, tests=[t_status(200)]),
            make_req("[ORDER-ST-08] Invalid skip: confirmed -> delivered", "PUT", "/api/admin/orders/{{ord_life}}/status", auth_var="admin_token", body={"status": "delivered"}, tests=[t_status(400), t_has_error()]),
            make_req("[ORDER-ST-09] Invalid backward: confirmed -> pending", "PUT", "/api/admin/orders/{{ord_life}}/status", auth_var="admin_token", body={"status": "pending"}, tests=[t_status(400), t_has_error()]),
            make_req("[ORDER-ST-03] Valid transition: confirmed -> shipping", "PUT", "/api/admin/orders/{{ord_life}}/status", auth_var="admin_token", body={"status": "shipping"}, tests=[t_status(200)]),
            make_req("[ORDER-ST-10] Invalid backward: shipping -> confirmed", "PUT", "/api/admin/orders/{{ord_life}}/status", auth_var="admin_token", body={"status": "confirmed"}, tests=[t_status(400), t_has_error()]),
            make_req("[ORDER-ST-11] Invalid backward: shipping -> pending", "PUT", "/api/admin/orders/{{ord_life}}/status", auth_var="admin_token", body={"status": "pending"}, tests=[t_status(400), t_has_error()]),
            make_req("[ORDER-EXT-03] Invalid cancel during shipping: shipping -> canceled", "PUT", "/api/admin/orders/{{ord_life}}/status", auth_var="admin_token", body={"status": "canceled"}, tests=[t_status(400), t_has_error()]),
            make_req("[ORDER-ST-05] Valid transition: shipping -> delivered", "PUT", "/api/admin/orders/{{ord_life}}/status", auth_var="admin_token", body={"status": "delivered"}, tests=[t_status(200)]),
            make_req("[ORDER-ST-13] Final state lock: delivered -> shipping", "PUT", "/api/admin/orders/{{ord_life}}/status", auth_var="admin_token", body={"status": "shipping"}, tests=[t_status(400), t_has_error()]),
            make_req("[ORDER-ST-14] Final state lock: delivered -> pending", "PUT", "/api/admin/orders/{{ord_life}}/status", auth_var="admin_token", body={"status": "pending"}, tests=[t_status(400), t_has_error()]),
            # Cancel branches (pending -> canceled & confirmed -> canceled)
            create_order_req("Create order for pending -> canceled", "ord_can1"),
            make_req("[ORDER-ST-02] Valid transition: pending -> canceled", "PUT", "/api/admin/orders/{{ord_can1}}/status", auth_var="admin_token", body={"status": "canceled"}, tests=[t_status(200)]),
            make_req("[ORDER-ST-15] Final state lock: canceled -> confirmed", "PUT", "/api/admin/orders/{{ord_can1}}/status", auth_var="admin_token", body={"status": "confirmed"}, tests=[t_status(400), t_has_error()]),
            create_order_req("Create order for confirmed -> canceled", "ord_can2"),
            set_order_status_setup("Move ord_can2 to confirmed", "ord_can2", "confirmed"),
            make_req("[ORDER-ST-04] Valid transition: confirmed -> canceled", "PUT", "/api/admin/orders/{{ord_can2}}/status", auth_var="admin_token", body={"status": "canceled"}, tests=[t_status(200)]),
        ],
    }

    api3_sec = {
        "name": "3.3_Security",
        "item": [
            make_req("[ORDER-SEC-01] Missing JWT Token rejected (SEC-02)", "PUT", "/api/admin/orders/{{ord_pending}}/status", body={"status": "confirmed"}, tests=[t_status(401), t_has_error()]),
            make_req("[ORDER-SEC-02] Invalid JWT signature rejected (SEC-02)", "PUT", "/api/admin/orders/{{ord_pending}}/status", raw_auth="Bearer invalid.token.sig", body={"status": "confirmed"}, tests=[t_status(403), t_has_error()]),
            create_order_req("Create isolated order for SEC-03 privilege escalation", "ord_sec03"),
            make_req(
                "[ORDER-SEC-03] Regular user calling Admin API rejected with 403 (SEC-03 & FR-12)",
                "PUT",
                "/api/admin/orders/{{ord_sec03}}/status",
                auth_var="user_token",
                body={"status": "confirmed"},
                tests=[t_status(403, "Per FR-12 & SEC-03, role=user must get 403 on Admin API (catches missing role check bug)")],
            ),
            make_req("[ORDER-SEC-04] SQL Injection in path :id (SEC-05)", "PUT", "/api/admin/orders/1%20OR%201=1/status", auth_var="admin_token", body={"status": "confirmed"}, tests=[t_status_in([400, 404]), t_not_500()]),
            make_req("[ORDER-SEC-05] SQL Injection in status body (SEC-05)", "PUT", "/api/admin/orders/{{ord_pending}}/status", auth_var="admin_token", body={"status": "confirmed'; DROP TABLE orders; --"}, tests=[t_status(400), t_not_500()]),
            make_req("[ORDER-SEC-06a] Reject POST /api/admin/orders/:id/status", "POST", "/api/admin/orders/{{ord_pending}}/status", auth_var="admin_token", body={"status": "confirmed"}, tests=[t_status_in([404, 405])]),
            make_req("[ORDER-SEC-06b] Reject DELETE /api/admin/orders/:id/status", "DELETE", "/api/admin/orders/{{ord_pending}}/status", auth_var="admin_token", content_type="", tests=[t_status_in([404, 405])]),
            make_req("[ORDER-SEC-07] Reject text/plain Content-Type without 500 crash", "PUT", "/api/admin/orders/{{ord_pending}}/status", auth_var="admin_token", content_type="text/plain", raw_body="status=confirmed", tests=[t_status_in([400, 415]), t_not_500()]),
            make_req(
                "[ORDER-SEC-08] Malformed JSON returns 400 JSON error without HTML stack trace",
                "PUT",
                "/api/admin/orders/{{ord_pending}}/status",
                auth_var="admin_token",
                content_type="application/json",
                raw_body='{"status":"confirmed"',
                tests=[
                    t_status(400),
                    t_json_ct(),
                    'pm.test("No HTML stack trace leaked", () => pm.expect(pm.response.text()).to.not.include("<html"));',
                ],
            ),
        ],
    }

    api3_sch = {
        "name": "3.4_Schema_Validation",
        "item": [
            create_order_req("Create order for SCH-01", "ord_sch01"),
            make_req(
                "[ORDER-SCH-01] 200 OK response schema",
                "PUT",
                "/api/admin/orders/{{ord_sch01}}/status",
                auth_var="admin_token",
                body={"status": "confirmed"},
                tests=[
                    t_status(200),
                    t_json_ct(),
                    'pm.test("200 schema has message string only", () => { pm.response.to.have.jsonSchema({ type: "object", required: ["message"], properties: { message: { type: "string", minLength: 1 } } }); const d = pm.response.json(); pm.expect(d).to.not.have.property("error"); pm.expect(d).to.not.have.property("stack"); });',
                ],
            ),
            make_req(
                "[ORDER-SCH-02] 400 Bad Request invalid transition error schema",
                "PUT",
                "/api/admin/orders/{{ord_pending}}/status",
                auth_var="admin_token",
                body={"status": "delivered"},
                tests=[
                    t_status(400),
                    t_json_ct(),
                    'pm.test("400 schema has error string, no message/stack", () => { const d = pm.response.json(); pm.expect(d.error).to.be.a("string").and.not.empty; pm.expect(d).to.not.have.property("message"); pm.expect(d).to.not.have.property("stack"); });',
                ],
            ),
            make_req(
                "[ORDER-SCH-03] 401 Unauthorized error schema",
                "PUT",
                "/api/admin/orders/{{ord_pending}}/status",
                body={"status": "confirmed"},
                tests=[t_status(401), t_json_ct(), t_has_error()],
            ),
            make_req(
                "[ORDER-SCH-04] 403 Forbidden error schema",
                "PUT",
                "/api/admin/orders/{{ord_pending}}/status",
                raw_auth="Bearer invalid.token.sig",
                body={"status": "confirmed"},
                tests=[t_status(403), t_json_ct(), t_has_error()],
            ),
            make_req(
                "[ORDER-SCH-05] 404 Not Found error schema",
                "PUT",
                "/api/admin/orders/999999/status",
                auth_var="admin_token",
                body={"status": "confirmed"},
                tests=[
                    t_status(404),
                    t_json_ct(),
                    'pm.test("404 schema has error=Order not found", () => pm.expect(pm.response.json().error).to.eql("Order not found"));',
                ],
            ),
        ],
    }

    api3_ext = {
        "name": "3.5_Extended_Manual",
        "item": [
            make_req(
                "[ORDER-EXT-02] Cross-Final-State: delivered -> canceled must be rejected (400)",
                "PUT",
                "/api/admin/orders/{{ord_life}}/status",
                auth_var="admin_token",
                body={"status": "canceled"},
                tests=[t_status(400), t_has_error()],
            ),
            make_req(
                "[ORDER-EXT-04a] Final state self-loop: delivered -> delivered must be rejected (400)",
                "PUT",
                "/api/admin/orders/{{ord_life}}/status",
                auth_var="admin_token",
                body={"status": "delivered"},
                tests=[t_status(400), t_has_error()],
            ),
            make_req(
                "[ORDER-EXT-04b] Final state self-loop: canceled -> canceled must be rejected (400)",
                "PUT",
                "/api/admin/orders/{{ord_can1}}/status",
                auth_var="admin_token",
                body={"status": "canceled"},
                tests=[t_status(400), t_has_error()],
            ),
            make_req(
                "[ORDER-EXT-01] Cross-Final-State: canceled -> delivered MUST be rejected (400, catches hidden FR-10 bug!)",
                "PUT",
                "/api/admin/orders/{{ord_can1}}/status",
                auth_var="admin_token",
                body={"status": "delivered"},
                tests=[t_status(400, "Per FR-10, canceled is a FINAL state; canceled -> delivered MUST fail with 400")],
            ),
            create_order_req("User A creates order for EXT-05 cross-user attack", "ord_ext05", auth_var="cpn_a_token"),
            make_req(
                "[ORDER-EXT-05] Cross-User BFLA+IDOR: User B cancels User A's order via Admin API",
                "PUT",
                "/api/admin/orders/{{ord_ext05}}/status",
                auth_var="cpn_b_token",
                body={"status": "canceled"},
                tests=[t_status(403, "User B must NOT be able to cancel User A's order via Admin API (SEC-03 + IDOR)")],
            ),
            create_order_req("Create order for EXT-06 persistence verification", "ord_ext06"),
            make_req(
                "[SETUP] EXT-06 valid transition pending -> confirmed",
                "PUT",
                "/api/admin/orders/{{ord_ext06}}/status",
                auth_var="admin_token",
                body={"status": "confirmed"},
                tests=[t_status(200)],
            ),
            make_req(
                "[ORDER-EXT-06a] Verify DB persisted status=confirmed after 200 OK",
                "GET",
                "/api/orders/{{ord_ext06}}",
                auth_var="admin_token",
                content_type="",
                tests=[
                    t_status(200),
                    'pm.test("DB status is confirmed", () => pm.expect(pm.response.json().status).to.eql("confirmed"));',
                ],
            ),
            make_req(
                "[SETUP] EXT-06 invalid transition confirmed -> delivered (expect 400)",
                "PUT",
                "/api/admin/orders/{{ord_ext06}}/status",
                auth_var="admin_token",
                body={"status": "delivered"},
                tests=[t_status(400)],
            ),
            make_req(
                "[ORDER-EXT-06b] Verify DB status remained confirmed (no side effect after 400)",
                "GET",
                "/api/orders/{{ord_ext06}}",
                auth_var="admin_token",
                content_type="",
                tests=[
                    t_status(200),
                    'pm.test("DB status unchanged (still confirmed)", () => pm.expect(pm.response.json().status).to.eql("confirmed"));',
                ],
            ),
        ],
    }

    collection = {
        "info": {
            "name": f"EShop_HW06_{STUDENT_ID}_Full_Spec_Suite",
            "description": (
                "HW06 API Testing Full Spec Suite for EShop SUT (Student ID: 23120279). "
                "Covers Pool A (POST /api/login - FR-02), Pool B (POST /api/apply-coupon - FR-09), "
                "and Pool C (PUT /api/admin/orders/:id/status - FR-18/FR-10)."
            ),
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "event": [
            {"listen": "prerequest", "script": {"type": "text/javascript", "exec": COLLECTION_PREREQUEST}},
        ],
        "variable": [
            {"key": "baseUrl", "value": "http://localhost:3000"},
            {"key": "student_id", "value": STUDENT_ID},
            {"key": "run_id", "value": ""},
        ],
        "item": [
            setup_folder,
            {"name": "01_API1_Login_FR02", "item": [api1_dp, api1_st, api1_sec, api1_sch, api1_ext]},
            {"name": "02_API2_ApplyCoupon_FR09", "item": [api2_dp, api2_st, api2_sec, api2_sch, api2_ext]},
            {"name": "03_API3_OrderStatus_FR18_FR10", "item": [api3_dp, api3_st, api3_sec, api3_sch, api3_ext]},
        ],
    }
    return collection


def build_data_driven_collection():
    return {
        "info": {
            "name": f"EShop_HW06_{STUDENT_ID}_DataDriven_Coupon",
            "description": "Data-Driven Collection Runner showcase using coupon_bva_data.csv for POST /api/apply-coupon.",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "event": [
            {"listen": "prerequest", "script": {"type": "text/javascript", "exec": COLLECTION_PREREQUEST}},
        ],
        "variable": [
            {"key": "baseUrl", "value": "http://localhost:3000"},
            {"key": "student_id", "value": STUDENT_ID},
        ],
        "item": [
            make_req(
                "[DD-COUPON] Data-Driven POST /api/apply-coupon ({{case_id}})",
                "POST",
                "/api/apply-coupon",
                raw_body='{"code":"{{code}}","total_amount":{{total_amount}},"user_id":{{user_id}}}',
                tests=[
                    'const expectedStatus = Number(pm.iterationData.get("expected_status"));',
                    'pm.test(`[${pm.iterationData.get("case_id")}] Status is ${expectedStatus}`, () => pm.response.to.have.status(expectedStatus));',
                    'if (expectedStatus === 200) {',
                    '  const expectedDiscount = Number(pm.iterationData.get("expected_discount"));',
                    '  const expectedFinal = Number(pm.iterationData.get("expected_final"));',
                    '  pm.test("Discount and final_amount match CSV oracle", () => {',
                    '    const d = pm.response.json();',
                    '    pm.expect(d.discount_amount).to.eql(expectedDiscount);',
                    '    pm.expect(d.final_amount).to.eql(expectedFinal);',
                    '  });',
                    '}',
                ],
            ),
        ],
    }


def build_environment(name: str, base_url: str):
    return {
        "name": name,
        "values": [
            {"key": "baseUrl", "value": base_url, "type": "default", "enabled": True},
            {"key": "student_id", "value": STUDENT_ID, "type": "default", "enabled": True},
        ],
        "_postman_variable_scope": "environment",
    }


def write_csv_data():
    rows = [
        ["case_id", "code", "total_amount", "user_id", "expected_status", "expected_discount", "expected_final", "notes"],
        ["DD-01", "BIGBUY", "499999", "2", "400", "", "", "Below min_order_amount (500k)"],
        ["DD-02", "BIGBUY", "500000", "2", "200", "50000", "450000", "Exact min_order_amount (catches > bug)"],
        ["DD-03", "BIGBUY", "500001", "2", "200", "50000", "450001", "Above min_order_amount"],
        ["DD-04", "BIGBUY", "750000", "2", "200", "50000", "700000", "Valid fixed coupon"],
        ["DD-05", "VIP100", "300001", "2", "200", "100000", "200001", "Valid fixed VIP100 above min"],
        ["DD-06", "SAVE10", "299999", "2", "400", "", "", "Below min_order_amount (300k)"],
        ["DD-07", "SAVE10", "300000", "2", "200", "30000", "270000", "Exact min (catches > bug + % formula bug)"],
        ["DD-08", "SAVE10", "500000", "2", "200", "50000", "450000", "Valid percent (catches % formula bug)"],
        ["DD-09", "EXPIRED", "200000", "2", "400", "", "", "Expired coupon"],
        ["DD-10", "NOTEXIST", "500000", "2", "404", "", "", "Non-existent coupon"],
    ]
    csv_path = DATA_DIR / "coupon_bva_data.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    return csv_path


def count_tc_ids(collection):
    import re

    ids = set()
    total_reqs = 0

    def walk(items):
        nonlocal total_reqs
        for it in items:
            if "item" in it:
                walk(it["item"])
            else:
                total_reqs += 1
                m = re.match(r"^\[((?:LOGIN|COUPON|ORDER)-(?:DP|ST|SEC|SCH|EXT)-\d+)[a-z]?\]", it["name"])
                if m:
                    ids.add(m.group(1))

    walk(collection["item"])
    return total_reqs, ids


def main():
    main_col = build_main_collection()
    total_reqs, tc_ids = count_tc_ids(main_col)
    # Self-check: verify all 134 unique test case IDs are present!
    assert len(tc_ids) == 134, f"Expected 134 unique TC IDs, got {len(tc_ids)}"

    main_path = POSTMAN_DIR / f"EShop_HW06_{STUDENT_ID}.postman_collection.json"
    main_path.write_text(json.dumps(main_col, indent=2, ensure_ascii=False), encoding="utf-8")

    dd_path = POSTMAN_DIR / f"EShop_DataDriven_{STUDENT_ID}.postman_collection.json"
    dd_path.write_text(json.dumps(build_data_driven_collection(), indent=2, ensure_ascii=False), encoding="utf-8")

    local_env_path = POSTMAN_DIR / "EShop_Local.postman_environment.json"
    local_env_path.write_text(
        json.dumps(build_environment("EShop Local (localhost:3000)", "http://localhost:3000"), indent=2),
        encoding="utf-8",
    )

    ci_env_path = POSTMAN_DIR / "EShop_CI.postman_environment.json"
    ci_env_path.write_text(
        json.dumps(build_environment("EShop CI (127.0.0.1:3000)", "http://127.0.0.1:3000"), indent=2),
        encoding="utf-8",
    )

    csv_path = write_csv_data()
    print(f"OK: Generated {main_path.name} ({total_reqs} requests covering {len(tc_ids)} unique TC IDs)")
    print(f"OK: Generated {dd_path.name}, {local_env_path.name}, {ci_env_path.name}, {csv_path.name}")


if __name__ == "__main__":
    main()
