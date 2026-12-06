# HW06 – API Testing Report (EShop SUT)

- **Student ID:** `23120279`
- **Course:** Software Testing (KTPM) — HW06-AI
- **SUT:** EShop Backend API (`http://localhost:3000`)
- **Public GitHub Repository:** https://github.com/chubedan4605/HW6_API_Testing
- **GitHub Issues (Bug Reports):** https://github.com/chubedan4605/HW6_API_Testing/issues
- **Date:** 2026-12-07

---

## 1. Selected APIs (Pools A, B, C)

| Pool | Selected API | Feature Spec | Lý do lựa chọn |
| :--- | :--- | :--- | :--- |
| **Pool A** | `POST /api/login` | **FR-02** (Đăng nhập & Khóa tài khoản) | Phủ đủ 4 trụ cột: phân hoạch `email`/`password`, state machine khóa tài khoản 30s sau 3 lần sai, bảo mật `SEC-01`/`SEC-02`/`SEC-05`, và JSON/JWT schema. |
| **Pool B** | `POST /api/apply-coupon` | **FR-09** (Mã giảm giá) | Có 5 điều kiện C1–C5 và 2 công thức `percent`/`fixed` → giàu phân hoạch BVA/Decision Table, vòng đời lượt dùng và lỗi bảo mật `SEC-02`/IDOR. |
| **Pool C** | `PUT /api/admin/orders/:id/status` | **FR-18 + FR-10** (Quản lý trạng thái đơn hàng — Admin) | Khớp trọng tâm Order State Machine (`pending → confirmed → shipping → delivered`, hủy & 2 Final States) kết hợp kiểm soát truy cập Admin (`FR-12`, `SEC-03`). |

---

## 2. Testing Pipeline Summary (Generate → Audit → Extend → Execute → Bugs)

Quy trình được thực hiện theo chiến lược **AI-First từng bước** (mỗi API tách riêng 4 lượt prompt theo đúng 4 kỹ thuật: *Domain Partitions → State Transitions → Security → Schema Validation*, không dùng 1 prompt chung chung), sau đó rà soát thủ công (`VALID` / `INVALID` / `INCOMPLETE`), tự mở rộng thêm 6 test case/API, thực thi trên **Postman + Newman** với header bắt buộc `X-Student-Id: 23120279`, và ghi nhận commit Git riêng cho từng giai đoạn.

### 2.1 Thống kê tổng hợp toàn bộ 3 API

| API | AI Generated | Audit (`VALID` / `INCOMPLETE` / `INVALID`) | Manual Extend | Total TCs | Executed | Passed | Failed | Genuine Bugs |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **API 1:** `POST /api/login` | 39 | 24 / 13 / 2 | 6 | 45 | 45 | 24 | 21 | 5 (`BUG-01`–`05`) |
| **API 2:** `POST /api/apply-coupon` | 38 | 26 / 10 / 2 | 6 | 44 | 44 | 24 | 20 | 5 (`BUG-06`–`10`) |
| **API 3:** `PUT /api/admin/orders/:id/status` | 39 | 22 / 16 / 1 | 6 | 45 | 45 | 40 | 5 | 2 (`BUG-11`–`12`) |
| **Tổng cộng** | **116** | **72 / 39 / 5** | **18** | **134** | **134** | **88** | **46** | **12** |

> *Chi tiết từng test case, kết quả Audit, lý do AI bỏ sót và kết quả chạy Newman thực tế được lưu đầy đủ trong `hw06/HW06_TestCases_23120279.xlsx` và các file Markdown trong `hw06/api1_login/`, `hw06/api2_coupon/`, `hw06/api3_order_status/`.*

### 2.2 Tóm tắt kết quả từng API

#### API 1 — `POST /api/login` (FR-02)
- **Generate (39 TC):** 15 Domain Partitions, 9 State Transitions, 9 Security, 6 Schema Validation (`hw06/api1_login/01_ai_generated.md`).
- **Audit (`24 VALID`, `13 INCOMPLETE`, `2 INVALID`):** Loại trừ suy đoán ngoài đặc tả (`LOGIN-DP-14` email case-insensitive, `LOGIN-ST-08` reset counter sau 30s khi vẫn sai), sửa lỗi dùng chung `test@eshop.com` gây nhiễu trạng thái khóa bằng cách đăng ký user test cô lập qua `POST /api/register` kèm `{{run_id}}`, tách rõ các test case gộp 2 bước (`LOGIN-SEC-03`, `04`, `05`).
- **Extend (+6 TC):** Xác minh bước nhảy `+1` (`LOGIN-EXT-01`), biên thời gian thực `t = 31s` (`LOGIN-EXT-02`), reset đa chu kỳ `F→F→S→F→F→S` (`LOGIN-EXT-03`), kiểm tra claim `exp` của JWT (`LOGIN-EXT-04`), tấn công `alg: "none"` (`LOGIN-EXT-05`), và phân biệt hoa/thường mật khẩu + kiểm tra lộ mật khẩu Admin (`LOGIN-EXT-06`).
- **Execute & Bugs (24 PASS / 21 FAIL — 5 Bugs):** Phát hiện `login_attempts` cộng `+2` khóa sớm sau 2 lần sai (`BUG-01`), khóa 180s thay vì 30s (`BUG-02`), lộ mật khẩu plaintext trong response `user` (`BUG-03`), **JWT không có `exp` (`BUG-04` — AI sót)**, và thiếu validation `400` / crash `500` với `text/plain` / lộ HTML stack trace (`BUG-05`).

#### API 2 — `POST /api/apply-coupon` (FR-09)
- **Generate (38 TC):** 14 Domain/BVA/Decision Table, 8 State Transitions, 10 Security, 6 Schema & Formula (`hw06/api2_coupon/01_ai_generated.md`).
- **Audit (`26 VALID`, `10 INCOMPLETE`, `2 INVALID`):** Bổ sung chuỗi setup ghi nhận lượt dùng qua `POST /api/coupon-usage`, tách các case gộp nhiều biến thể, chỉnh sửa `COUPON-SEC-06` (phát hiện `"1 OR 1=1"` vẫn có thể bypass C5 nếu chạy trên user đã hết lượt) và `COUPON-SEC-07` (gộp 2 input trái kỳ vọng).
- **Extend (+6 TC):** Kiểm tra `fixed` discount > tổng đơn chống âm tiền (`COUPON-EXT-01`), ưu tiên lỗi khi đồng thời vi phạm C2+C3 (`COUPON-EXT-02`), case/whitespace mã (`COUPON-EXT-03`), idempotency preview (`COUPON-EXT-04`), đa hệ số `percent` 1%/25% (`COUPON-EXT-05`), và vượt giới hạn C5 bằng `user_id` ảo `999999` (`COUPON-EXT-06`).
- **Execute & Bugs (24 PASS / 20 FAIL — 5 Bugs):** Phát hiện công thức `percent` sai `total * (1 - discount_value)` gây âm `-4,500,000` và tăng giá 10 lần (`BUG-06`), lỗi biên `>` thay vì `>=` (`BUG-07`), thiếu JWT auth vi phạm C4 & `SEC-02` (`BUG-08`), IDOR & bypass C5 qua `user_id` giả/bỏ trống (`BUG-09`), và **`final_amount` âm `-300,000` + sai thứ tự báo lỗi hết hạn (`BUG-10` — AI sót)**.

#### API 3 — `PUT /api/admin/orders/:id/status` (FR-18 + FR-10)
- **Generate (39 TC):** 11 Domain Partitions, 15 State Transitions đại diện, 8 Security, 5 Schema (`hw06/api3_order_status/01_ai_generated.md`).
- **Audit (`22 VALID`, `16 INCOMPLETE`, `1 INVALID`):** Phát hiện `ORDER-DP-01` trùng hoàn toàn `ORDER-ST-01`, và phát hiện quan trọng rằng `backend/database.js` **không seed sẵn đơn hàng nào** → bổ sung chuỗi setup `POST /api/checkout` cô lập cho từng nhóm chuyển trạng thái.
- **Extend (+6 TC):** Chuyển đổi chéo giữa 2 Final States **`canceled → delivered`** (`ORDER-EXT-01`) và `delivered → canceled` (`ORDER-EXT-02`), hủy khi đang `shipping` (`ORDER-EXT-03`), self-loop trên 2 Final States (`ORDER-EXT-04`), tấn công chéo User B hủy đơn User A qua API Admin (`ORDER-EXT-05`), và hậu kiểm persistence trong CSDL (`ORDER-EXT-06`).
- **Execute & Bugs (40 PASS / 5 FAIL — 2 Major Bugs):** Phát hiện thiếu kiểm tra `role === 'admin'` (`SEC-03` / FR-12) khiến User B hủy được đơn của User A (`BUG-11`), và lỗi nghiêm trọng **AI bỏ sót 100%**: cho phép chuyển từ Final State **`canceled → delivered`** (`BUG-12`, làm sai lệch doanh thu Dashboard FR-13).

---

## 3. Postman Features Used & Execution Evidence

Toàn bộ bộ test sử dụng đầy đủ các tính năng Postman + Newman sau:

1. **Workspace:** `HW06_EShop_23120279` tổ chức tách biệt toàn bộ collections, environments và mock server.
2. **Collections & Folders:** `EShop_HW06_23120279_Full_Spec_Suite` (196 requests, chia thư mục `00_Setup` và 3 API × 5 nhóm kỹ thuật), `EShop_HW06_23120279_DataDriven_Coupon` (Data-Driven CSV), và `EShop_HW06_23120279_CI_Regression` (CI/CD GitHub Actions).
3. **Environments & Variables:** 2 Environment riêng (`EShop Local` trỏ `http://localhost:3000`, `EShop CI` trỏ `http://127.0.0.1:3000`) cùng Collection Variables động (`student_id`, `run_id`, `admin_token`, `user_token`, dynamic order/coupon/user IDs).
4. **Collection-level Pre-request Script & Postman Console:** Tự động gắn header bắt buộc **`X-Student-Id: 23120279`** cho 100% request và ghi log `[HW06]` ra Postman Console.
5. **Test Scripts & Ajv JSON Schema Validation:** 320 assertions sử dụng `pm.test`, `pm.expect` và `pm.response.to.have.jsonSchema(...)` + tự giải mã Base64URL kiểm tra JWT claims.
6. **Data-Driven Testing (Collection Runner + CSV):** Chạy 10 iterations từ `hw06/postman/data/coupon_bva_data.csv` (11 Passed, 5 Failed bắt trực tiếp `BUG-06` và `BUG-07`).
7. **Mock Server:** Tạo Local Mock Server `EShop_Mock_23120279` chạy trên cổng `3001` mô phỏng phản hồi đúng đặc tả FR-09 (`POST /api/apply-coupon` trả `200 OK`, `discount_amount: 50000`, `final_amount: 450000`).
8. **Newman CLI & HTML Reports (`newman-reporter-htmlextra`):** Xuất báo cáo đầy đủ `hw06/reports/newman_report.html` (196 requests, 320 assertions, 0 script errors, hostname `localhost:3000`) và `hw06/reports/newman_datadriven_report.html`.

### Bằng chứng thực thi (Anti-AI-Cheat & Postman Features)

**1. Postman Console chứng minh header `X-Student-Id: 23120279` (kèm lộ `password` plaintext của `BUG-03`):**

![Postman Console X-Student-Id 23120279](screenshots/postman_console_student_id.jpg)

**2. Postman Collection Runner Data-Driven với `coupon_bva_data.csv` (10 iterations, bắt `BUG-07` tại `DD-02`):**

![Postman Data-Driven Runner](screenshots/postman_datadriven.jpg)

**3. Postman Local Mock Server (`EShop_Mock_23120279` trên `localhost:3001`):**

![Postman Mock Server](screenshots/postman_mock_server.png)

---

## 4. Bug Report Summary (12 Genuine Bugs)

Chi tiết đầy đủ các bước tái hiện, kết quả kỳ vọng/thực tế và ảnh minh chứng được trình bày tại **`hw06/Bug_Report.md`** và đăng trên trang GitHub Issues: https://github.com/chubedan4605/HW6_API_Testing/issues.

| Bug ID | API | Severity | AI Missed? | Issue | Mô tả ngắn |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `BUG-01` | `POST /api/login` | High | Một phần | [#1](https://github.com/chubedan4605/HW6_API_Testing/issues/1) | `login_attempts` tăng `+2` thay vì `+1`, khóa sớm ở lần sai 2 |
| `BUG-02` | `POST /api/login` | High | Một phần | [#2](https://github.com/chubedan4605/HW6_API_Testing/issues/2) | Thời lượng khóa là 180s thay vì 30s (FR-02) |
| `BUG-03` | `POST /api/login` | Critical | Không | [#3](https://github.com/chubedan4605/HW6_API_Testing/issues/3) | Trả về `password` plaintext và trường nội bộ trong `user` (`SEC-01`) |
| `BUG-04` | `POST /api/login` | Medium | **Có** | [#4](https://github.com/chubedan4605/HW6_API_Testing/issues/4) | JWT không có claim `exp` (token sống vĩnh viễn) |
| `BUG-05` | `POST /api/login` (+ all) | Medium | Không | [#5](https://github.com/chubedan4605/HW6_API_Testing/issues/5) | Thiếu validation `400`, crash `500` với `text/plain`, lộ HTML stack trace |
| `BUG-06` | `POST /api/apply-coupon` | Critical | Không | [#6](https://github.com/chubedan4605/HW6_API_Testing/issues/6) | Công thức `percent` sai `total * (1 - value)` gây âm tiền & tăng giá 10× |
| `BUG-07` | `POST /api/apply-coupon` | High | Không | [#7](https://github.com/chubedan4605/HW6_API_Testing/issues/7) | Lỗi biên BVA `>` thay vì `>=` tại `min_order_amount` (FR-09 C3) |
| `BUG-08` | `POST /api/apply-coupon` | Critical | Không | [#8](https://github.com/chubedan4605/HW6_API_Testing/issues/8) | Thiếu xác thực JWT (`SEC-02`, FR-09 C4) |
| `BUG-09` | `POST /api/apply-coupon` | Critical | Một phần | [#9](https://github.com/chubedan4605/HW6_API_Testing/issues/9) | IDOR & vượt giới hạn C5 khi giả mạo `user_id` (`999999`) hoặc bỏ trống |
| `BUG-10` | `POST /api/apply-coupon` | Medium | **Có** | [#10](https://github.com/chubedan4605/HW6_API_Testing/issues/10) | `final_amount` âm khi `fixed` > tổng đơn; báo sai ưu tiên khi hết hạn + dưới ngưỡng |
| `BUG-11` | `PUT /api/admin/orders/:id/status` | Critical | Một phần | [#11](https://github.com/chubedan4605/HW6_API_Testing/issues/11) | Thiếu check `role === 'admin'` (`SEC-03`), User B hủy được đơn User A |
| `BUG-12` | `PUT /api/admin/orders/:id/status` | Critical | **Có** | [#12](https://github.com/chubedan4605/HW6_API_Testing/issues/12) | Cho phép chuyển Final State `canceled → delivered` (vi phạm FR-10 & FR-13) |

![Trang GitHub Issues — 12 Genuine Bugs](screenshots/issues/github_issues_page.jpg)

---

## 5. CI/CD Integration Summary

Pipeline GitHub Actions (`.github/workflows/api-tests.yml`) tự động dựng Node.js 20, khởi chạy `backend/server.js` trên `127.0.0.1:3000`, chạy Newman với `X-Student-Id: 23120279` và upload HTML report artifact. Chi tiết đầy đủ nằm tại **`hw06/CICD_Report.md`**.

- **Sample Commit #1 (ALL PASS):** [`08244f0`](https://github.com/chubedan4605/HW6_API_Testing/commit/08244f0156dc034f12830cac26def689ef266bd1) — Run: https://github.com/chubedan4605/HW6_API_Testing/actions/runs/47692691810 (**Success**, 20/20 requests pass, 0 failed assertions, 21s).
- **Sample Commit #2 (1 FAIL — `ORDER-EXT-01 / BUG-12`):** [`2bc1296`](https://github.com/chubedan4605/HW6_API_Testing/commit/2bc12960542c8ee3c2b4cb872fec9621c50fbf72) — Run: https://github.com/chubedan4605/HW6_API_Testing/actions/runs/47692891249/job/146219184836 (**Failed**, 33 assertions executed, **1 failed**: `expected 400 but got 200` cho `canceled → delivered`).

![CI/CD Run 1 All Pass](screenshots/ci_pass.png)

![CI/CD Run 2 Fail 1 Case](screenshots/ci_fail.png)

---

## 6. Agent Skill (AI-Driven API Test Generator — G9.5) & OpenAPI Conversion

- **Thiết kế 5 giai đoạn (`hw06/agent_skill/pseudocode.md`):** Kết hợp *Spec/Rule Parser* + *4-Branch Generator* (vét cạn ma trận trạng thái Cartesian `S × S` để chống lỗi AI bỏ sót `canceled → delivered`) + *Automated Pre-Audit & State Isolation* + *Human-in-the-Loop Audit/Extend Gate* + *Postman/Excel/Newman Exporter*.
- **Executable Prototype (`hw06/agent_skill/test_generator_pseudocode.py`):** Đã kiểm chứng sinh tự động 51 test case cho `PUT /api/admin/orders/:id/status` (tự động bao phủ `canceled → delivered`).
- **Reusable Agent Skill:** Hiện thực tại `hw06/agent_skill/SKILL.md`.
- **Architecture Diagram:** `hw06/agent_skill/test_generator_diagram.png`
- **OpenAPI 3.0.3 Conversion + Audit (Optional):** `hw06/openapi/eshop_openapi.yaml` và bảng kiểm duyệt `hw06/openapi/openapi_audit.md` (phát hiện 3 điểm thiếu/mâu thuẫn giữa `api_specification.md` và `README.md`, cùng 1 endpoint chưa được tài liệu hóa là `POST /api/coupon-usage`).

![AI-Driven API Test Generator Architecture](agent_skill/test_generator_diagram.png)

---

## 7. AI Critique (Mandatory — 200–300 words)

Trong quá trình dùng AI sinh 116 test case cho ba API của EShop, AI tăng tốc tốt bước phân hoạch đầu vào nhưng vẫn mắc nhiều sai sót, thiên lệch và thiếu hụt quan trọng. Về sai sót và thiếu đầy đủ, AI tự suy đoán ngoài đặc tả (cho rằng email viết hoa luôn đăng nhập thành công hoặc hết 30 giây khóa thì bộ đếm tự đặt lại dù vẫn nhập sai), sinh trùng test case (`ORDER-DP-01` và `ORDER-ST-01`), gộp hai đầu vào trái kỳ vọng vào một trường hợp (`COUPON-SEC-07`), và thiếu bước cô lập dữ liệu như dùng chung `test@eshop.com` hay giả định sẵn đơn hàng trong CSDL seed vốn trống. Nghiêm trọng hơn, AI bỏ sót các lỗi thực tế về bảo mật và trạng thái: không kiểm tra chuyển đổi chéo giữa hai trạng thái kết thúc `canceled → delivered` (`BUG-12`), thiếu kiểm tra hạn `exp` của JWT (`BUG-04`), không thử giảm cố định vượt tổng đơn gây tiền âm (`BUG-10`), và chưa khai thác `user_id` ảo `999999` để vượt giới hạn lượt dùng (`BUG-09`). Nguyên nhân là AI thiên về chọn mẫu đại diện và kiểm thử đơn lỗi thay vì vét cạn ma trận trạng thái 5×5, bám sát prompt mà thiếu tư duy tấn công chủ động, đồng thời không tự xác minh bối cảnh dữ liệu hay biên thời gian thực. Nguyên tắc cốt lõi rút ra là không coi AI như hộp đen: cần dẫn dắt theo từng kỹ thuật, dùng kiểm tra vét cạn cho state machine và biên, rồi tự rà soát, mở rộng và kiểm chứng bằng thực thi thực tế.

---

## 8. AI Audit Report Appendix

Toàn bộ lịch sử tương tác đầy đủ (tên công cụ AI, ngày giờ, nguyên văn prompt và kết quả từng lượt) được đính kèm đầy đủ trong **`hw06/AI_Audit_Report.md`** và bản PDF tương ứng **`hw06/AI_Audit_and_Critique_23120279.pdf`**.
