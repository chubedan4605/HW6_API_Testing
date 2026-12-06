# API 3: `PUT /api/admin/orders/:id/status` (FR-18 + FR-10) — Human Audit Report

- **Reviewed file:** `hw06/api3_order_status/01_ai_generated.md` (39 AI-generated test cases)
- **Reviewer:** Student `23120279` *(bản nháp — sinh viên rà soát và chỉnh sửa trước khi commit)*

## Tóm tắt kết quả Audit

| Audit Label | Số lượng | Tỷ lệ |
| :--- | :---: | :---: |
| `VALID` | 22 | 56.4% |
| `INCOMPLETE` | 16 | 41.0% |
| `INVALID` | 1 | 2.6% |
| **Tổng cộng** | **39** | **100%** |

---

## Chi tiết đánh giá từng Test Case

### Phần 3.1 — Domain Partitions (`ORDER-DP-01` → `ORDER-DP-11`)

| TC_ID | Audit Label | Lý do đánh giá (Reasoning) | Chỉnh sửa (Correction) |
| :--- | :---: | :--- | :--- |
| `ORDER-DP-01` | `INVALID` | Trùng hoàn toàn về input & kỳ vọng với `ORDER-ST-01` (`pending → confirmed` trả `200`), hơn nữa CSDL seed ban đầu không có sẵn đơn hàng nào nên không chạy được nếu thiếu bước tạo đơn. | Đánh dấu trùng lặp với `ORDER-ST-01`; hợp nhất bước happy path vào `ORDER-ST-01` (hoặc đổi `DP-01` thành tạo mới đơn hàng qua `POST /api/checkout` rồi xác nhận ID biên dương nhỏ nhất hợp lệ). |
| `ORDER-DP-02` | `VALID` | Kiểm tra ID không tồn tại (`999999`) trả `404 Order not found` rõ ràng. | Giữ nguyên; gắn header `X-Student-Id: 23120279`. |
| `ORDER-DP-03` | `INCOMPLETE` | Kỳ vọng `"404 / 400"` chưa chốt rõ tiêu chí chấp nhận khi viết script tự động. | Chốt assertion `status` thuộc `[400, 404]` (và `status !== 500`), ưu tiên `404` theo cơ chế lookup ID của Express/SQLite. |
| `ORDER-DP-04` | `INCOMPLETE` | Tương tự `DP-03`, cần chốt rõ assertion cho ID âm `-1`. | Chốt assertion `status` thuộc `[400, 404]` và `status !== 500`. |
| `ORDER-DP-05` | `INCOMPLETE` | Tương tự `DP-03`, cần chốt rõ assertion cho ID sai kiểu `"abc"`. | Chốt assertion `status` thuộc `[400, 404]` và `status !== 500`. |
| `ORDER-DP-06` | `VALID` | Kiểm tra `status` ngoài enum (`"processing"`) trên đơn `pending` hợp lệ. | Đảm bảo tạo đơn `pending` mới qua `POST /api/checkout` trước khi chạy nhóm `DP-06`–`DP-11`. |
| `ORDER-DP-07` | `VALID` | Kiểm tra phân biệt chữ hoa/thường cho enum `status` (`"CONFIRMED"`). | Giữ nguyên. |
| `ORDER-DP-08` | `VALID` | Kiểm tra biên chuỗi rỗng `""` cho `status`. | Giữ nguyên. |
| `ORDER-DP-09` | `VALID` | Kiểm tra thiếu trường `status` (gửi nhầm key `state`). | Giữ nguyên. |
| `ORDER-DP-10` | `INCOMPLETE` | Gộp 2 phân hoạch khác nhau (`status: null` và `status: 123`) vào cùng 1 test case. | Tách thành 2 dòng test độc lập khi chạy Postman / Data-Driven CSV, cả 2 assert `400` và `status !== 500`. |
| `ORDER-DP-11` | `VALID` | Kiểm tra body rỗng `{}`. | Giữ nguyên. |

### Phần 3.2 — State Transitions (`ORDER-ST-01` → `ORDER-ST-15`)

> **Phát hiện chung quan trọng khi Audit:** File seed [database.js](file:///d:/KAN/N4/KTPM/HW06_API_Testing/eshop-sut/backend/database.js) **không tạo sẵn bất kỳ đơn hàng mẫu nào** trong bảng `orders`. Mọi test case State Transition bắt buộc phải có bước setup tạo đơn hàng mới bằng `POST /api/checkout` và đưa về đúng trạng thái nguồn trước khi test.

| TC_ID | Audit Label | Lý do đánh giá (Reasoning) | Chỉnh sửa (Correction) |
| :--- | :---: | :--- | :--- |
| `ORDER-ST-01` | `VALID` | Chuyển đổi hợp lệ `pending → confirmed` (kèm tạo đơn `pending` mới ở Pre-request). | Tạo đơn mới qua `POST /api/checkout`, lưu `orderId`, gọi `pending → confirmed` assert `200`. |
| `ORDER-ST-02` | `VALID` | Chuyển đổi hợp lệ `pending → canceled`. | Tạo đơn mới riêng qua `POST /api/checkout`, gọi `pending → canceled` assert `200`. |
| `ORDER-ST-03` | `INCOMPLETE` | Thiếu bước setup đưa đơn hàng mới từ `pending` sang `confirmed`. | Setup: `POST /api/checkout` → `PUT status=confirmed` → chạy `ST-03` (`confirmed → shipping`), assert `200`. |
| `ORDER-ST-04` | `INCOMPLETE` | Thiếu bước setup đưa đơn hàng mới từ `pending` sang `confirmed`. | Setup: `POST /api/checkout` → `PUT status=confirmed` → chạy `ST-04` (`confirmed → canceled`), assert `200`. |
| `ORDER-ST-05` | `INCOMPLETE` | Thiếu chuỗi setup `pending → confirmed → shipping`. | Dùng tiếp đơn ở trạng thái `shipping` từ `ST-03` (hoặc setup mới 2 bước), chạy `shipping → delivered`, assert `200`. |
| `ORDER-ST-06` | `VALID` | Chuyển đổi nhảy cóc không hợp lệ `pending → shipping`. | Chạy trên đơn mới ở trạng thái `pending`, assert `400`. |
| `ORDER-ST-07` | `VALID` | Chuyển đổi nhảy cóc không hợp lệ `pending → delivered`. | Chạy trên đơn mới ở trạng thái `pending`, assert `400`. |
| `ORDER-ST-08` | `INCOMPLETE` | Thiếu bước setup đưa đơn sang trạng thái `confirmed`. | Chạy trên đơn đã ở trạng thái `confirmed` trước bước `ST-03`, assert `400`. |
| `ORDER-ST-09` | `INCOMPLETE` | Thiếu bước setup đưa đơn sang trạng thái `confirmed`. | Chạy trên đơn đã ở trạng thái `confirmed`, thử quay về `pending`, assert `400`. |
| `ORDER-ST-10` | `INCOMPLETE` | Thiếu chuỗi setup đưa đơn sang trạng thái `shipping`. | Chạy trên đơn đang `shipping` trước bước `ST-05`, thử quay về `confirmed`, assert `400`. |
| `ORDER-ST-11` | `INCOMPLETE` | Thiếu chuỗi setup đưa đơn sang trạng thái `shipping`. | Chạy trên đơn đang `shipping`, thử quay về `pending`, assert `400`. |
| `ORDER-ST-12` | `VALID` | Kiểm tra tự lặp `pending → pending` bị từ chối `400`. | Chạy trên đơn đang `pending`, assert `400`. |
| `ORDER-ST-13` | `INCOMPLETE` | Thiếu chuỗi setup đưa đơn tới Final State `delivered`. | Chạy trên đơn đã `delivered` ngay sau `ST-05`, thử chuyển sang `shipping`, assert `400`. |
| `ORDER-ST-14` | `INCOMPLETE` | Thiếu chuỗi setup đưa đơn tới Final State `delivered`. | Chạy trên đơn đã `delivered`, thử chuyển sang `pending`, assert `400`. |
| `ORDER-ST-15` | `INCOMPLETE` | Thiếu bước setup đưa đơn tới Final State `canceled`. | Chạy trên đơn đã `canceled` ngay sau `ST-02`, thử chuyển sang `confirmed`, assert `400`. |

### Phần 3.3 — Security (`ORDER-SEC-01` → `ORDER-SEC-08`)

| TC_ID | Audit Label | Lý do đánh giá (Reasoning) | Chỉnh sửa (Correction) |
| :--- | :---: | :--- | :--- |
| `ORDER-SEC-01` | `VALID` | Kiểm tra thiếu JWT Token trả `401` (`SEC-02`, `FR-12`). | Giữ nguyên. |
| `ORDER-SEC-02` | `INCOMPLETE` | Chỉ kiểm tra JWT sai chữ ký (`invalid.token.sig`), chưa kiểm tra riêng trường hợp JWT đã hết hạn theo prompt. | Giữ `SEC-02` cho JWT sai chữ ký (`403`), đồng thời ghi chú hệ thống EShop hiện ký JWT không đặt `exp` (liên kết với phát hiện `LOGIN-EXT-04`). |
| `ORDER-SEC-03` | `VALID` | Test case trọng yếu kiểm tra leo thang đặc quyền `SEC-03` & `FR-12` (User thường gọi API Admin). | Bổ sung bước hậu kiểm gọi `GET /api/orders/:id` xác minh trạng thái đơn vẫn là `pending`. |
| `ORDER-SEC-04` | `VALID` | Kiểm tra SQL Injection ở path `:id` (`SEC-05`). | Chốt assertion `status` thuộc `[400, 404]` và `status !== 500`. |
| `ORDER-SEC-05` | `VALID` | Kiểm tra SQL Injection ở body `status` (`SEC-05`). | Giữ nguyên; hậu kiểm `GET /api/admin/orders` vẫn trả mảng đơn hàng bình thường. |
| `ORDER-SEC-06` | `INCOMPLETE` | Gộp 2 phương thức `POST` và `DELETE` trong cùng 1 test case. | Tách thành 2 request riêng (`POST` và `DELETE`), cả 2 assert `status` thuộc `[404, 405]`. |
| `ORDER-SEC-07` | `VALID` | Kiểm tra từ chối `Content-Type: text/plain` và đảm bảo server không crash `500`. | Bổ sung assertion `status !== 500`. |
| `ORDER-SEC-08` | `VALID` | Kiểm tra malformed JSON trả `400` dạng JSON, không lộ HTML stack trace. | Bổ sung assertion kiểm tra `Content-Type: application/json`. |

### Phần 3.4 — Schema Validation (`ORDER-SCH-01` → `ORDER-SCH-05`)

| TC_ID | Audit Label | Lý do đánh giá (Reasoning) | Chỉnh sửa (Correction) |
| :--- | :---: | :--- | :--- |
| `ORDER-SCH-01` | `VALID` | Kiểm tra schema chuẩn `200 OK` (`message`). | Dùng đơn mới ở trạng thái `pending`. |
| `ORDER-SCH-02` | `VALID` | Kiểm tra schema lỗi `400` khi chuyển trạng thái sai. | Giữ nguyên. |
| `ORDER-SCH-03` | `VALID` | Kiểm tra schema lỗi `401` khi thiếu token. | Giữ nguyên. |
| `ORDER-SCH-04` | `INCOMPLETE` | Gộp 2 nguồn phát sinh `403` khác nhau (User thường gọi Admin API vs JWT sai chữ ký). | Tách rõ: test schema `403` cho trường hợp JWT sai chữ ký (`invalid.token.sig`), và đối chiếu riêng trường hợp User role tại `ORDER-SEC-03`. |
| `ORDER-SCH-05` | `VALID` | Kiểm tra schema lỗi `404` khi đơn hàng không tồn tại. | Giữ nguyên. |
