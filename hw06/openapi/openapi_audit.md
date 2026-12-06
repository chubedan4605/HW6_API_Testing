# Audit of AI-Converted OpenAPI 3.0.3 Specification

- **Audited File:** `hw06/openapi/eshop_openapi.yaml`
- **Source Files:** `api_specification.md` + `README.md` (FR-01–FR-19, `SEC-01`–`SEC-07`)
- **Reviewer:** Nguyễn Lê Quang Kan (`23120279`)

## Các điểm phát hiện và chỉnh sửa khi Audit bản chuyển đổi OpenAPI

| # | Mục / Endpoint | Trạng thái Audit | Phát hiện & Chỉnh sửa |
| :---: | :--- | :---: | :--- |
| 1 | `POST /api/apply-coupon` (`security` & `user_id`) | `CORRECTED` | Trong `api_specification.md` mục 5.1 không nhắc header `Authorization` nhưng lại có `user_id` trong body, gây mâu thuẫn với FR-09 (C4 bắt buộc JWT) và `SEC-02`. Đã bổ sung `security: [{ BearerAuth: [] }]`, mã lỗi `401`/`403`, và ghi chú `user_id` là trường legacy cần lấy từ JWT để chống IDOR. |
| 2 | `POST /api/login` (`UserPublic` schema) | `CORRECTED` | `api_specification.md` chỉ ghi chung *"thông tin `user`"*. Khi chuyển OpenAPI cần đặt rõ `additionalProperties: false` và chỉ liệt kê các trường công khai (`id`, `name`, `email`, `role`, `shipping_address`, `phone`) nhằm phản ánh đúng `SEC-01` (cấm lộ `password`, `reset_token`). |
| 3 | `POST /api/coupon-usage` | `GAP NOTED` | Endpoint `POST /api/coupon-usage` tồn tại trong `backend/server.js` (cần thiết để ghi nhận lượt dùng cho FR-09 C5) nhưng **không được tài liệu hóa trong `api_specification.md`**. Ghi nhận là lỗ hổng tài liệu (Undocumented Endpoint) thay vì âm thầm bịa thêm ngoài spec gốc. |
| 4 | `PUT /api/admin/orders/{id}/status` | `VALID` | Đã phản ánh đủ enum 5 trạng thái (`pending`, `confirmed`, `shipping`, `delivered`, `canceled`), yêu cầu `BearerAuth` + `role='admin'` (FR-12, `SEC-03`), và đủ 5 mã phản hồi `200`/`400`/`401`/`403`/`404`. |
| 5 | `GET /api/orders/{id}` & Admin `/api/products` | `CORRECTED` | Bổ sung `security: [{ BearerAuth: [] }]` cho các endpoint thao tác dữ liệu theo đúng yêu cầu FR-12 và `SEC-02`/`SEC-03` (dù `api_specification.md` ghi thiếu mục Header ở phần 3.3). |
| 6 | Mandatory HW06 Header (`X-Student-Id`) | `VALID` | Đã khai báo component parameter `StudentIdHeader` (`required: true`, example `"23120279"`) gắn cho cả 3 API trọng tâm kiểm thử. |
