---
name: eshop-api-test-generator
description: Step-by-step AI-driven API test generator, human-audit assistant, Postman/Newman exporter, and AI Audit logger for REST API specifications (designed for EShop SUT / HW06).
---

# EShop API Test Generator Skill

Use this skill when given a REST API specification (Markdown or OpenAPI YAML/JSON) and business/security requirements (`FR-*`, `SEC-*`) to generate, audit, extend, and execute ≥ 35 API test cases per endpoint.

## Required Inputs
1. `api_spec_path`: Path to `api_specification.md` or `openapi.yaml`.
2. `requirements_path`: Path to functional & security requirements (`README.md`).
3. `target_endpoint`: HTTP method + route (e.g., `PUT /api/admin/orders/:id/status`).
4. `student_id`: Value for mandatory header `X-Student-Id: <student_id>`.

## Execution Procedure (5-Stage Pipeline)

### Stage 1 — Parse Spec & Extract Constraints
- Read `api_spec_path` and `requirements_path` for `target_endpoint`.
- Extract: input parameters (name, type, required, min/max bounds, enum values), authentication/role rules (`SEC-02`, `SEC-03`), state machine graph (`S`, valid transitions, final states), math formulas, and expected response schemas.

### Stage 2 — Guided Step-by-Step Test Generation (Do NOT collapse into 1 generic prompt)
Generate test cases sequentially in 4 explicit passes (target ≥ 35 TCs):
1. **Domain Partitions (EP & BVA):** nominal valid cases, empty/missing/null/wrong-type inputs, exact boundary values (`min - 1`, `min`, `min + 1`, `0`, `-1`), whitespace, and length boundaries.
2. **Exhaustive State Transitions:** if the endpoint mutates state or quota, enumerate the full Cartesian matrix `S × S` (explicitly including **cross-final-state transitions** such as `canceled → delivered` and `delivered → canceled`, plus self-loops and multi-switch counter resets).
3. **Security (`SEC-01`–`SEC-07` & OWASP API):** missing JWT, forged/tampered JWT, `alg: "none"`, missing `exp` claim, regular user calling Admin endpoint (BFLA), cross-user IDOR, client-supplied/omitted/non-existent `user_id` quota bypass, SQL Injection, plaintext credential leakage, HTTP method tampering, `Content-Type: text/plain`, and malformed JSON.
4. **Schema & Invariant Validation:** Ajv JSON schema assertions for every status code (`200`, `400`, `401`, `403`, `404`), forbidden internal keys (`password`, `reset_token`, `stack`), and mathematical invariants (`0 <= discount <= total`, `final >= 0`).

### Stage 3 — Automated Pre-Audit & Isolation Check
- Flag duplicate test cases across categories (e.g., `DP-01` vs `ST-01`).
- Inject isolated `[SETUP]` steps using a dynamic `{{run_id}}` variable so stateful tests never pollute seed accounts or orders.
- Enforce quality gate: `total_tcs >= 35` and all 4 categories covered.

### Stage 4 — Human-in-the-Loop Audit & Extend
- Present the generated table to the human reviewer to label every test case `VALID`, `INVALID`, or `INCOMPLETE` with reasoning and corrections.
- Prompt the reviewer to add ≥ 5 manual extended test cases (focusing on security and state transitions) and record why AI missed each one.
- Automatically append `{AI Tool, Date & Time, Prompt, Output Summary}` to `AI_Audit_Report.md`.

### Stage 5 — Export & Execute
- Export to Postman Collection v2.1 with a collection-level Pre-request Script injecting `X-Student-Id: <student_id>` and logging to Postman Console.
- Export Data-Driven CSV and Excel workbook (`.xlsx`).
- Run via `newman` (`cli,htmlextra,json`), sync actual Pass/Fail results back into Excel, and group real assertion failures into GitHub Issue bug drafts.
