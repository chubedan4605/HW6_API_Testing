"""Executable pseudocode prototype for the AI-driven EShop API Test Generator (G9.5).

Demonstrates deterministic Stage 1-3 generation (Domain EP/BVA, Exhaustive State Machine SxS,
Security SEC-01..SEC-07, Schema Validation, Deduplication & Isolation) for any EShop endpoint.
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ParamSpec:
    name: str
    param_type: str  # "string" | "number" | "enum" | "integer"
    required: bool = True
    min_value: int | None = None
    enum_values: list[str] = field(default_factory=list)
    sensitive: bool = False


@dataclass
class EndpointSpec:
    tc_prefix: str
    method: str
    path: str
    params: list[ParamSpec]
    auth_required: bool = False
    required_role: str | None = None
    accepts_user_id: bool = False
    states: list[str] = field(default_factory=list)
    valid_transitions: set[tuple[str, str]] = field(default_factory=set)
    response_codes: list[int] = field(default_factory=lambda: [200, 400])


@dataclass
class TestCase:
    tc_id: str
    category: str
    technique: str
    description: str
    payload: dict[str, Any]
    expected_status: int | list[int]
    setup_required: list[str] = field(default_factory=list)


def generate_domain_tests(spec: EndpointSpec) -> list[TestCase]:
    tests: list[TestCase] = []
    idx = 1

    def add(tech: str, desc: str, payload: dict[str, Any], expected: int | list[int]):
        nonlocal idx
        tests.append(TestCase(f"{spec.tc_prefix}-DP-{idx:02d}", "Domain Partition", tech, desc, payload, expected))
        idx += 1

    base = {p.name: (p.enum_values[0] if p.enum_values else (p.min_value or 1) if p.param_type in ("number", "integer") else "valid") for p in spec.params}
    add("EP (Valid)", "Valid nominal request", dict(base), 200)
    add("BVA (Empty Body)", "Empty JSON body {}", {}, 400)

    for p in spec.params:
        if p.required:
            missing = {k: v for k, v in base.items() if k != p.name}
            add("EP (Missing)", f"Missing required field '{p.name}'", missing, 400)
            add("EP (Null)", f"Null value for '{p.name}'", {**base, p.name: None}, 400)
        if p.param_type == "string":
            add("BVA (Empty)", f"Empty string for '{p.name}'", {**base, p.name: ""}, 400)
        elif p.param_type in ("number", "integer") and p.min_value is not None:
            m = p.min_value
            add("BVA (min-1)", f"{p.name} = {m - 1} (below min)", {**base, p.name: m - 1}, 400)
            add("BVA (===min)", f"{p.name} = {m} (exact min >=)", {**base, p.name: m}, 200)
            add("BVA (min+1)", f"{p.name} = {m + 1} (above min)", {**base, p.name: m + 1}, 200)
            add("EP (Negative)", f"{p.name} = -1", {**base, p.name: -1}, 400)
        elif p.param_type == "enum":
            add("EP (Invalid Enum)", f"Invalid enum value for '{p.name}'", {**base, p.name: "__invalid__"}, 400)
            add("BVA (Case)", f"Uppercase enum value for '{p.name}'", {**base, p.name: p.enum_values[0].upper()}, 400)
    return tests


def generate_exhaustive_state_tests(spec: EndpointSpec) -> list[TestCase]:
    """Cartesian product S x S guarantees cross-final-state transitions (e.g. canceled -> delivered) are NEVER missed."""
    tests: list[TestCase] = []
    idx = 1
    for src in spec.states:
        for dst in spec.states:
            is_valid = (src, dst) in spec.valid_transitions
            kind = "Valid" if is_valid else "Invalid"
            tests.append(
                TestCase(
                    tc_id=f"{spec.tc_prefix}-ST-{idx:02d}",
                    category="State Transition",
                    technique=f"Exhaustive SxS ({kind}: {src} -> {dst})",
                    description=f"Transition from '{src}' to '{dst}'",
                    payload={"status": dst},
                    expected_status=200 if is_valid else 400,
                    setup_required=[f"Create isolated entity and advance state to '{src}'"],
                )
            )
            idx += 1
    return tests


def generate_security_tests(spec: EndpointSpec) -> list[TestCase]:
    tests: list[TestCase] = []
    idx = 1

    def add(tech: str, desc: str, payload: dict[str, Any], expected: int | list[int]):
        nonlocal idx
        tests.append(TestCase(f"{spec.tc_prefix}-SEC-{idx:02d}", "Security", tech, desc, payload, expected))
        idx += 1

    if spec.auth_required:
        add("SEC-02 (Missing JWT)", "Call endpoint without Authorization header", {}, 401)
        add("SEC-02 (Invalid JWT)", "Call endpoint with tampered JWT signature", {}, 403)
        add("OWASP API2 (alg=none)", "Call endpoint with unsigned alg:none JWT", {}, [401, 403])
    if spec.required_role == "admin":
        add("SEC-03 (BFLA)", "Regular user (role=user) calls Admin endpoint", {}, 403)
        add("SEC-03 + IDOR", "User B modifies User A's resource via Admin endpoint", {}, 403)
    if spec.accepts_user_id:
        add("IDOR (Other User)", "Spoof another user's user_id in body", {"user_id": "<other>"}, [400, 403])
        add("C5 Bypass (Omit user_id)", "Omit user_id when user exhausted quota", {}, 400)
        add("C5 Bypass (Fake user_id)", "Pass non-existent user_id=999999", {"user_id": 999999}, [400, 403])
    for p in spec.params:
        if p.param_type in ("string", "enum"):
            add("SEC-05 (SQLi)", f"SQL Injection payload in '{p.name}'", {p.name: "' OR '1'='1' --"}, [400, 401, 404])
    add("HTTP Method Tampering", "Send unsupported HTTP method", {}, [404, 405])
    add("Content-Type Hardening", "Send Content-Type: text/plain (must not 500)", {}, [400, 415])
    add("Malformed JSON", "Send broken JSON (must return 400 JSON, no HTML stack)", {}, 400)
    return tests


def generate_schema_tests(spec: EndpointSpec) -> list[TestCase]:
    return [
        TestCase(
            tc_id=f"{spec.tc_prefix}-SCH-{i:02d}",
            category="Schema Validation",
            technique=f"JSON Schema & Forbidden Fields ({code})",
            description=f"Verify Content-Type=application/json, required fields, types, and absence of password/stack for HTTP {code}",
            payload={},
            expected_status=code,
        )
        for i, code in enumerate(spec.response_codes, start=1)
    ]


def run_generator(spec: EndpointSpec, student_id: str = "23120279") -> list[TestCase]:
    suite = (
        generate_domain_tests(spec)
        + generate_exhaustive_state_tests(spec)
        + generate_security_tests(spec)
        + generate_schema_tests(spec)
    )
    # Stage 3: Deduplicate exact (category, description, expected_status) & enforce coverage gate
    seen, deduped = set(), []
    for tc in suite:
        sig = (tc.category, tc.description, str(tc.expected_status))
        if sig not in seen:
            seen.add(sig)
            deduped.append(tc)
    assert len(deduped) >= 35, f"Coverage gate failed: only {len(deduped)} TCs generated (< 35)"
    assert len({tc.category for tc in deduped}) == 4, "Must cover all 4 categories (Domain, State, Security, Schema)"
    return deduped


if __name__ == "__main__":
    # Self-check using API 3 (PUT /api/admin/orders/:id/status)
    order_status_spec = EndpointSpec(
        tc_prefix="ORDER",
        method="PUT",
        path="/api/admin/orders/:id/status",
        params=[
            ParamSpec("id", "integer", required=True, min_value=1),
            ParamSpec("status", "enum", required=True, enum_values=["pending", "confirmed", "shipping", "delivered", "canceled"]),
        ],
        auth_required=True,
        required_role="admin",
        states=["pending", "confirmed", "shipping", "delivered", "canceled"],
        valid_transitions={
            ("pending", "confirmed"),
            ("pending", "canceled"),
            ("confirmed", "shipping"),
            ("confirmed", "canceled"),
            ("shipping", "delivered"),
        },
        response_codes=[200, 400, 401, 403, 404],
    )
    generated = run_generator(order_status_spec)
    # Verify cross-final-state canceled -> delivered is automatically generated!
    has_canceled_to_delivered = any(
        tc.description == "Transition from 'canceled' to 'delivered'" and tc.expected_status == 400
        for tc in generated
    )
    assert has_canceled_to_delivered, "Missing critical cross-final-state test canceled -> delivered!"
    print(f"OK: Generated {len(generated)} test cases for {order_status_spec.method} {order_status_spec.path} (including canceled -> delivered)")
