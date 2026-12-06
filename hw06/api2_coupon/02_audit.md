# API 2: `POST /api/apply-coupon` (FR-09) — Human Audit Report

- **Reviewed file:** `hw06/api2_coupon/01_ai_generated.md` (38 AI-generated test cases)
- **Reviewer:** Student `23120279` *(bản nháp — sinh viên rà soát và chỉnh sửa trước khi commit)*

## Tóm tắt kết quả Audit

| Audit Label | Số lượng | Tỷ lệ |
| :--- | :---: | :---: |
| `VALID` | 26 | 68.4% |
| `INCOMPLETE` | 10 | 26.3% |
| `INVALID` | 2 | 5.3% |
| **Tổng cộng** | **38** | **100%** |

---

## Chi tiết đánh giá từng Test Case

### Phần 2.1 — Domain Partitions (`COUPON-DP-01` → `COUPON-DP-14`)

| TC_ID | Audit Label | Lý do đánh giá (Reasoning) | Chỉnh sửa (Correction) |
| :--- | :---: | :--- | :--- |
| `COUPON-DP-01` | `VALID` | Bao phủ đầy đủ 5 điều kiện C1–C5 cho mã loại `percent` (`SAVE10`). | Giữ nguyên; gắn header `X-Student-Id: 23120279` và `Authorization: Bearer <token>`. |
| `COUPON-DP-02` | `VALID` | Bao phủ đầy đủ 5 điều kiện C1–C5 cho mã loại `fixed` (`BIGBUY`). | Giữ nguyên. |
| `COUPON-DP-03` | `VALID` | Kiểm tra biên dưới `min - 1` (`299999`) cho `SAVE10` chính xác. | Giữ nguyên. |
| `COUPON-DP-04` | `VALID` | Kiểm tra biên chính xác `=== min` (`300000`) cho `SAVE10` theo điều kiện C3 (`>=`). | Giữ nguyên. |
| `COUPON-DP-05` | `INCOMPLETE` | Với `total_amount = 300001` và giảm 10% (`30000.1`), đặc tả FR-09 không quy định quy tắc làm tròn; AI tự gán `30000` mà không ghi rõ tiêu chí làm tròn/dung sai. | Sửa kỳ vọng: kiểm tra `Math.floor(300001 * 10 / 100) === 30000` (hoặc chênh lệch `<= 1 ₫`) và `final_amount === total_amount - discount_amount`. |
| `COUPON-DP-06` | `VALID` | Kiểm tra biên dưới `min - 1` (`499999`) cho `BIGBUY` chính xác. | Giữ nguyên. |
| `COUPON-DP-07` | `VALID` | Kiểm tra biên chính xác `=== min` (`500000`) cho `BIGBUY` theo C3 (`>=`). | Giữ nguyên. |
| `COUPON-DP-08` | `VALID` | Kiểm tra biên trên `min + 1` (`500001`) cho `BIGBUY`. | Giữ nguyên. |
| `COUPON-DP-09` | `VALID` | Kiểm tra vi phạm C1 (mã không tồn tại → `404`). | Giữ nguyên. |
| `COUPON-DP-10` | `INCOMPLETE` | Gộp 2 biến thể khác nhau (`code: ""` và thiếu hoàn toàn key `code`) trong 1 test case. | Tách thành 2 request/dòng data-driven riêng biệt: `code = ""` và body không có key `code`, cả 2 đều assert `400`. |
| `COUPON-DP-11` | `VALID` | Kiểm tra giá trị biên `total_amount = 0`. | Giữ nguyên. |
| `COUPON-DP-12` | `VALID` | Kiểm tra phân hoạch âm `total_amount = -100000`. | Giữ nguyên. |
| `COUPON-DP-13` | `INCOMPLETE` | Gộp 2 biến thể (`total_amount: "abc"` sai kiểu và thiếu key `total_amount`) vào cùng 1 dòng. | Tách thành 2 dòng test độc lập khi chạy Postman/Data-Driven CSV, cả 2 đều assert `400` và không `500`. |
| `COUPON-DP-14` | `VALID` | Kiểm tra body rỗng `{}`. | Giữ nguyên. |

### Phần 2.2 — State Transitions (`COUPON-ST-01` → `COUPON-ST-08`)

| TC_ID | Audit Label | Lý do đánh giá (Reasoning) | Chỉnh sửa (Correction) |
| :--- | :---: | :--- | :--- |
| `COUPON-ST-01` | `VALID` | Kiểm tra trạng thái chưa dùng (`usage_count = 0`) cho `SAVE10` trên User A mới. | Đăng ký tài khoản mới `coupon_user_a@eshop.com` để đảm bảo `usage_count = 0`. |
| `COUPON-ST-02` | `INCOMPLETE` | Precondition ghi *"đã ghi nhận dùng 1 lần"* nhưng không nêu rõ cách chuyển trạng thái trong API (phải gọi `POST /api/coupon-usage` sau checkout). | Bổ sung bước setup gọi `POST /api/coupon-usage` với `coupon_id` của `SAVE10` bằng JWT của User A trước khi gọi lại `POST /api/apply-coupon`. |
| `COUPON-ST-03` | `VALID` | Kiểm tra lần dùng 1 của `VIP100` (`max_uses_per_user = 2`). | Giữ nguyên trên `coupon_user_a@eshop.com`. |
| `COUPON-ST-04` | `INCOMPLETE` | Thiếu bước setup ghi nhận lượt dùng thứ 1 của `VIP100` qua `POST /api/coupon-usage`. | Bổ sung bước gọi `POST /api/coupon-usage` (lần 1) cho `VIP100` trước khi chạy `COUPON-ST-04`. |
| `COUPON-ST-05` | `INCOMPLETE` | Thiếu bước setup ghi nhận lượt dùng thứ 2 của `VIP100` qua `POST /api/coupon-usage`. | Bổ sung bước gọi `POST /api/coupon-usage` (lần 2) cho `VIP100` trước khi chạy `COUPON-ST-05`. |
| `COUPON-ST-06` | `VALID` | Kiểm tra cô lập lượt dùng giữa User A (đã hết lượt) và User B (mới tạo). | Đăng ký User B (`coupon_user_b@eshop.com`) và dùng đúng JWT/ID của User B. |
| `COUPON-ST-07` | `VALID` | Kiểm tra C2 với mã `EXPIRED` có `total_amount = 200000` (đã qua ngưỡng `100,000` nên cô lập đúng lỗi hết hạn). | Giữ nguyên. |
| `COUPON-ST-08` | `INCOMPLETE` | Thiếu chuỗi API setup cụ thể để tạo và xóa mã `TEMP10` trước khi test. | Chuẩn hóa 3 bước: Admin `POST /api/admin/coupons` (`TEMP10`) → `DELETE /api/admin/coupons/:id` → User gọi `POST /api/apply-coupon` với `TEMP10` và assert `404`. |

### Phần 2.3 — Security (`COUPON-SEC-01` → `COUPON-SEC-10`)

| TC_ID | Audit Label | Lý do đánh giá (Reasoning) | Chỉnh sửa (Correction) |
| :--- | :---: | :--- | :--- |
| `COUPON-SEC-01` | `VALID` | Rất chuẩn: kiểm tra trực tiếp điều kiện C4 và `SEC-02` khi không gửi JWT. | Giữ nguyên (bỏ hoàn toàn header `Authorization`). |
| `COUPON-SEC-02` | `VALID` | Kiểm tra từ chối JWT không hợp lệ (`403` / `401`). | Giữ nguyên (assert `status` thuộc `[401, 403]`). |
| `COUPON-SEC-03` | `INCOMPLETE` | Thiếu bước setup rõ ràng đưa User A vào trạng thái đã hết lượt `BIGBUY` trước khi gửi `user_id` giả mạo của User B; kỳ vọng `"400 / 403"` cần ghi rõ lý do chấp nhận. | Setup User A đã gọi `POST /api/coupon-usage` cho `BIGBUY` (`max = 1`), sau đó gửi JWT User A + `"user_id": <userB_id>`, assert bị từ chối (`400` vượt lượt hoặc `403` IDOR, tuyệt đối không `200`). |
| `COUPON-SEC-04` | `INCOMPLETE` | Thiếu bước setup tương tự `SEC-03` (User A phải ở trạng thái đã hết lượt `BIGBUY` trước khi bỏ trống `user_id`). | Chạy trên cùng User A đã hết lượt `BIGBUY`, gửi JWT User A nhưng bỏ key `user_id` khỏi body, assert `400` (không được trả `200`). |
| `COUPON-SEC-05` | `VALID` | Kiểm tra SQL Injection ở tham số `code` (`SEC-05`). | Giữ nguyên. |
| `COUPON-SEC-06` | `INVALID` | AI giả định `"user_id": "1 OR 1=1"` sẽ bị từ chối `400`; thực tế nếu backend dùng parameterized query nhưng vẫn tin `user_id` trong body, chuỗi `"1 OR 1=1"` không khớp ID nào nên `COUNT(*) = 0` và vô tình **cho qua C5 (`200 OK`)** kể cả khi User A đã hết lượt! | Sửa kịch bản thành chạy trên **User A đã hết lượt `BIGBUY`** với `"user_id": "1 OR 1=1"`, khẳng định hệ thống phải kiểm tra theo JWT User A và trả `400` (bắt cả lỗi type validation lẫn bypass C5). |
| `COUPON-SEC-07` | `INVALID` | Gộp 2 input có kỳ vọng trái ngược (`-500000` phải `400` — đã trùng `DP-12`, còn `999999999999999` đặc tả FR-09 không đặt trần trên nên kỳ vọng cứng `400` là sai). | Bỏ phần `-500000` bị trùng `DP-12`; sửa `SEC-07` thành kiểm tra giá trị rất lớn `999999999999` không gây tràn số/`NaN`/`500` và thỏa `final_amount = total_amount - discount_amount`. |
| `COUPON-SEC-08` | `VALID` | Kiểm tra từ chối phương thức `GET`. | Giữ nguyên. |
| `COUPON-SEC-09` | `VALID` | Kiểm tra từ chối sai `Content-Type: text/plain` và không trả `500`. | Bổ sung assertion `status !== 500`. |
| `COUPON-SEC-10` | `VALID` | Kiểm tra malformed JSON trả `400` dạng JSON, không lộ HTML stack trace. | Bổ sung kiểm tra `Content-Type: application/json`. |

### Phần 2.4 — Schema & Calculation Validation (`COUPON-SCH-01` → `COUPON-SCH-06`)

| TC_ID | Audit Label | Lý do đánh giá (Reasoning) | Chỉnh sửa (Correction) |
| :--- | :---: | :--- | :--- |
| `COUPON-SCH-01` | `VALID` | Kiểm tra đầy đủ `Content-Type` và toàn bộ trường + kiểu dữ liệu của `200 OK`. | Giữ nguyên. |
| `COUPON-SCH-02` | `VALID` | Kiểm tra chính xác công thức toán học cho mã `percent` (`SAVE10`). | Giữ nguyên. |
| `COUPON-SCH-03` | `VALID` | Kiểm tra chính xác công thức toán học cho mã `fixed` (`BIGBUY`). | Giữ nguyên (lưu ý dùng `total_amount = 500000` cũng đồng thời chạm biên C3). |
| `COUPON-SCH-04` | `INCOMPLETE` | Gộp 2 request (`SAVE10` và `BIGBUY`) trong cùng 1 test case. | Tách kiểm tra bất biến `0 <= discount_amount <= total_amount` và `final_amount === total_amount - discount_amount` thành assertion gắn trực tiếp vào 2 request riêng biệt (`percent` và `fixed`). |
| `COUPON-SCH-05` | `VALID` | Kiểm tra schema lỗi `400` sạch, không lộ trường kết quả tính toán. | Giữ nguyên. |
| `COUPON-SCH-06` | `VALID` | Kiểm tra schema lỗi `404` sạch, không lộ trường kết quả tính toán. | Giữ nguyên. |
