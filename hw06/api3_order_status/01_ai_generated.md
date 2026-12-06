# API 3: `PUT /api/admin/orders/:id/status` (FR-18 + FR-10) — AI-Generated Test Cases

- **Endpoint:** `PUT http://localhost:3000/api/admin/orders/:id/status`
- **Spec Reference:** `api_specification.md` (Section 6.2), `README.md` (FR-10, FR-12, FR-18, SEC-01–SEC-07)
- **Header bắt buộc (mọi request):** `Content-Type: application/json`, `Authorization: Bearer <admin_token>`, `X-Student-Id: 23120279`

---

## Phần 3.1 — Domain Partitions (EP & BVA cho `:id` và `status`)

| TC_ID | Category | Technique | Precondition / State | Action / Request Body | Expected Status | Expected Result |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `ORDER-DP-01` | Domain Partition | EP (Valid `:id` & `status`) | Admin đã đăng nhập; đơn hàng `:id` tồn tại ở trạng thái `pending` | `PUT /api/admin/orders/<id>/status` với `{"status":"confirmed"}` | `200` | Cập nhật trạng thái thành công (`message: "Order status updated"`) |
| `ORDER-DP-02` | Domain Partition | EP (Non-existent `:id`) | Admin đã đăng nhập; đơn hàng `999999` không tồn tại | `PUT /api/admin/orders/999999/status` với `{"status":"confirmed"}` | `404` | Từ chối với thông báo `Order not found` |
| `ORDER-DP-03` | Domain Partition | BVA (`:id = 0`) | Admin đã đăng nhập (SQLite autoincrement bắt đầu từ `1`) | `PUT /api/admin/orders/0/status` với `{"status":"confirmed"}` | `404` / `400` | Không tìm thấy đơn hàng hoặc từ chối ID không hợp lệ |
| `ORDER-DP-04` | Domain Partition | BVA (`:id = -1`, âm) | Admin đã đăng nhập | `PUT /api/admin/orders/-1/status` với `{"status":"confirmed"}` | `400` / `404` | Từ chối ID âm, không gây lỗi `500` |
| `ORDER-DP-05` | Domain Partition | EP (Wrong Type `:id = "abc"`) | Admin đã đăng nhập | `PUT /api/admin/orders/abc/status` với `{"status":"confirmed"}` | `400` / `404` | Từ chối ID không phải số nguyên, không trả `500` |
| `ORDER-DP-06` | Domain Partition | EP (Invalid Enum `status`) | Admin đã đăng nhập; đơn `:id` ở trạng thái `pending` | `PUT /api/admin/orders/<id>/status` với `{"status":"processing"}` | `400` | Từ chối do `status` không thuộc 5 trạng thái hợp lệ |
| `ORDER-DP-07` | Domain Partition | BVA (Uppercase `status`) | Admin đã đăng nhập; đơn `:id` ở trạng thái `pending` | `PUT /api/admin/orders/<id>/status` với `{"status":"CONFIRMED"}` | `400` | Từ chối do sai định dạng chữ thường của enum trạng thái |
| `ORDER-DP-08` | Domain Partition | BVA (Empty `status`) | Admin đã đăng nhập; đơn `:id` ở trạng thái `pending` | `PUT /api/admin/orders/<id>/status` với `{"status":""}` | `400` | Từ chối do `status` rỗng |
| `ORDER-DP-09` | Domain Partition | EP (Missing `status` Field) | Admin đã đăng nhập; đơn `:id` ở trạng thái `pending` | `PUT /api/admin/orders/<id>/status` với `{"state":"confirmed"}` | `400` | Từ chối do thiếu trường bắt buộc `status` |
| `ORDER-DP-10` | Domain Partition | EP (`null` / Wrong Type `status`) | Admin đã đăng nhập; đơn `:id` ở trạng thái `pending` | `PUT /api/admin/orders/<id>/status` với `{"status":null}` và `{"status":123}` | `400` | Từ chối do sai kiểu dữ liệu, không trả `500` |
| `ORDER-DP-11` | Domain Partition | BVA (Empty Body) | Admin đã đăng nhập; đơn `:id` ở trạng thái `pending` | `PUT /api/admin/orders/<id>/status` với `{}` | `400` | Từ chối do body rỗng thiếu `status` |

---

## Phần 3.2 — State Transitions (FR-10 Order State Machine)

| TC_ID | Category | Technique | Precondition / State | Action / Request Body | Expected Status | Expected Result |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `ORDER-ST-01` | State Transition | Valid Transition (`pending → confirmed`) | Đơn hàng ở trạng thái `pending` | `{"status":"confirmed"}` | `200` | Chuyển sang `confirmed` thành công |
| `ORDER-ST-02` | State Transition | Valid Transition (`pending → canceled`) | Đơn hàng ở trạng thái `pending` | `{"status":"canceled"}` | `200` | Chuyển sang `canceled` thành công |
| `ORDER-ST-03` | State Transition | Valid Transition (`confirmed → shipping`) | Đơn hàng ở trạng thái `confirmed` | `{"status":"shipping"}` | `200` | Chuyển sang `shipping` thành công |
| `ORDER-ST-04` | State Transition | Valid Transition (`confirmed → canceled`) | Đơn hàng ở trạng thái `confirmed` | `{"status":"canceled"}` | `200` | Chuyển sang `canceled` thành công |
| `ORDER-ST-05` | State Transition | Valid Transition (`shipping → delivered`) | Đơn hàng ở trạng thái `shipping` | `{"status":"delivered"}` | `200` | Chuyển sang `delivered` thành công |
| `ORDER-ST-06` | State Transition | Invalid Skip (`pending → shipping`) | Đơn hàng ở trạng thái `pending` | `{"status":"shipping"}` | `400` | Từ chối nhảy cóc qua bước `confirmed` |
| `ORDER-ST-07` | State Transition | Invalid Skip (`pending → delivered`) | Đơn hàng ở trạng thái `pending` | `{"status":"delivered"}` | `400` | Từ chối nhảy thẳng sang `delivered` |
| `ORDER-ST-08` | State Transition | Invalid Skip (`confirmed → delivered`) | Đơn hàng ở trạng thái `confirmed` | `{"status":"delivered"}` | `400` | Từ chối nhảy cóc qua bước `shipping` |
| `ORDER-ST-09` | State Transition | Invalid Backward (`confirmed → pending`) | Đơn hàng ở trạng thái `confirmed` | `{"status":"pending"}` | `400` | Từ chối quay ngược trạng thái |
| `ORDER-ST-10` | State Transition | Invalid Backward (`shipping → confirmed`) | Đơn hàng ở trạng thái `shipping` | `{"status":"confirmed"}` | `400` | Từ chối quay ngược từ `shipping` về `confirmed` |
| `ORDER-ST-11` | State Transition | Invalid Backward (`shipping → pending`) | Đơn hàng ở trạng thái `shipping` | `{"status":"pending"}` | `400` | Từ chối quay ngược từ `shipping` về `pending` |
| `ORDER-ST-12` | State Transition | Invalid Self-Loop (`pending → pending`) | Đơn hàng ở trạng thái `pending` | `{"status":"pending"}` | `400` | Từ chối chuyển đổi lặp lại chính trạng thái hiện tại |
| `ORDER-ST-13` | State Transition | Final State Lock (`delivered → shipping`) | Đơn hàng ở trạng thái kết thúc `delivered` | `{"status":"shipping"}` | `400` | Từ chối thoát khỏi trạng thái kết thúc `delivered` |
| `ORDER-ST-14` | State Transition | Final State Lock (`delivered → pending`) | Đơn hàng ở trạng thái kết thúc `delivered` | `{"status":"pending"}` | `400` | Từ chối thoát khỏi trạng thái kết thúc `delivered` |
| `ORDER-ST-15` | State Transition | Final State Lock (`canceled → confirmed`) | Đơn hàng ở trạng thái kết thúc `canceled` | `{"status":"confirmed"}` | `400` | Từ chối thoát khỏi trạng thái kết thúc `canceled` |

---

## Phần 3.3 — Security (`SEC-02`, `SEC-03`, `SEC-05`, Access Control)

| TC_ID | Category | Technique | Precondition / State | Action / Request Body | Expected Status | Expected Result |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `ORDER-SEC-01` | Security | Missing Auth (`SEC-02`, `FR-12`) | Không gắn header `Authorization`; đơn `:id` đang `pending` | `PUT /api/admin/orders/<id>/status` với `{"status":"confirmed"}` | `401` | Từ chối do chưa cung cấp JWT Token |
| `ORDER-SEC-02` | Security | Invalid JWT (`SEC-02`) | Header `Authorization: Bearer invalid.token.sig` | `PUT /api/admin/orders/<id>/status` với `{"status":"confirmed"}` | `403` | Từ chối do JWT sai chữ ký / không hợp lệ |
| `ORDER-SEC-03` | Security | Privilege Escalation / BFLA (`SEC-03`, `FR-12`) | Đăng nhập bằng tài khoản User thường (`test@eshop.com`, `role="user"`); đơn `:id` đang `pending` | Dùng JWT của User thường gọi `PUT /api/admin/orders/<id>/status` với `{"status":"confirmed"}` | `403` | Từ chối truy cập do tài khoản không có quyền `role = 'admin'`; trạng thái đơn không đổi |
| `ORDER-SEC-04` | Security | SQL Injection in Path `:id` (`SEC-05`) | Admin đã đăng nhập | `PUT /api/admin/orders/1%20OR%201=1/status` với `{"status":"confirmed"}` | `404` / `400` | Không khớp toàn bộ bảng `orders`, không trả `500` hay lỗi SQL |
| `ORDER-SEC-05` | Security | SQL Injection in `status` (`SEC-05`) | Admin đã đăng nhập; đơn `:id` đang `pending` | `PUT /api/admin/orders/<id>/status` với `{"status":"confirmed'; DROP TABLE orders; --"}` | `400` | Từ chối trạng thái không hợp lệ, không thực thi SQL độc hại |
| `ORDER-SEC-06` | Security | HTTP Method Tampering | Endpoint chỉ hỗ trợ `PUT` | Gửi `POST /api/admin/orders/<id>/status` (và `DELETE`) với JWT Admin | `404` / `405` | Từ chối phương thức không được hỗ trợ |
| `ORDER-SEC-07` | Security | Invalid `Content-Type` | Endpoint yêu cầu JSON | `Content-Type: text/plain`, body `status=confirmed` | `400` / `415` | Từ chối request không đúng `Content-Type`, không crash `500` |
| `ORDER-SEC-08` | Security | Malformed JSON / Error Leakage | Endpoint parse JSON | `Content-Type: application/json`, body lỗi cú pháp `{"status":"confirmed"` | `400` | Trả JSON lỗi `400 Bad Request`, không trả `500` hay lộ HTML stack trace |

---

## Phần 3.4 — Schema Validation

| TC_ID | Category | Technique | Precondition / State | Action / Request Body | Expected Status | Expected Result |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `ORDER-SCH-01` | Schema Validation | `200 OK` Response Schema | Admin đã đăng nhập; đơn `:id` ở trạng thái `pending` | `PUT /api/admin/orders/<id>/status` với `{"status":"confirmed"}` | `200` | `Content-Type` chứa `application/json`; body là JSON object chứa `message` (non-empty string), không có `error` hay `stack` |
| `ORDER-SCH-02` | Schema Validation | `400 Bad Request` Error Schema | Admin đã đăng nhập; đơn `:id` ở trạng thái `pending` | `PUT /api/admin/orders/<id>/status` với `{"status":"delivered"}` (chuyển sai) | `400` | `Content-Type: application/json`; body chứa `error` (non-empty string nêu rõ chuyển trạng thái không hợp lệ), không có `message` hay `stack` |
| `ORDER-SCH-03` | Schema Validation | `401 Unauthorized` Error Schema | Không gửi header `Authorization` | `PUT /api/admin/orders/<id>/status` với `{"status":"confirmed"}` | `401` | `Content-Type: application/json`; body chứa `error` (non-empty string), không lộ thông tin nội bộ |
| `ORDER-SCH-04` | Schema Validation | `403 Forbidden` Error Schema | Dùng JWT của User thường hoặc JWT không hợp lệ | `PUT /api/admin/orders/<id>/status` với `{"status":"confirmed"}` | `403` | `Content-Type: application/json`; body chứa `error` (non-empty string), không lộ stack trace hay thông tin đơn hàng |
| `ORDER-SCH-05` | Schema Validation | `404 Not Found` Error Schema | Admin đã đăng nhập; đơn `999999` không tồn tại | `PUT /api/admin/orders/999999/status` với `{"status":"confirmed"}` | `404` | `Content-Type: application/json`; body chứa `error` (`"Order not found"`), không chứa `message` hay `stack` |
