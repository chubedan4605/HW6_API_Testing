# Agent Skill Design — AI-Driven API Test Generator (G9.5 Create)

- **Student ID:** `23120279`
- **Target SUT:** EShop Backend API (`api_specification.md` + `README.md` FR/SEC)
- **Self-drawn Architecture Diagram:** `hw06/agent_skill/test_generator_diagram.png` *(sinh viên tự vẽ bằng draw.io / Excalidraw — không do AI vẽ)*
- **Executable Pseudocode Prototype:** `hw06/agent_skill/test_generator_pseudocode.py`
- **Reusable Agent Skill:** `hw06/agent_skill/SKILL.md`

---

## 1. Mục tiêu & Tư duy Thiết kế

Thay vì dùng 1 prompt chung chung dễ gây bỏ sót chuyển trạng thái, trùng lặp test case và rò rỉ trạng thái giữa các request, bộ sinh test tự động được thiết kế theo **5 giai đoạn (5-Stage Pipeline)** kết hợp **Deterministic Rule Engines** (sinh ma trận Cartesian 5×5 & biên BVA chính xác bằng thuật toán) với **LLM Guided Synthesis** (sinh kịch bản ngữ nghĩa, bảo mật & schema):

1. **Stage 1 — Spec & Rule Parser:** Đọc `api_specification.md` (hoặc `eshop_openapi.yaml`) + `README.md` (FR & `SEC-01`–`SEC-07`), trích xuất: endpoint, HTTP method, path/query/body params, kiểu dữ liệu, ngưỡng BVA, sơ đồ trạng thái (State Graph), và yêu cầu xác thực/phân quyền (`auth_required`, `required_role`).
2. **Stage 2 — Multi-Strategy Test Generator (4 nhánh tách biệt):**
   - **Branch A (Domain Partitions — EP & BVA):** Tự động sinh phân hoạch hợp lệ/không hợp lệ, biên `min - 1`, `min`, `min + 1`, null/empty/missing/wrong-type.
   - **Branch B (Exhaustive State Transition Engine):** Sinh **toàn bộ tích Đề-các `S × S`** từ đồ thị trạng thái (ví dụ 5×5 = 25 cặp của FR-10) để **loại trừ hoàn toàn lỗ hổng AI bỏ sót chuyển đổi chéo giữa 2 Final States (`canceled → delivered`)**.
   - **Branch C (Security Matrix — `SEC-01`–`SEC-07` + OWASP API):** Tự động gắn các vector kiểm thử tương ứng với từng yêu cầu: thiếu/sai JWT (`SEC-02`), user thường gọi Admin (`SEC-03`), SQLi (`SEC-05`), Mass Assignment (`SEC-06`), lộ plaintext (`SEC-01`), IDOR `user_id` giả (`999999`), JWT thiếu `exp`, `alg: "none"`, `text/plain` & malformed JSON.
   - **Branch D (Schema & Invariant Validator):** Sinh JSON Schema (Ajv) cho từng mã phản hồi (`200`, `400`, `401`, `403`, `404`), danh sách trường cấm lộ (`password`, `reset_token`, `stack`) và bất biến toán học (`0 <= discount <= total`, `final >= 0`).
3. **Stage 3 — Automated Pre-Audit & Deduplicator (Quality Gate):**
   - Khử test case trùng lặp (ví dụ trùng `DP-01` với `ST-01`).
   - Tự động kiểm tra precondition cô lập dữ liệu (gắn `[SETUP]` tạo user/order/coupon mới kèm `{{run_id}}` cho mọi case stateful).
   - Xác minh tổng số test case `>= 35` và độ phủ đủ cả 4 nhánh trước khi xuất.
4. **Stage 4 — Human-in-the-Loop Audit & Extend Gate:**
   - Xuất bảng nháp để kỹ sư QA gán nhãn `VALID / INVALID / INCOMPLETE`, chỉnh sửa kỳ vọng mơ hồ và bổ sung manual edge cases (kèm ghi **AI Audit Log**).
5. **Stage 5 — Executable Exporter & Runner:**
   - Biên dịch danh sách test case đã duyệt sang **Postman Collection v2.1** (tự động chèn Collection Pre-request Script `X-Student-Id`), **Data-Driven CSV**, và **Excel Workbook (`.xlsx`)**; chạy **Newman** xuất HTML/JSON report và ánh xạ các assertion fail thành **Bug Report draft**.

---

## 2. Pseudocode

```text
ALGORITHM GenerateEShopAPITests(spec_file, requirements_file, endpoint_id, student_id):
    // Stage 1: Parse API Specification & Requirements
    spec   <- ParseEndpointSpec(spec_file, endpoint_id)
    rules  <- ParseBusinessAndSecurityRules(requirements_file, endpoint_id)
    suite  <- []

    // Stage 2A: Domain Partitions (EP + BVA)
    FOR EACH param IN spec.parameters:
        suite.extend(GenerateValidPartitions(param))
        suite.extend(GenerateInvalidTypeNullEmptyMissing(param))
        IF param.has_numeric_boundary:
            b <- param.min_threshold
            suite.extend(CreateBVATests(param, values=[b - 1, b, b + 1, 0, -1]))

    // Stage 2B: Exhaustive State Machine Transitions (prevents AI sampling blind spots)
    IF rules.has_state_machine:
        S <- rules.states                      // e.g. {pending, confirmed, shipping, delivered, canceled}
        valid_edges <- rules.valid_transitions
        FOR EACH src IN S:
            FOR EACH dst IN S:
                expected <- 200 IF (src, dst) IN valid_edges ELSE 400
                tc <- BuildStateTest(src, dst, expected, isolate_entity=TRUE)
                tc.setup_steps <- ShortestPathFromInitialState(rules.initial_state, src)
                suite.append(tc)

    // Stage 2C: Security Suite (SEC-01..SEC-07 + OWASP API)
    IF rules.auth_required:
        suite.append(TestMissingJWT(spec, expected=401))
        suite.append(TestInvalidJWT(spec, expected=403))
        suite.append(TestAlgNoneJWT(spec, expected=[401, 403]))
    IF rules.required_role == "admin":
        suite.append(TestRegularUserPrivilegeEscalation(spec, expected=403))
        suite.append(TestCrossUserBFLA_IDOR(spec, expected=403))
    IF spec.accepts_user_id_in_body:
        suite.extend(TestIDORAndUsageBypass(spec, spoofed_ids=["other_user", NULL, 999999]))
    suite.extend(TestSQLInjection(spec.string_params))
    suite.extend(TestProtocolHardening(spec, cases=["wrong_method", "text_plain", "malformed_json"]))

    // Stage 2D: Schema & Invariant Validation
    FOR EACH status_code IN spec.response_schemas:
        suite.append(BuildAjvSchemaTest(spec, status_code, forbidden_fields=["password", "reset_token", "stack"]))
    IF rules.has_math_invariants:
        suite.append(BuildInvariantTests(rules.formulas))

    // Stage 3: Pre-Audit, Isolation & Coverage Gate
    suite <- DeduplicateBySignature(suite)
    suite <- InjectStateIsolationSetup(suite, run_id_var="{{run_id}}")
    ASSERT Count(suite) >= 35 AND CoversAllFourCategories(suite)

    // Stage 4: Human Review & Audit Logging
    audited_suite <- HumanAuditAndExtend(suite)
    AppendInteractionToAIAuditLog(endpoint_id, prompt, audited_suite)

    // Stage 5: Export Postman + CSV + Excel & Execute Newman
    collection <- ExportPostmanV21(audited_suite, pre_request_header=("X-Student-Id", student_id))
    ExportExcelReport(audited_suite)
    report     <- RunNewman(collection, env="EShop_Local")
    bugs       <- GroupFailuresIntoBugDrafts(report)
    RETURN (collection, report, bugs)
```
