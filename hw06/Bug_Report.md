# Bug Report — HW06 API Testing (EShop SUT)

- **Student Name:** Nguyễn Lê Quang Kan
- **Student ID:** `23120279`
- **Public GitHub Issues Page:** https://github.com/chubedan4605/HW6_API_Testing/issues
- **SUT Tested:** `http://localhost:3000` (EShop Backend API, unpatched original code)
- **Execution Evidence:** `hw06/reports/newman_report.html`, `hw06/reports/newman_datadriven_report.html`, `hw06/HW06_TestCases_23120279.xlsx`

## Tổng quan Bug phát hiện (12 Genuine Bugs)

![Trang GitHub Issues — 12 Genuine Bugs](screenshots/issues/github_issues_page.png)

| Bug ID | API | Severity | AI Missed? | Tóm tắt lỗi | Test Case phát hiện | GitHub Issue |
| :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| `BUG-01` | API 1 (`POST /api/login`) | **High** | Một phần (Extend chốt gốc) | Bộ đếm `login_attempts` tăng `+2` thay vì `+1` → khóa sớm sau 2 lần sai | `LOGIN-ST-03`, `ST-04`, `EXT-01`, `EXT-03` | [#1](https://github.com/chubedan4605/HW6_API_Testing/issues/1) |
| `BUG-02` | API 1 (`POST /api/login`) | **High** | Một phần (Extend đo biên 31s) | Thời gian khóa tài khoản là **180 giây** thay vì **30 giây** (FR-02) | `LOGIN-ST-07`, `ST-08`, `EXT-02` | [#2](https://github.com/chubedan4605/HW6_API_Testing/issues/2) |
| `BUG-03` | API 1 (`POST /api/login`) | **Critical** | Không | Lộ mật khẩu **plaintext** (`password`) và trường nội bộ trong response `user` (`SEC-01`) | `LOGIN-SEC-03`, `SCH-03`, `EXT-06` | [#3](https://github.com/chubedan4605/HW6_API_Testing/issues/3) |
| `BUG-04` | API 1 (`POST /api/login`) | **Medium** | **Có (AI Missed)** | JWT Token không có claim `exp` → token hợp lệ vĩnh viễn (OWASP API2) | `LOGIN-EXT-04` | [#4](https://github.com/chubedan4605/HW6_API_Testing/issues/4) |
| `BUG-05` | API 1 (`POST /api/login`) | **Medium** | Không | Thiếu input validation (`400` trả nhầm `401`), crash `500` khi `text/plain`, lộ HTML stack trace khi malformed JSON | `LOGIN-DP-05`–`12`, `SEC-08`, `SEC-09` | [#5](https://github.com/chubedan4605/HW6_API_Testing/issues/5) |
| `BUG-06` | API 2 (`POST /api/apply-coupon`) | **Critical** | Không (Extend mở rộng đa hệ số) | Công thức mã `percent` sai: `total * (1 - discount_value)` → `discount_amount` âm, `final_amount` tăng gấp 10 lần | `COUPON-DP-01`, `DP-05`, `ST-01`, `ST-06`, `SCH-02`, `SCH-04`, `EXT-05` | [#6](https://github.com/chubedan4605/HW6_API_Testing/issues/6) |
| `BUG-07` | API 2 (`POST /api/apply-coupon`) | **High** | Không | Lỗi biên BVA: kiểm tra `total_amount > min_order_amount` thay vì `>=` (vi phạm FR-09 C3) | `COUPON-DP-04`, `DP-07`, `SCH-03`, `DD-02`, `DD-07` | [#7](https://github.com/chubedan4605/HW6_API_Testing/issues/7) |
| `BUG-08` | API 2 (`POST /api/apply-coupon`) | **Critical** | Không | Thiếu middleware xác thực JWT (`SEC-02`, FR-09 C4) — ai chưa đăng nhập cũng gọi được | `COUPON-SEC-01`, `SEC-02` | [#8](https://github.com/chubedan4605/HW6_API_Testing/issues/8) |
| `BUG-09` | API 2 (`POST /api/apply-coupon`) | **Critical** | Một phần (`EXT-06` AI Missed) | IDOR & Bypass giới hạn lượt dùng C5 bằng `user_id` giả (`999999`), bỏ trống `user_id`, hoặc chuỗi `"1 OR 1=1"` | `COUPON-SEC-03`, `SEC-04`, `SEC-06`, `EXT-06` | [#9](https://github.com/chubedan4605/HW6_API_Testing/issues/9) |
| `BUG-10` | API 2 (`POST /api/apply-coupon`) | **Medium** | **Có (AI Missed)** | Cho phép `final_amount` âm (`-300,000 ₫`) khi `fixed` discount > tổng đơn; ưu tiên báo lỗi sai khi vừa hết hạn vừa dưới ngưỡng | `COUPON-EXT-01`, `COUPON-EXT-02` | [#10](https://github.com/chubedan4605/HW6_API_Testing/issues/10) |
| `BUG-11` | API 3 (`PUT /api/admin/orders/:id/status`) | **Critical** | Một phần (`EXT-05` xuyên user) | Thiếu kiểm tra `role === 'admin'` (`SEC-03`, FR-12) — User thường sửa/hủy được đơn của chính mình và đơn của User khác | `ORDER-SEC-03`, `ORDER-EXT-05` | [#11](https://github.com/chubedan4605/HW6_API_Testing/issues/11) |
| `BUG-12` | API 3 (`PUT /api/admin/orders/:id/status`) | **Critical** | **Có (AI Missed)** | Cho phép chuyển đổi bất hợp lệ từ Final State **`canceled → delivered`** (vi phạm FR-10, làm sai lệch doanh thu Dashboard FR-13) | `ORDER-EXT-01` | [#12](https://github.com/chubedan4605/HW6_API_Testing/issues/12) |

> *Ghi chú:* Lỗi server crash `500` khi gửi `Content-Type: text/plain` và rò rỉ HTML stack trace khi gửi malformed JSON xuất hiện đồng loạt trên cả 3 API (`LOGIN-SEC-08/09`, `COUPON-SEC-09/10`, `ORDER-SEC-07/08`) do thiếu Express JSON error-handling middleware toàn cục (ghi nhận tổng hợp trong `BUG-05`).

---

## Chi tiết từng Bug (Sẵn sàng đăng lên GitHub Issues)

### BUG-01: `[FR-02] POST /api/login increments login_attempts by +2 instead of +1, locking account after 2 failed attempts`
- **Severity:** High | **Spec:** FR-02 (`README.md`) | **Failed TCs:** `LOGIN-ST-03`, `LOGIN-ST-04`, `LOGIN-EXT-01`, `LOGIN-EXT-03`
- **Steps to Reproduce:**
  1. Đăng ký tài khoản mới qua `POST /api/register` (`login_attempts = 0`).
  2. Gửi `POST /api/login` với mật khẩu sai lần 1 → `401`.
  3. Gửi `POST /api/login` với mật khẩu sai lần 2 → `401`.
  4. Gửi `POST /api/login` lần 3 với **mật khẩu đúng**.
- **Expected Result:** Trả về `200 OK`, đăng nhập thành công và reset `login_attempts = 0` (chỉ khóa sau ≥ 3 lần sai liên tiếp).
- **Actual Result:** Trả về `403 Forbidden` (`"Tài khoản đã bị khóa. Vui lòng thử lại sau."`) do backend cộng `login_attempts + 2` (2 lần sai thành `4 >= 3`).
- **GitHub Issue:** https://github.com/chubedan4605/HW6_API_Testing/issues/1
- **Screenshot:** `hw06/screenshots/issues/bug01_evidence.png`

---

### BUG-02: `[FR-02] POST /api/login locks account for 180 seconds instead of 30 seconds`
- **Severity:** High | **Spec:** FR-02 (`README.md`) | **Failed TCs:** `LOGIN-ST-07`, `LOGIN-ST-08`, `LOGIN-EXT-02`
- **Steps to Reproduce:**
  1. Kích hoạt trạng thái khóa tài khoản trên user test mới qua `POST /api/login` (đến khi nhận `403`).
  2. Đợi đúng **31 giây** (vượt qua mốc 30 giây quy định của FR-02).
  3. Gửi `POST /api/login` với mật khẩu đúng.
- **Expected Result:** Tài khoản tự mở khóa sau 30 giây và trả về `200 OK`.
- **Actual Result:** Vẫn trả về `403 Forbidden` vì backend thiết lập `lockedUntil = Date.now() + 180000` (180 giây = 3 phút).
- **GitHub Issue:** https://github.com/chubedan4605/HW6_API_Testing/issues/2
- **Screenshot:** `hw06/screenshots/issues/bug02_evidence.png`

---

### BUG-03: `[SEC-01] POST /api/login exposes plaintext password and internal user fields in JSON response`
- **Severity:** Critical | **Spec:** `SEC-01`, `api_specification.md` (1.2) | **Failed TCs:** `LOGIN-SEC-03`, `LOGIN-SCH-03`, `LOGIN-EXT-06`
- **Steps to Reproduce:**
  1. Gửi `POST /api/login` với tài khoản hợp lệ (`test@eshop.com` / `Test1234!` hoặc `admin@eshop.com` / `Admin123!`).
  2. Kiểm tra object `user` trong JSON response `200 OK`.
- **Expected Result:** `user` chỉ chứa thông tin công khai (`id`, `name`, `email`, `role`), tuyệt đối không chứa `password`, `reset_token`, `login_attempts`, `locked_until`; mật khẩu trong CSDL phải được hash (`SEC-01`).
- **Actual Result:** Response trả nguyên dòng `SELECT * FROM users`, làm lộ trực tiếp `"password": "Admin123!"` (plaintext!), `login_attempts`, `locked_until`, `reset_token`.
- **GitHub Issue:** https://github.com/chubedan4605/HW6_API_Testing/issues/3
- **Screenshot:** `hw06/screenshots/postman_console_student_id.jpg`, `hw06/screenshots/issues/bug03_evidence.png`

---

### BUG-04: `[Security / AI Missed] JWT token issued by POST /api/login has no expiration claim (exp)`
- **Severity:** Medium | **Spec:** OWASP API2 / JWT Best Practices (`SEC-02`) | **Failed TCs:** `LOGIN-EXT-04`
- **Steps to Reproduce:**
  1. Gửi `POST /api/login` hợp lệ nhận `token`.
  2. Giải mã Base64URL phần payload của JWT.
- **Expected Result:** Payload phải chứa claim `exp` (số nguyên > `iat`) để giới hạn thời gian sống của phiên đăng nhập.
- **Actual Result:** Payload chỉ có `{"id": 2, "role": "user", "iat": ...}`, `exp` là `undefined` → token có hiệu lực vĩnh viễn.
- **GitHub Issue:** https://github.com/chubedan4605/HW6_API_Testing/issues/4
- **Screenshot:** `hw06/screenshots/issues/bug04_evidence.png`

---

### BUG-05: `[Validation/Error Handling] Missing 400 validation on /api/login; 500 crash on text/plain & HTML stack trace leak on malformed JSON across APIs`
- **Severity:** Medium | **Spec:** FR-02, REST JSON API Contract | **Failed TCs:** `LOGIN-DP-05`–`12`, `LOGIN-SEC-08/09`, `COUPON-SEC-09/10`, `ORDER-SEC-07/08`
- **Steps to Reproduce:**
  1. Gửi `POST /api/login` với body `{}` hoặc `{"email": null, "password": null}` → nhận `401` thay vì `400`.
  2. Gửi `POST /api/login` (hoặc `/api/apply-coupon`, `/api/admin/orders/:id/status`) với header `Content-Type: text/plain` → nhận `500 Internal Server Error` do destructuring `req.body` là `undefined`.
  3. Gửi payload JSON hỏng cú pháp (`{"email":"test@eshop.com","password":`) → nhận `400` với `Content-Type: text/html` chứa stack trace nội bộ của Express.
- **Expected Result:** Input rỗng/thiếu/sai kiểu trả `400 Bad Request` dạng JSON; sai `Content-Type` trả `400`/`415` dạng JSON (không crash `500`); malformed JSON trả `400` dạng JSON sạch không lộ stack trace.
- **Actual Result:** Trả `401` cho missing/null input, `500` cho `text/plain`, và HTML stack trace cho malformed JSON.
- **GitHub Issue:** https://github.com/chubedan4605/HW6_API_Testing/issues/5
- **Screenshot:** `hw06/screenshots/issues/bug05_evidence.png`

---

### BUG-06: `[FR-09] POST /api/apply-coupon miscalculates percent coupons using total * (1 - discount_value), producing huge negative discount and 10x price`
- **Severity:** Critical | **Spec:** FR-09 (`README.md`) | **Failed TCs:** `COUPON-DP-01`, `DP-05`, `ST-01`, `ST-06`, `SCH-02`, `SCH-04`, `EXT-05`, `DD-07`, `DD-08`
- **Steps to Reproduce:**
  1. Gửi `POST /api/apply-coupon` với `{"code": "SAVE10", "total_amount": 500000, "user_id": 2}`.
  2. Thử thêm mã phần trăm 1% (`PCT1`) trên `400000`.
- **Expected Result:** Theo FR-09 (`discount_amount = total * discount_value / 100`): với `SAVE10` (10%), `discount_amount = 50000`, `final_amount = 450000`; với 1% trên `400000`, `discount_amount = 4000`, `final_amount = 396000`.
- **Actual Result:** Với `SAVE10`, server trả `discount_amount = -4500000`, `final_amount = 5000000` (tăng giá 10 lần!); với 1%, server trả `discount_amount = 0`, `final_amount = 400000`.
- **GitHub Issue:** https://github.com/chubedan4605/HW6_API_Testing/issues/6
- **Screenshot:** `hw06/screenshots/issues/bug06_evidence.png`

---

### BUG-07: `[FR-09 C3] Off-by-one BVA bug: POST /api/apply-coupon rejects orders equal to min_order_amount (> instead of >=)`
- **Severity:** High | **Spec:** FR-09 Condition C3 (`>=`) | **Failed TCs:** `COUPON-DP-04`, `COUPON-DP-07`, `COUPON-SCH-03`, `DD-02`, `DD-07`
- **Steps to Reproduce:**
  1. Gửi `POST /api/apply-coupon` với `{"code": "BIGBUY", "total_amount": 500000, "user_id": 2}` (ngưỡng `min_order_amount = 500000`).
  2. Hoặc `{"code": "SAVE10", "total_amount": 300000, "user_id": 2}` (ngưỡng `300000`).
- **Expected Result:** Theo FR-09 C3 (`total_amount >= min_order_amount`), đơn hàng đạt đúng ngưỡng phải trả `200 OK`.
- **Actual Result:** Trả về `400 Bad Request` (`"Đơn hàng chưa đủ giá trị tối thiểu 500,000 ₫..."`) do code so sánh chặt `total_amount > coupon.min_order_amount`.
- **GitHub Issue:** https://github.com/chubedan4605/HW6_API_Testing/issues/7
- **Screenshot:** `hw06/screenshots/postman_datadriven.jpg`, `hw06/screenshots/issues/bug07_evidence.png`

---

### BUG-08: `[SEC-02 / FR-09 C4] POST /api/apply-coupon lacks JWT authentication — unauthenticated and invalid-token requests succeed`
- **Severity:** Critical | **Spec:** FR-09 Condition C4, `SEC-02` | **Failed TCs:** `COUPON-SEC-01`, `COUPON-SEC-02`
- **Steps to Reproduce:**
  1. Gửi `POST /api/apply-coupon` với `{"code": "BIGBUY", "total_amount": 600000, "user_id": 2}` **không kèm header `Authorization`**.
  2. Gửi lại với header `Authorization: Bearer invalid.jwt.token`.
- **Expected Result:** Trả `401 Unauthorized` khi thiếu token và `403 Forbidden` khi token không hợp lệ.
- **Actual Result:** Cả 2 trường hợp đều trả về `200 OK` và tính giảm giá thành công vì route thiếu middleware `authenticateToken`.
- **GitHub Issue:** https://github.com/chubedan4605/HW6_API_Testing/issues/8
- **Screenshot:** `hw06/screenshots/issues/bug08_evidence.png`

---

### BUG-09: `[Security / IDOR & C5 Bypass] POST /api/apply-coupon trusts client user_id and skips max_uses_per_user check when user_id is omitted or forged`
- **Severity:** Critical | **Spec:** FR-09 Condition C5, `SEC-02` | **Failed TCs:** `COUPON-SEC-03`, `COUPON-SEC-04`, `COUPON-SEC-06`, `COUPON-EXT-06`
- **Steps to Reproduce:**
  1. User A đã dùng hết giới hạn 1 lần của mã `BIGBUY` (đã ghi nhận qua `POST /api/coupon-usage`).
  2. Dùng JWT của User A gọi `POST /api/apply-coupon` với 1 trong 3 cách: (a) truyền `"user_id": <userB_id>`, (b) **bỏ trống trường `user_id`**, hoặc (c) truyền `"user_id": 999999` (ID không tồn tại).
- **Expected Result:** Backend phải lấy `user_id` từ JWT của User A (`req.user.id`) và từ chối `400 Bad Request` do đã hết lượt.
- **Actual Result:** Cả 3 cách đều trả về `200 OK`, cho phép dùng mã giảm giá **vô hạn lần**.
- **GitHub Issue:** https://github.com/chubedan4605/HW6_API_Testing/issues/9
- **Screenshot:** `hw06/screenshots/issues/bug09_evidence.png`

---

### BUG-10: `[FR-09 / AI Missed] Negative final_amount when fixed discount exceeds total_amount & wrong error priority on expired under-minimum coupon`
- **Severity:** Medium | **Spec:** FR-09 (`README.md`) | **Failed TCs:** `COUPON-EXT-01`, `COUPON-EXT-02`
- **Steps to Reproduce:**
  1. (a) Admin tạo mã cố định `discount_value = 500000`, `min_order_amount = 100000`; gọi `POST /api/apply-coupon` với `total_amount = 200000` → trả `200 OK` với `final_amount = -300000`.
  2. (b) Gọi `POST /api/apply-coupon` với mã hết hạn `EXPIRED` (`expired_at = 2020-01-01`, `min = 100000`) và `total_amount = 50000` → trả `400` với thông báo *"chưa đủ giá trị tối thiểu"* thay vì *"mã giảm giá đã hết hạn"*.
- **Expected Result:** `final_amount` phải được chặn `>= 0`; với mã đã hết hạn, cần ưu tiên kiểm tra và báo lỗi hết hạn (C2) trước ngưỡng đơn hàng (C3).
- **Actual Result:** `final_amount = -300000` và thông báo lỗi hướng dẫn sai người dùng mua thêm cho mã đã hết hạn.
- **GitHub Issue:** https://github.com/chubedan4605/HW6_API_Testing/issues/10
- **Screenshot:** `hw06/screenshots/issues/bug10_evidence.png`

---

### BUG-11: `[SEC-03 / FR-12] PUT /api/admin/orders/:id/status does not check role === 'admin', allowing regular users to modify/cancel any user's order`
- **Severity:** Critical | **Spec:** FR-12, FR-18, `SEC-03` | **Failed TCs:** `ORDER-SEC-03`, `ORDER-EXT-05`
- **Steps to Reproduce:**
  1. User A (`role = "user"`) tạo đơn hàng mới qua `POST /api/checkout` (lấy `orderId`).
  2. Đăng nhập bằng User B (`role = "user"`, không phải Admin và cũng không phải chủ đơn hàng).
  3. Dùng JWT của User B gọi `PUT /api/admin/orders/<orderId>/status` với `{"status": "canceled"}` (hoặc `{"status": "confirmed"}`).
- **Expected Result:** Trả về `403 Forbidden` và trạng thái đơn hàng của User A giữ nguyên `pending`.
- **Actual Result:** Trả về `200 OK` (`{"message": "Order status updated"}`) và hủy/thay đổi thành công đơn hàng của người khác do endpoint chỉ kiểm tra JWT mà không kiểm tra `req.user.role === 'admin'`.
- **GitHub Issue:** https://github.com/chubedan4605/HW6_API_Testing/issues/11
- **Screenshot:** `hw06/screenshots/issues/bug11_evidence.png`

---

### BUG-12: `[FR-10 / AI Missed] PUT /api/admin/orders/:id/status allows illegal Final State transition canceled -> delivered`
- **Severity:** Critical | **Spec:** FR-10 (Order State Machine), FR-13 (Dashboard Revenue) | **Failed TCs:** `ORDER-EXT-01`
- **Steps to Reproduce:**
  1. Tạo đơn hàng mới (`status = "pending"`).
  2. Admin hủy đơn: `PUT /api/admin/orders/<id>/status` với `{"status": "canceled"}` → `200 OK`.
  3. Admin tiếp tục gửi `PUT /api/admin/orders/<id>/status` với `{"status": "delivered"}`.
- **Expected Result:** Theo FR-10, `canceled` là **Final State** (không được chuyển sang bất kỳ trạng thái nào khác) → bắt buộc trả `400 Bad Request`.
- **Actual Result:** Trả về `200 OK` (`{"message": "Order status updated"}`), chuyển đơn đã hủy thành `delivered` — làm sai lệch nghiêm trọng doanh thu Dashboard (FR-13 chỉ cộng tổng các đơn `delivered`). **Lỗi này bị AI bỏ sót hoàn toàn ở bước Generate vì AI không vét cạn chuyển đổi chéo giữa 2 Final States (`canceled ↔ delivered`).**
- **GitHub Issue:** https://github.com/chubedan4605/HW6_API_Testing/issues/12
- **Screenshot:** `hw06/screenshots/issues/bug12_evidence.png`, `hw06/screenshots/ci_fail.png`
