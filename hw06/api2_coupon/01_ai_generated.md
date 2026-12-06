# API 2: `POST /api/apply-coupon` (FR-09) — AI-Generated Test Cases

- **Endpoint:** `POST http://localhost:3000/api/apply-coupon`
- **Spec Reference:** `api_specification.md` (Section 5.1), `README.md` (FR-09, SEC-01–SEC-07)
- **Header bắt buộc (mọi request):** `Content-Type: application/json`, `Authorization: Bearer <token>`, `X-Student-Id: 23120279`

---

## Phần 2.1 — Domain Partitions (EP, BVA & Decision Table C1–C5)

| TC_ID | Category | Technique | Precondition / State | Action / Request Body | Expected Status | Expected Result |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `COUPON-DP-01` | Domain Partition | Decision Table (All C1–C5 True, `percent`) | User đã đăng nhập (`user_id = 2`), chưa dùng `SAVE10` | `{"code":"SAVE10","total_amount":500000,"user_id":2}` | `200` | Áp dụng thành công: `discount_amount = 50000` (10%), `final_amount = 450000` |
| `COUPON-DP-02` | Domain Partition | Decision Table (All C1–C5 True, `fixed`) | User đã đăng nhập (`user_id = 2`), chưa dùng `BIGBUY` | `{"code":"BIGBUY","total_amount":600000,"user_id":2}` | `200` | Áp dụng thành công: `discount_amount = 50000`, `final_amount = 550000` |
| `COUPON-DP-03` | Domain Partition | BVA (`min - 1`, `SAVE10`) | User đã đăng nhập, `SAVE10` có `min_order_amount = 300000` | `{"code":"SAVE10","total_amount":299999,"user_id":2}` | `400` | Từ chối do chưa đạt ngưỡng tối thiểu 300,000 ₫ (vi phạm C3) |
| `COUPON-DP-04` | Domain Partition | BVA (`=== min`, `SAVE10`) | User đã đăng nhập, `SAVE10` có `min_order_amount = 300000` | `{"code":"SAVE10","total_amount":300000,"user_id":2}` | `200` | Áp dụng thành công (thỏa C3: `total_amount >= min_order_amount`): `discount_amount = 30000`, `final_amount = 270000` |
| `COUPON-DP-05` | Domain Partition | BVA (`min + 1`, `SAVE10`) | User đã đăng nhập, `SAVE10` có `min_order_amount = 300000` | `{"code":"SAVE10","total_amount":300001,"user_id":2}` | `200` | Áp dụng thành công: `discount_amount = 30000` (làm tròn 10%), `final_amount = 270001` |
| `COUPON-DP-06` | Domain Partition | BVA (`min - 1`, `BIGBUY`) | User đã đăng nhập, `BIGBUY` có `min_order_amount = 500000` | `{"code":"BIGBUY","total_amount":499999,"user_id":2}` | `400` | Từ chối do chưa đạt ngưỡng tối thiểu 500,000 ₫ (vi phạm C3) |
| `COUPON-DP-07` | Domain Partition | BVA (`=== min`, `BIGBUY`) | User đã đăng nhập, `BIGBUY` có `min_order_amount = 500000` | `{"code":"BIGBUY","total_amount":500000,"user_id":2}` | `200` | Áp dụng thành công (thỏa C3 `>=`): `discount_amount = 50000`, `final_amount = 450000` |
| `COUPON-DP-08` | Domain Partition | BVA (`min + 1`, `BIGBUY`) | User đã đăng nhập, `BIGBUY` có `min_order_amount = 500000` | `{"code":"BIGBUY","total_amount":500001,"user_id":2}` | `200` | Áp dụng thành công: `discount_amount = 50000`, `final_amount = 450001` |
| `COUPON-DP-09` | Domain Partition | EP (Invalid `code` — C1 False) | User đã đăng nhập | `{"code":"NOTEXIST99","total_amount":500000,"user_id":2}` | `404` | Từ chối: mã giảm giá không tồn tại hoặc đã bị vô hiệu hóa |
| `COUPON-DP-10` | Domain Partition | EP / BVA (Empty/Missing `code`) | User đã đăng nhập | `{"code":"","total_amount":500000,"user_id":2}` (và trường hợp thiếu key `code`) | `400` | Từ chối với thông báo yêu cầu nhập mã giảm giá |
| `COUPON-DP-11` | Domain Partition | BVA (`total_amount = 0`) | User đã đăng nhập | `{"code":"SAVE10","total_amount":0,"user_id":2}` | `400` | Từ chối do đơn hàng bằng 0 / chưa đạt ngưỡng tối thiểu |
| `COUPON-DP-12` | Domain Partition | EP (`total_amount < 0`) | User đã đăng nhập | `{"code":"SAVE10","total_amount":-100000,"user_id":2}` | `400` | Từ chối do tổng tiền âm không hợp lệ |
| `COUPON-DP-13` | Domain Partition | EP (Wrong Type / Missing `total_amount`) | User đã đăng nhập | `{"code":"SAVE10","total_amount":"abc","user_id":2}` (và trường hợp thiếu `total_amount`) | `400` | Từ chối do `total_amount` sai kiểu hoặc bị thiếu, không trả `500` |
| `COUPON-DP-14` | Domain Partition | BVA (Empty Body) | User đã đăng nhập | `{}` | `400` | Từ chối do thiếu dữ liệu bắt buộc (`code`, `total_amount`) |

---

## Phần 2.2 — State Transitions & Usage Lifecycle (C1, C2, C5)

| TC_ID | Category | Technique | Precondition / State | Action / Request Body | Expected Status | Expected Result |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `COUPON-ST-01` | State Transition | Usage State (`0 → Valid`, `SAVE10`) | User A đã đăng nhập, `usage_count(SAVE10) = 0`, `max_uses_per_user = 1` | `{"code":"SAVE10","total_amount":500000,"user_id":<userA_id>}` | `200` | Hợp lệ (thỏa C5: `0 < 1`), trả `discount_amount = 50000`, `final_amount = 450000` |
| `COUPON-ST-02` | State Transition | Usage State (`1 → Exhausted`, `SAVE10`) | User A đã ghi nhận dùng `SAVE10` 1 lần (`usage_count = 1`) | `{"code":"SAVE10","total_amount":500000,"user_id":<userA_id>}` | `400` | Từ chối do User A đã đạt giới hạn `1` lần sử dụng (vi phạm C5) |
| `COUPON-ST-03` | State Transition | Usage State (`0 → Valid 1st`, `VIP100`) | User A đã đăng nhập, `usage_count(VIP100) = 0`, `max_uses_per_user = 2` | `{"code":"VIP100","total_amount":500000,"user_id":<userA_id>}` | `200` | Lần 1 hợp lệ (`0 < 2`), trả `discount_amount = 100000`, `final_amount = 400000` |
| `COUPON-ST-04` | State Transition | Usage State (`1 → Valid 2nd`, `VIP100`) | User A đã dùng `VIP100` 1 lần (`usage_count = 1`) | `{"code":"VIP100","total_amount":500000,"user_id":<userA_id>}` | `200` | Lần 2 vẫn hợp lệ (`1 < 2`), trả `discount_amount = 100000`, `final_amount = 400000` |
| `COUPON-ST-05` | State Transition | Usage State (`2 → Exhausted`, `VIP100`) | User A đã dùng `VIP100` đủ 2 lần (`usage_count = 2`) | `{"code":"VIP100","total_amount":500000,"user_id":<userA_id>}` | `400` | Lần 3 bị từ chối do đã đạt giới hạn `2` lần/người (vi phạm C5) |
| `COUPON-ST-06` | State Transition | Per-User Usage Isolation | User A đã hết lượt `SAVE10`; User B là tài khoản mới (`usage_count = 0`) | Gửi bằng JWT & `user_id` của User B: `{"code":"SAVE10","total_amount":500000,"user_id":<userB_id>}` | `200` | User B vẫn áp dụng thành công; giới hạn lượt dùng cô lập theo từng user |
| `COUPON-ST-07` | State Transition | Lifecycle — Expired (`C2 False`) | Mã `EXPIRED` (`expired_at = 2020-01-01`, min `100,000`) | `{"code":"EXPIRED","total_amount":200000,"user_id":<userA_id>}` | `400` | Từ chối với thông báo mã giảm giá đã hết hạn (vi phạm C2) |
| `COUPON-ST-08` | State Transition | Lifecycle — Deleted / Deactivated (`C1 False`) | Admin vừa tạo rồi xóa mã `TEMP10` (`DELETE /api/admin/coupons/:id`) hoặc mã có `is_active = 0` | `{"code":"TEMP10","total_amount":500000,"user_id":<userA_id>}` | `404` | Từ chối: mã không tồn tại hoặc đã bị vô hiệu hóa (vi phạm C1) |

---

## Phần 2.3 — Security (`SEC-02`, `SEC-05`, IDOR & Abuse)

| TC_ID | Category | Technique | Precondition / State | Action / Request Body | Expected Status | Expected Result |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `COUPON-SEC-01` | Security | Missing Auth (`C4`, `SEC-02`) | Không gắn header `Authorization` | `{"code":"BIGBUY","total_amount":600000,"user_id":2}` | `401` | Từ chối vì chưa đăng nhập (vi phạm C4 & `SEC-02`) |
| `COUPON-SEC-02` | Security | Invalid JWT (`C4`, `SEC-02`) | Header `Authorization: Bearer invalid.jwt.token` | `{"code":"BIGBUY","total_amount":600000,"user_id":2}` | `403` | Từ chối do JWT sai chữ ký/không hợp lệ |
| `COUPON-SEC-03` | Security | IDOR — Spoofed `user_id` (`C5` Bypass) | User A đã hết lượt `BIGBUY` (`max = 1`); User B chưa dùng | Gửi kèm JWT của **User A**, nhưng body truyền `"user_id": <userB_id>`: `{"code":"BIGBUY","total_amount":600000,"user_id":<userB_id>}` | `400` / `403` | Backend phải xác định user từ JWT (User A), không tin `user_id` client gửi lên; từ chối do User A đã hết lượt |
| `COUPON-SEC-04` | Security | Missing/`null` `user_id` (`C5` Bypass) | User A đã hết lượt `BIGBUY` (`max = 1`) | Gửi kèm JWT của **User A**, body **bỏ trống trường `user_id`** (hoặc `"user_id": null`): `{"code":"BIGBUY","total_amount":600000}` | `400` | Vẫn kiểm tra lượt dùng theo JWT của User A và từ chối; không cho bỏ qua điều kiện C5 |
| `COUPON-SEC-05` | Security | SQL Injection in `code` (`SEC-05`) | User đã đăng nhập | `{"code":"' OR '1'='1' --","total_amount":600000,"user_id":2}` | `404` | Không khớp mã giảm giá nào, không trả `500` hay thông báo lỗi SQL |
| `COUPON-SEC-06` | Security | SQL Injection in `user_id` (`SEC-05`) | User đã đăng nhập | `{"code":"BIGBUY","total_amount":600000,"user_id":"1 OR 1=1"}` | `400` | Từ chối `user_id` sai kiểu/độc hại, không bypass C5 và không trả `500` |
| `COUPON-SEC-07` | Security | Numeric Abuse (`total_amount` âm / cực lớn) | User đã đăng nhập | Gửi `{"code":"BIGBUY","total_amount":-500000,"user_id":2}` và `{"code":"BIGBUY","total_amount":999999999999999,"user_id":2}` | `400` | Từ chối giá trị âm/bất hợp lý; không bao giờ trả `final_amount < 0` hay lỗi `500` |
| `COUPON-SEC-08` | Security | HTTP Method Tampering | Endpoint chỉ hỗ trợ `POST` | Gửi `GET /api/apply-coupon?code=BIGBUY&total_amount=600000` | `404` / `405` | Từ chối phương thức `GET` |
| `COUPON-SEC-09` | Security | Invalid `Content-Type` | Endpoint yêu cầu `application/json` | `Content-Type: text/plain`, body `code=BIGBUY&total_amount=600000` | `400` / `415` | Từ chối định dạng sai, không trả `500` |
| `COUPON-SEC-10` | Security | Malformed JSON / Error Leakage | Endpoint parse JSON | `Content-Type: application/json`, body hỏng `{"code":"BIGBUY","total_amount":` | `400` | Trả JSON lỗi `400 Bad Request`, không trả `500` hay lộ HTML stack trace |

---

## Phần 2.4 — Schema & Calculation Validation

| TC_ID | Category | Technique | Precondition / State | Action / Request Body | Expected Status | Expected Result |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `COUPON-SCH-01` | Schema Validation | `200 OK` Headers & JSON Schema | User đã đăng nhập, `BIGBUY` hợp lệ | `{"code":"BIGBUY","total_amount":600000,"user_id":2}` | `200` | `Content-Type` chứa `application/json`; body chứa đủ `success` (`true`, boolean), `coupon_id` (int > 0), `discount_amount` (number), `final_amount` (number), `message` (non-empty string) |
| `COUPON-SCH-02` | Schema Validation | Formula Verification (`percent`) | User đã đăng nhập, `SAVE10` (`percent`, `10%`, min `300,000`) | `{"code":"SAVE10","total_amount":500000,"user_id":2}` | `200` | Đúng công thức `percent`: `discount_amount === 50000` (`500000 * 10 / 100`), `final_amount === 450000` |
| `COUPON-SCH-03` | Schema Validation | Formula Verification (`fixed`) | User đã đăng nhập, `BIGBUY` (`fixed`, `50,000`, min `500,000`) | `{"code":"BIGBUY","total_amount":500000,"user_id":2}` | `200` | Đúng công thức `fixed`: `discount_amount === 50000`, `final_amount === 450000` |
| `COUPON-SCH-04` | Schema Validation | Mathematical Invariants | User đã đăng nhập | Kiểm tra cả `SAVE10` (`percent`) và `BIGBUY` (`fixed`) với `total_amount = 600000` | `200` | Luôn thỏa mãn bất biến: `0 <= discount_amount <= total_amount` và `final_amount === total_amount - discount_amount` (`final_amount >= 0`) |
| `COUPON-SCH-05` | Schema Validation | Error Schema (`400`) | User đã đăng nhập, đơn dưới ngưỡng `SAVE10` | `{"code":"SAVE10","total_amount":100000,"user_id":2}` | `400` | `Content-Type: application/json`; body chứa `error` (non-empty string), không chứa `success`, `discount_amount`, `final_amount` |
| `COUPON-SCH-06` | Schema Validation | Error Schema (`404`) | User đã đăng nhập, mã không tồn tại | `{"code":"NOTEXIST99","total_amount":500000,"user_id":2}` | `404` | `Content-Type: application/json`; body chứa `error` (non-empty string), không chứa `success`, `discount_amount`, `final_amount` |
