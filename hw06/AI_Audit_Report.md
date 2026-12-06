# AI Audit Report — HW06 API Testing

- **Student ID:** 23120279
- **Public GitHub Repository:** https://github.com/chubedan4605/HW6_API_Testing
- **Selected APIs:**
  - Pool A: `POST /api/login` (FR-02)
  - Pool B: `POST /api/apply-coupon` (FR-09)
  - Pool C: `PUT /api/admin/orders/:id/status` (FR-18 + FR-10)

**Declaration:**

> "I use AI tools for the following tasks," including: understanding assignment requirements, setting up the SUT, selecting APIs across Pools A–C, step-by-step API test case generation (domain partitions, state transitions, security, schema validation), reviewing Postman/Newman scripts, CI/CD workflow configuration, and structuring documentation. All AI outputs are reviewed, audited (`VALID`/`INVALID`/`INCOMPLETE`), corrected, and extended by the student.

---

## Interaction Log

### Interaction 03 — Confirm API Selection & Student ID
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-06 18:59 (GMT+7)
- **Prompt:** `chọn bộ api bạn đề xuất này. mssv 23120279` *(attached screenshot of selected 3 APIs table)*
- **AI Output (Summary):** Initialized `.gitignore` and `hw06/AI_Audit_Report.md`, provided public GitHub fork/remote setup instructions, and prepared the 4-step generation workflow for API 1 (`POST /api/login`).


### Interaction 04 — API 1 (`POST /api/login`) Step 1.1: Domain Partitions (EP & BVA)
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-06 22:45 (GMT+7)
- **Prompt:**
  > Dựa trên đặc tả POST /api/login trong api_specification.md và mục FR-02 trong README.md, hãy áp dụng kỹ thuật phân hoạch tương đương (EP) và phân tích giá trị biên (BVA) để thiết kế khoảng 12–15 test case cho các tham số email, password và cấu trúc request body (hợp lệ cho user/admin, sai thông tin, thiếu trường, rỗng, null, sai kiểu dữ liệu, khoảng trắng, độ dài biên). Xuất kết quả dạng bảng gồm: TC_ID, Category, Technique, Scenario, Request Body, Expected Status, Expected Result.
- **AI Output:** Generated 15 black-box test cases (`LOGIN-DP-01` to `LOGIN-DP-15`) covering valid user/admin logins, invalid credentials, email format, empty/missing/null/wrong-type fields, whitespace, case sensitivity, and length boundary. Saved in `hw06/api1_login/01_ai_generated.md` (Section 1.1).

### Interaction 05 — API 1 (`POST /api/login`) Step 1.2: State Transitions (FR-02 Lockout)
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-06 23:06 (GMT+7)
- **Prompt:**
  > Tiếp tục với POST /api/login theo mục FR-02 trong README.md, hãy dùng kỹ thuật State Transition Testing thiết kế 9 test case kiểm thử đầy đủ vòng đời khóa tài khoản: sai 1 lần (chưa khóa), sai 2 lần (chưa khóa), đăng nhập đúng sau 2 lần sai (thành công và reset bộ đếm về 0), sai 3 lần liên tiếp (bị khóa 30 giây), đăng nhập bằng mật khẩu đúng trong thời gian đang bị khóa (bị từ chối 403), đăng nhập sai trong lúc đang bị khóa, đợi hết 30 giây rồi đăng nhập đúng (mở khóa thành công), sai lại lần 1 sau khi vừa mở khóa (chưa bị khóa ngay), và kiểm tra khóa tài khoản A không ảnh hưởng tài khoản B. Xuất bảng gồm: TC_ID, Category, Technique, Precondition / State, Action / Request Body, Expected Status, Expected Result.
- **AI Output:** Generated 9 state transition test cases (`LOGIN-ST-01` to `LOGIN-ST-09`) covering failed attempt increments (1→2→3), reset on valid login, 30s lockout enforcement on valid/invalid passwords, unlock after 30s, post-unlock retry behavior, and cross-account isolation. Appended to `hw06/api1_login/01_ai_generated.md` (Section 1.2).

### Interaction 06 — API 1 (`POST /api/login`) Step 1.3: Security (`SEC-01`–`SEC-07`)
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-06 23:20 (GMT+7)
- **Prompt:**
  > Tiếp tục với POST /api/login dựa trên api_specification.md và bảng SEC-01–SEC-07 trong README.md, hãy thiết kế 9 test case bảo mật gồm: SQL Injection ở email và password (SEC-05), kiểm tra mật khẩu không lưu/không trả về dạng plaintext (SEC-01), thông báo lỗi không để lộ email có tồn tại hay không (User Enumeration), cấu trúc và chữ ký JWT token trả về (SEC-02), gửi thừa trường role: "admin" khi login, gửi sai HTTP method (GET /api/login), sai Content-Type, và payload JSON bị lỗi cú pháp (malformed JSON). Xuất theo cùng định dạng bảng.
- **AI Output:** Generated 9 security test cases (`LOGIN-SEC-01` to `LOGIN-SEC-09`) covering SQLi on email/password, plaintext password & sensitive data exposure, user enumeration, JWT integrity, role parameter pollution, HTTP method tampering, wrong Content-Type, and malformed JSON. Appended to `hw06/api1_login/01_ai_generated.md` (Section 1.3).

### Interaction 07 — API 1 (`POST /api/login`) Step 1.4: Schema Validation
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-06 23:54 (GMT+7)
- **Prompt:**
  > Hoàn tất bước sinh test case cho POST /api/login: hãy thiết kế 6 test case Schema Validation để kiểm tra chính xác định dạng JSON response, Content-Type: application/json, kiểu dữ liệu và các trường bắt buộc cho phản hồi 200 OK (message, token, user gồm id, name, email, role — không chứa trường nhạy cảm như password, reset_token), phản hồi 401 Unauthorized (error), phản hồi 403 Forbidden (error), và kiểm tra cấu trúc JWT 3 phần (header.payload.signature) có payload chứa id và role. Xuất theo cùng định dạng bảng.
- **AI Output:** Generated 6 schema validation test cases (`LOGIN-SCH-01` to `LOGIN-SCH-06`) covering `200 OK` top-level & nested `user` types, forbidden sensitive fields, JWT 3-part structure & claims, and `401`/`403` error schemas. Appended to `hw06/api1_login/01_ai_generated.md` (Section 1.4, total 39 AI-generated test cases for API 1).

### Interaction 08 — API 1 (`POST /api/login`) Step 2 & 3 Draft: Audit & Extend
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-06 23:59 (GMT+7)
- **Prompt:** `Lập sẵn bản nháp bảng Audit 39 TC + 6 TC Extend để bạn rà soát và chỉnh sửa theo ý bạn?`
- **AI Output:** Created draft human-audit review (`hw06/api1_login/02_audit.md`: 24 VALID, 13 INCOMPLETE, 2 INVALID with corrections) and 6 extended test cases (`hw06/api1_login/03_extend.md`: `LOGIN-EXT-01` to `LOGIN-EXT-06` covering exact `+1` increment, 31s lockout boundary, multi-switch counter reset, JWT `exp`, JWT `alg:none`, and password case-sensitivity/admin sensitive data exposure) for student review and editing.

### Interaction 09 — API 2 (`POST /api/apply-coupon`) Step 2.1: Domain Partitions (EP, BVA & Decision Table)
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 00:25 (GMT+7)
- **Prompt:**
  > Dựa trên đặc tả POST /api/apply-coupon trong api_specification.md và mục FR-09 (5 điều kiện C1–C5, công thức percent/fixed và 4 mã mẫu SAVE10, BIGBUY, VIP100, EXPIRED) trong README.md, hãy áp dụng EP, BVA và Decision Table để thiết kế 14 test case cho các tham số code, total_amount, user_id và request body: áp dụng thành công cho từng loại percent và fixed, kiểm tra biên ngưỡng min_order_amount (299999, 300000, 300001 với SAVE10 và 499999, 500000, 500001 với BIGBUY), mã không tồn tại, mã rỗng/thiếu code, total_amount bằng 0 / âm / chuỗi / thiếu, và body rỗng {}. Xuất bảng gồm: TC_ID, Category, Technique, Precondition / State, Action / Request Body, Expected Status, Expected Result.
- **AI Output:** Generated 14 black-box test cases (`COUPON-DP-01` to `COUPON-DP-14`) covering `percent` and `fixed` coupon application, exact BVA around `min_order_amount` for `SAVE10` and `BIGBUY`, non-existent/empty/missing `code`, zero/negative/wrong-type `total_amount`, and empty JSON body. Saved to `hw06/api2_coupon/01_ai_generated.md` (Section 2.1).

### Interaction 10 — API 2 (`POST /api/apply-coupon`) Step 2.2: State Transitions & Usage Lifecycle
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 00:26 (GMT+7)
- **Prompt:**
  > Tiếp tục với POST /api/apply-coupon theo FR-09 trong README.md, hãy thiết kế 8 test case State Transition cho vòng đời sử dụng mã giảm giá: mã SAVE10 (max_uses_per_user = 1) khi user chưa dùng (0 → hợp lệ) và sau khi đã dùng 1 lần (1 → từ chối vượt giới hạn), mã VIP100 (max_uses_per_user = 2) ở lần dùng thứ 1 (hợp lệ), lần dùng thứ 2 (hợp lệ) và lần dùng thứ 3 (từ chối), kiểm tra cô lập lượt dùng giữa User A (đã hết lượt) và User B (vẫn dùng được), mã đã hết hạn (EXPIRED), và mã bị xóa/vô hiệu hóa (is_active = 0). Xuất theo cùng định dạng bảng.
- **AI Output:** Generated 8 state transition test cases (`COUPON-ST-01` to `COUPON-ST-08`) covering single-use (`SAVE10`), multi-use (`VIP100`), per-user usage isolation, expired coupon (`EXPIRED`), and deleted/deactivated coupon. Appended to `hw06/api2_coupon/01_ai_generated.md` (Section 2.2).

### Interaction 11 — API 2 (`POST /api/apply-coupon`) Step 2.3: Security (`SEC-02`, `SEC-05`, IDOR & Abuse)
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 00:26 (GMT+7)
- **Prompt:**
  > Tiếp tục với POST /api/apply-coupon dựa trên api_specification.md, FR-09 (đặc biệt điều kiện C4) và SEC-01–SEC-07 trong README.md, hãy thiết kế 10 test case bảo mật gồm: gọi API không kèm JWT Token (vi phạm C4 & SEC-02), JWT sai chữ ký/hỏng định dạng, IDOR truyền user_id của user khác để né giới hạn max_uses_per_user, bỏ trống/null user_id để né kiểm tra C5, SQL Injection trong code (SEC-05), SQL Injection trong user_id, gửi total_amount âm hoặc lớn bất thường, sai HTTP method (GET /api/apply-coupon), sai Content-Type, và malformed JSON. Xuất theo cùng định dạng bảng.
- **AI Output:** Generated 10 security test cases (`COUPON-SEC-01` to `COUPON-SEC-10`) covering missing/invalid JWT (C4 & `SEC-02`), IDOR `user_id` spoofing & C5 bypass via omitted `user_id`, SQLi in `code`/`user_id`, numeric abuse, HTTP method tampering, wrong Content-Type, and malformed JSON. Appended to `hw06/api2_coupon/01_ai_generated.md` (Section 2.3).

### Interaction 12 — API 2 (`POST /api/apply-coupon`) Step 2.4 Schema & Draft Audit/Extend
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 00:26 (GMT+7)
- **Prompt:**
  > Hoàn tất bước sinh test case cho POST /api/apply-coupon: hãy thiết kế 6 test case Schema & Calculation Validation để kiểm tra Content-Type: application/json, cấu trúc JSON đầy đủ cho phản hồi 200 OK (success, coupon_id, discount_amount, final_amount, message), xác minh chính xác công thức toán học cho loại percent (SAVE10 giảm 10% trên 500000 → discount_amount = 50000, final_amount = 450000), xác minh công thức cho loại fixed (BIGBUY giảm 50000 trên 500000 → final_amount = 450000), ràng buộc toán học 0 <= discount_amount <= total_amount và final_amount === total_amount - discount_amount, cùng schema lỗi 400 và 404 (error). Xuất theo cùng định dạng bảng.
- **AI Output:** Generated 6 schema & formula validation test cases (`COUPON-SCH-01` to `COUPON-SCH-06`, total 38 AI-generated test cases in `hw06/api2_coupon/01_ai_generated.md`), plus prepared draft Human Audit (`hw06/api2_coupon/02_audit.md`: 26 VALID, 10 INCOMPLETE, 2 INVALID) and 6 manual Extend test cases (`hw06/api2_coupon/03_extend.md`: `COUPON-EXT-01` to `COUPON-EXT-06`) per agreed workflow.

### Interaction 11 — API 2 (`POST /api/apply-coupon`) Step 2.3: Security (`SEC-02`, `SEC-05`, IDOR & Abuse)
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 00:26 (GMT+7)
- **Prompt:**
  > Tiếp tục với POST /api/apply-coupon dựa trên api_specification.md, FR-09 (đặc biệt điều kiện C4) và SEC-01–SEC-07 trong README.md, hãy thiết kế 10 test case bảo mật gồm: gọi API không kèm JWT Token (vi phạm C4 & SEC-02), JWT sai chữ ký/hỏng định dạng, IDOR truyền user_id của user khác để né giới hạn max_uses_per_user, bỏ trống/null user_id để né kiểm tra C5, SQL Injection trong code (SEC-05), SQL Injection trong user_id, gửi total_amount âm hoặc lớn bất thường, sai HTTP method (GET /api/apply-coupon), sai Content-Type, và malformed JSON. Xuất theo cùng định dạng bảng.
- **AI Output:** Generated 10 security test cases (`COUPON-SEC-01` to `COUPON-SEC-10`) covering missing/invalid JWT (C4 & `SEC-02`), IDOR `user_id` spoofing & C5 bypass via omitted `user_id`, SQLi in `code`/`user_id`, numeric abuse, HTTP method tampering, wrong Content-Type, and malformed JSON. Appended to `hw06/api2_coupon/01_ai_generated.md` (Section 2.3).

### Interaction 12 — API 2 (`POST /api/apply-coupon`) Step 2.4 Schema & Draft Audit/Extend
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 00:26 (GMT+7)
- **Prompt:**
  > Hoàn tất bước sinh test case cho POST /api/apply-coupon: hãy thiết kế 6 test case Schema & Calculation Validation để kiểm tra Content-Type: application/json, cấu trúc JSON đầy đủ cho phản hồi 200 OK (success, coupon_id, discount_amount, final_amount, message), xác minh chính xác công thức toán học cho loại percent (SAVE10 giảm 10% trên 500000 → discount_amount = 50000, final_amount = 450000), xác minh công thức cho loại fixed (BIGBUY giảm 50000 trên 500000 → final_amount = 450000), ràng buộc toán học 0 <= discount_amount <= total_amount và final_amount === total_amount - discount_amount, cùng schema lỗi 400 và 404 (error). Xuất theo cùng định dạng bảng.
- **AI Output:** Generated 6 schema & formula validation test cases (`COUPON-SCH-01` to `COUPON-SCH-06`, total 38 AI-generated test cases in `hw06/api2_coupon/01_ai_generated.md`), plus prepared draft Human Audit (`hw06/api2_coupon/02_audit.md`: 26 VALID, 10 INCOMPLETE, 2 INVALID) and 6 manual Extend test cases (`hw06/api2_coupon/03_extend.md`: `COUPON-EXT-01` to `COUPON-EXT-06`) per agreed workflow.

### Interaction 13 — API 3 (`PUT /api/admin/orders/:id/status`) Step 3.1: Domain Partitions (EP & BVA)
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 00:37 (GMT+7)
- **Prompt:**
  > Dựa trên đặc tả PUT /api/admin/orders/:id/status trong api_specification.md và mục FR-10, FR-18 trong README.md, hãy áp dụng EP và BVA để thiết kế 11 test case kiểm thử tham số path :id và request body status: id hợp lệ với chuyển đổi đúng, id không tồn tại (999999), id = 0, id âm (-1), id là chuỗi ký tự (abc), status không thuộc danh sách 5 trạng thái hợp lệ ("processing"), status viết hoa ("CONFIRMED"), status rỗng (""), thiếu trường status, status là null hoặc sai kiểu (123), và body rỗng {}. Xuất bảng gồm: TC_ID, Category, Technique, Precondition / State, Action / Request Body, Expected Status, Expected Result.
- **AI Output:** Generated 11 domain partition test cases (`ORDER-DP-01` to `ORDER-DP-11`) covering `:id` boundaries (valid, non-existent, 0, negative, string) and `status` validation (invalid enum, uppercase, empty, missing, null/number, empty body). Saved to `hw06/api3_order_status/01_ai_generated.md` (Section 3.1).

### Interaction 14 — API 3 (`PUT /api/admin/orders/:id/status`) Step 3.2: State Transitions (FR-10)
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 00:37 (GMT+7)
- **Prompt:**
  > Tiếp tục với PUT /api/admin/orders/:id/status theo sơ đồ Order State Machine ở mục FR-10 trong README.md (pending → confirmed → shipping → delivered, hủy từ pending/confirmed sang canceled, trạng thái kết thúc delivered và canceled), hãy thiết kế 15 test case State Transition gồm: 5 chuyển đổi hợp lệ (pending→confirmed, pending→canceled, confirmed→shipping, confirmed→canceled, shipping→delivered) và 10 chuyển đổi không hợp lệ đại diện (nhảy cóc pending→shipping, pending→delivered, confirmed→delivered; đi lùi confirmed→pending, shipping→confirmed, shipping→pending; tự lặp pending→pending; thoát khỏi Final State delivered→shipping, delivered→pending, canceled→confirmed). Xuất theo cùng định dạng bảng.
- **AI Output:** Generated 15 state transition test cases (`ORDER-ST-01` to `ORDER-ST-15`) covering all 5 valid FR-10 transitions and 10 representative invalid transitions (skipping states, backward transitions, self-loop, and exiting final states). Appended to `hw06/api3_order_status/01_ai_generated.md` (Section 3.2).

### Interaction 15 — API 3 (`PUT /api/admin/orders/:id/status`) Step 3.3: Security (`SEC-02`, `SEC-03`, `SEC-05`)
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 00:37 (GMT+7)
- **Prompt:**
  > Tiếp tục với PUT /api/admin/orders/:id/status dựa trên FR-12, FR-18 và bảng SEC-01–SEC-07 trong README.md, hãy thiết kế 8 test case bảo mật gồm: gọi API không có JWT Token (SEC-02), JWT sai chữ ký/hết hạn (SEC-02), tài khoản User thường (role = "user") gọi API Admin để leo thang đặc quyền (SEC-03 & FR-12), SQL Injection trong path :id (SEC-05), SQL Injection trong body status (SEC-05), sai HTTP method (POST hoặc DELETE /api/admin/orders/:id/status), sai Content-Type: text/plain, và malformed JSON payload. Xuất theo cùng định dạng bảng.
- **AI Output:** Generated 8 security test cases (`ORDER-SEC-01` to `ORDER-SEC-08`) covering missing/invalid JWT, role escalation by regular user (`SEC-03`), SQLi in `:id` and `status`, HTTP method tampering, wrong Content-Type, and malformed JSON. Appended to `hw06/api3_order_status/01_ai_generated.md` (Section 3.3).

### Interaction 16 — API 3 (`PUT /api/admin/orders/:id/status`) Step 3.4 Schema & Draft Audit/Extend
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 00:37 (GMT+7)
- **Prompt:**
  > Hoàn tất bước sinh test case cho PUT /api/admin/orders/:id/status: hãy thiết kế 5 test case Schema Validation để kiểm tra Content-Type: application/json, cấu trúc và kiểu dữ liệu JSON response cho các phản hồi 200 OK (message), 400 Bad Request (error khi chuyển trạng thái sai), 401 Unauthorized (error), 403 Forbidden (error), và 404 Not Found (error khi đơn hàng không tồn tại), đảm bảo không rò rỉ stack trace hay thông tin nội bộ. Xuất theo cùng định dạng bảng.
- **AI Output:** Generated 5 schema validation test cases (`ORDER-SCH-01` to `ORDER-SCH-05`, total 39 AI-generated test cases in `hw06/api3_order_status/01_ai_generated.md`), plus prepared draft Human Audit (`hw06/api3_order_status/02_audit.md`: 22 VALID, 16 INCOMPLETE — notably catching that seeded DB has no pre-existing orders — and 1 INVALID duplicate) and 6 manual Extend test cases (`hw06/api3_order_status/03_extend.md`: `ORDER-EXT-01` to `ORDER-EXT-06`, including the critical cross-final-state `canceled → delivered` transition).

### Interaction 14 — API 3 (`PUT /api/admin/orders/:id/status`) Step 3.2: State Transitions (FR-10)
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 00:37 (GMT+7)
- **Prompt:**
  > Tiếp tục với PUT /api/admin/orders/:id/status theo sơ đồ Order State Machine ở mục FR-10 trong README.md (pending → confirmed → shipping → delivered, hủy từ pending/confirmed sang canceled, trạng thái kết thúc delivered và canceled), hãy thiết kế 15 test case State Transition gồm: 5 chuyển đổi hợp lệ (pending→confirmed, pending→canceled, confirmed→shipping, confirmed→canceled, shipping→delivered) và 10 chuyển đổi không hợp lệ đại diện (nhảy cóc pending→shipping, pending→delivered, confirmed→delivered; đi lùi confirmed→pending, shipping→confirmed, shipping→pending; tự lặp pending→pending; thoát khỏi Final State delivered→shipping, delivered→pending, canceled→confirmed). Xuất theo cùng định dạng bảng.
- **AI Output:** Generated 15 state transition test cases (`ORDER-ST-01` to `ORDER-ST-15`) covering all 5 valid FR-10 transitions and 10 representative invalid transitions (skipping states, backward transitions, self-loop, and exiting final states). Appended to `hw06/api3_order_status/01_ai_generated.md` (Section 3.2).

### Interaction 15 — API 3 (`PUT /api/admin/orders/:id/status`) Step 3.3: Security (`SEC-02`, `SEC-03`, `SEC-05`)
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 00:37 (GMT+7)
- **Prompt:**
  > Tiếp tục với PUT /api/admin/orders/:id/status dựa trên FR-12, FR-18 và bảng SEC-01–SEC-07 trong README.md, hãy thiết kế 8 test case bảo mật gồm: gọi API không có JWT Token (SEC-02), JWT sai chữ ký/hết hạn (SEC-02), tài khoản User thường (role = "user") gọi API Admin để leo thang đặc quyền (SEC-03 & FR-12), SQL Injection trong path :id (SEC-05), SQL Injection trong body status (SEC-05), sai HTTP method (POST hoặc DELETE /api/admin/orders/:id/status), sai Content-Type: text/plain, và malformed JSON payload. Xuất theo cùng định dạng bảng.
- **AI Output:** Generated 8 security test cases (`ORDER-SEC-01` to `ORDER-SEC-08`) covering missing/invalid JWT, role escalation by regular user (`SEC-03`), SQLi in `:id` and `status`, HTTP method tampering, wrong Content-Type, and malformed JSON. Appended to `hw06/api3_order_status/01_ai_generated.md` (Section 3.3).

### Interaction 16 — API 3 (`PUT /api/admin/orders/:id/status`) Step 3.4 Schema & Draft Audit/Extend
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 00:37 (GMT+7)
- **Prompt:**
  > Hoàn tất bước sinh test case cho PUT /api/admin/orders/:id/status: hãy thiết kế 5 test case Schema Validation để kiểm tra Content-Type: application/json, cấu trúc và kiểu dữ liệu JSON response cho các phản hồi 200 OK (message), 400 Bad Request (error khi chuyển trạng thái sai), 401 Unauthorized (error), 403 Forbidden (error), và 404 Not Found (error khi đơn hàng không tồn tại), đảm bảo không rò rỉ stack trace hay thông tin nội bộ. Xuất theo cùng định dạng bảng.
- **AI Output:** Generated 5 schema validation test cases (`ORDER-SCH-01` to `ORDER-SCH-05`, total 39 AI-generated test cases in `hw06/api3_order_status/01_ai_generated.md`), plus prepared draft Human Audit (`hw06/api3_order_status/02_audit.md`: 22 VALID, 16 INCOMPLETE — notably catching that seeded DB has no pre-existing orders — and 1 INVALID duplicate) and 6 manual Extend test cases (`hw06/api3_order_status/03_extend.md`: `ORDER-EXT-01` to `ORDER-EXT-06`, including the critical cross-final-state `canceled → delivered` transition).

### Interaction 17 — Execute Setup: Postman Collections, Environments, Data-Driven CSV & Excel Workbook
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 00:46 (GMT+7)
- **Prompt:** `làm bước Execute`
- **AI Output:** Created builder scripts `hw06/scripts/build_postman_collection.py` and `hw06/scripts/build_excel.py`, generating:
  - `hw06/postman/EShop_HW06_23120279.postman_collection.json` (196 requests covering all 134 unique test cases across 3 APIs + isolated `[SETUP]` steps, collection-level Pre-request Script injecting `X-Student-Id: 23120279` + Console log, Ajv JSON Schema assertions).
  - `hw06/postman/EShop_DataDriven_23120279.postman_collection.json` + `hw06/postman/data/coupon_bva_data.csv` (10 CSV iterations).
  - `hw06/postman/EShop_Local.postman_environment.json` & `hw06/postman/EShop_CI.postman_environment.json`.
  - `hw06/HW06_TestCases_23120279.xlsx` (4 styled sheets: Summary + 3 API sheets, auto-syncing with Newman JSON export).

### Interaction 18 — Real Newman Result Analysis, Bug Report & GitHub Actions CI/CD Setup
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 02:00 (GMT+7)
- **Prompt:** *(Uploaded Postman Collection Runner screenshot `postman_datadriven.jpg` and completed Newman run)*
- **AI Output:** Saved `hw06/screenshots/postman_datadriven.jpg`, synced all 134 real Newman execution results into `hw06/HW06_TestCases_23120279.xlsx` (88 PASS, 46 FAIL, 0 script/setup errors), compiled 12 genuine bugs in `hw06/Bug_Report.md` (including AI-missed bugs `BUG-04`, `BUG-10`, `BUG-12`), and built the GitHub Actions CI/CD workflow (`.github/workflows/api-tests.yml`) plus 2-mode CI collection generator (`hw06/scripts/build_ci_collection.py`).

### Interaction 19 — CI/CD Report, Agent Skill (Pseudocode + Reusable Skill) & OpenAPI Conversion + Audit
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 02:41 (GMT+7)
- **Prompt:** *(Uploaded GitHub Actions Run #2 1-fail screenshot `ci_fail.png` and URL `https://github.com/chubedan4605/HW6_API_Testing/actions/runs/47692891249/job/146219184836`)*
- **AI Output:** Saved `hw06/screenshots/ci_fail.png`, created `hw06/CICD_Report.md` documenting both commits (`08244f0` all-passing & `2bc1296` 1-failing `ORDER-EXT-01/BUG-12`), designed the 5-stage AI-driven API Test Generator (`hw06/agent_skill/pseudocode.md`, runnable prototype `test_generator_pseudocode.py`, reusable `SKILL.md` — leaving the architecture diagram to be self-drawn by the student per Section 11 Anti-AI-Cheat rules), and converted + audited `hw06/openapi/eshop_openapi.yaml` & `openapi_audit.md`.

### Interaction 20 — Final Reports (Main Report, AI Critique, README, PDF & Zip Builder)
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-07 02:45 (GMT+7)
- **Prompt:** *(Continuation of HW06 final documentation & packaging)*
- **AI Output:** Created `hw06/AI_Critique.md` (verified 200–300 words), `hw06/HW06_Main_Report_23120279.md`, `hw06/README.md` (with Section 15 Self-Assessment Table & Test Summary Report), and `hw06/scripts/export_pdfs_and_zip.py` to export `git_commit_log.txt`, render PDFs via headless browser, validate all required Section 14 deliverables, and package `23120279_HW06_AI_API_<Grade>.zip`.
