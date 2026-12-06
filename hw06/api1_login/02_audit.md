# API 1: `POST /api/login` (FR-02) — Human Audit Report

- **Reviewed file:** `hw06/api1_login/01_ai_generated.md` (39 AI-generated test cases)
- **Reviewer:** Student `23120279` *(bản nháp — sinh viên rà soát và chỉnh sửa trước khi commit)*

## Tóm tắt kết quả Audit

| Audit Label | Số lượng | Tỷ lệ |
| :--- | :---: | :---: |
| `VALID` | 24 | 61.5% |
| `INCOMPLETE` | 13 | 33.3% |
| `INVALID` | 2 | 5.1% |
| **Tổng cộng** | **39** | **100%** |

---

## Chi tiết đánh giá từng Test Case

### Phần 1.1 — Domain Partitions (`LOGIN-DP-01` → `LOGIN-DP-15`)

| TC_ID | Audit Label | Lý do đánh giá (Reasoning) | Chỉnh sửa (Correction) |
| :--- | :---: | :--- | :--- |
| `LOGIN-DP-01` | `VALID` | Bao phủ happy path cho tài khoản User mặc định đúng theo đặc tả. | Giữ nguyên; gắn header `X-Student-Id: 23120279`. |
| `LOGIN-DP-02` | `VALID` | Bao phủ happy path cho tài khoản Admin mặc định đúng theo đặc tả. | Giữ nguyên; gắn header `X-Student-Id: 23120279`. |
| `LOGIN-DP-03` | `INCOMPLETE` | Dùng chung tài khoản `test@eshop.com` khi test sai mật khẩu sẽ làm tăng `login_attempts`, dễ gây nhiễu các test case chạy sau; thiếu precondition tài khoản chưa bị khóa. | Dùng tài khoản đăng ký riêng qua `POST /api/register` (hoặc reset trạng thái bằng login đúng ngay sau case này). |
| `LOGIN-DP-04` | `VALID` | Kiểm tra tốt trường hợp email đúng định dạng nhưng chưa tồn tại và yêu cầu thông báo lỗi chung. | Giữ nguyên. |
| `LOGIN-DP-05` | `INCOMPLETE` | AI mặc định kỳ vọng `400`, nhưng `api_specification.md` không tách rõ `400` vs `401` khi sai định dạng email (FR-02 chủ yếu nói validate `type="email"` ở form). | Giữ kỳ vọng chuẩn REST `400 Bad Request` cho input sai định dạng; ghi chú nếu backend trả `401` thì phân loại là thiếu server-side input validation. |
| `LOGIN-DP-06` | `VALID` | Thiếu/rỗng `email` phải bị từ chối ở tầng API. | Giữ nguyên (assert `status === 400`, không chấp nhận `200`/`500`). |
| `LOGIN-DP-07` | `VALID` | Thiếu/rỗng `password` phải bị từ chối ở tầng API. | Giữ nguyên (dùng user riêng để tránh tăng `login_attempts` của `test@eshop.com`). |
| `LOGIN-DP-08` | `VALID` | Thiếu key bắt buộc `email` trong JSON body. | Giữ nguyên. |
| `LOGIN-DP-09` | `VALID` | Thiếu key bắt buộc `password` trong JSON body. | Giữ nguyên (dùng user riêng để tránh side-effect lên `test@eshop.com`). |
| `LOGIN-DP-10` | `VALID` | Body rỗng `{}` kiểm tra biên tối thiểu của JSON payload. | Giữ nguyên. |
| `LOGIN-DP-11` | `VALID` | Giá trị `null` cho cả 2 trường bắt buộc là phân hoạch lỗi hợp lệ. | Giữ nguyên. |
| `LOGIN-DP-12` | `VALID` | Sai kiểu dữ liệu (`number`, `boolean`) kiểm tra độ bền parser/validation. | Giữ nguyên. |
| `LOGIN-DP-13` | `INCOMPLETE` | Kỳ vọng viết mơ hồ (*"từ chối hoặc trim tùy đặc tả"*), không có tiêu chí PASS/FAIL rõ ràng để tự động hóa. | Sửa kỳ vọng dứt khoát: trả `400` hoặc `401` (từ chối chuỗi email có khoảng trắng thừa không hợp lệ theo định dạng email chuẩn). |
| `LOGIN-DP-14` | `INVALID` | AI tự suy đoán cứng `200 OK` (case-insensitive email) dù `api_specification.md` và `README.md` không cam kết chuẩn hóa chữ hoa/thường cho email khi đăng nhập. | Đánh dấu suy đoán ngoài đặc tả; sửa lại kỳ vọng thành kiểm tra tính nhất quán chuẩn hóa email (theo RFC, nếu hệ thống không chuẩn hóa và trả `401`, cần báo nhận xét về đặc tả thay vì tự khẳng định bắt buộc `200`). |
| `LOGIN-DP-15` | `INCOMPLETE` | Dữ liệu mẫu viết rút gọn `"aaa...a@eshop.com"`, không thể thực thi trực tiếp; kỳ vọng `400 / 401` cần nêu rõ ràng hơn. | Sinh động chuỗi 300 ký tự bằng Pre-request Script (`"a".repeat(285) + "@eshop.com"` và `"P".repeat(300)`), assert `status` thuộc `[400, 401]` và không `500`. |

### Phần 1.2 — State Transitions (`LOGIN-ST-01` → `LOGIN-ST-09`)

| TC_ID | Audit Label | Lý do đánh giá (Reasoning) | Chỉnh sửa (Correction) |
| :--- | :---: | :--- | :--- |
| `LOGIN-ST-01` | `INCOMPLETE` | Dùng tài khoản seed `test@eshop.com` không cô lập trạng thái ban đầu (`login_attempts` có thể đã > 0 từ case trước). | Sửa precondition: tạo tài khoản mới độc lập (`st_user_1@eshop.com`) qua `POST /api/register` trước khi chạy chuỗi. |
| `LOGIN-ST-02` | `INCOMPLETE` | Thiếu cô lập tài khoản và chưa gắn rõ bước tiếp theo chứng minh sau lần sai 2 tài khoản thực sự chưa bị khóa. | Chạy trên cùng `st_user_1@eshop.com` ngay sau `ST-01`, sau đó nối tiếp `ST-03` để chứng minh chưa bị khóa ở lần sai 2. |
| `LOGIN-ST-03` | `INCOMPLETE` | Dùng chung `test@eshop.com`, phụ thuộc trạng thái `Failed-2` nhưng không có bước setup độc lập nếu chạy riêng lẻ. | Chạy ngay trên `st_user_1@eshop.com` (đã sai đúng 2 lần ở `ST-01`, `ST-02`), kỳ vọng `200 OK` và reset bộ đếm. |
| `LOGIN-ST-04` | `INCOMPLETE` | Thiếu cô lập tài khoản test riêng; đồng thời chưa xác nhận trạng thái `Locked` kéo dài đúng 30 giây. | Tạo user riêng `st_user_2@eshop.com`, gửi sai 3 lần liên tiếp; dùng `ST-05` và `EXT-02` để xác nhận khóa đúng 30s. |
| `LOGIN-ST-05` | `VALID` | Kiểm tra đúng trạng thái bị chặn `403` ngay cả khi nhập mật khẩu đúng trong thời gian đang khóa. | Chạy trên `st_user_2@eshop.com` ngay sau `ST-04` (`t < 30s`). |
| `LOGIN-ST-06` | `VALID` | Kiểm tra giữ nguyên mã `403` khi nhập mật khẩu sai lúc đang bị khóa. | Chạy trên `st_user_2@eshop.com` ngay sau `ST-05` (`t < 30s`). |
| `LOGIN-ST-07` | `INCOMPLETE` | Chỉ mô tả *"đã chờ qua 30 giây"* nhưng không chỉ rõ kỹ thuật chờ tự động khi chạy Postman/Newman và thiếu cô lập user. | Dùng Pre-request `setTimeout(..., 31000)` trên `st_user_2@eshop.com` (hoặc tách sang `LOGIN-EXT-02` có đo thời gian chính xác). |
| `LOGIN-ST-08` | `INVALID` | AI tự giả định sau khi hết 30s khóa mà nhập **mật khẩu sai** thì hệ thống phải tự reset bộ đếm về 1; thực tế FR-02 chỉ quy định *"sai từ 3 lần trở lên liên tiếp → khóa 30s"*, không quy định hết 30s sẽ reset bộ đếm khi chưa đăng nhập đúng. | Sửa lại thành 2 trường hợp rõ ràng: kiểm tra hành vi sau khi hết khóa phải đăng nhập đúng để reset, hoặc ghi nhận đặc tả còn mơ hồ ở nhánh hết khóa + sai tiếp. |
| `LOGIN-ST-09` | `VALID` | Kiểm tra cô lập khóa tài khoản giữa User A và User B là hợp lệ và cần thiết. | Dùng `st_user_2@eshop.com` (đang bị khóa) và đăng nhập `admin@eshop.com` kỳ vọng `200 OK`. |

### Phần 1.3 — Security (`LOGIN-SEC-01` → `LOGIN-SEC-09`)

| TC_ID | Audit Label | Lý do đánh giá (Reasoning) | Chỉnh sửa (Correction) |
| :--- | :---: | :--- | :--- |
| `LOGIN-SEC-01` | `VALID` | Kiểm tra SQL Injection kinh điển ở tham số `email` (`SEC-05`). | Giữ nguyên. |
| `LOGIN-SEC-02` | `VALID` | Kiểm tra SQL Injection ở tham số `password` với tài khoản `admin@eshop.com` (`SEC-05`). | Chạy trên user test riêng để không làm khóa `admin@eshop.com`, giữ nguyên payload SQLi. |
| `LOGIN-SEC-03` | `INCOMPLETE` | Gộp 2 tầng kiểm tra (HTTP response không lộ `password` + CSDL không lưu plaintext theo `SEC-01`) vào 1 API test case. | Tách rõ: trong Postman/Newman kiểm tra response `user` không chứa `password` và `reset_token`; việc kiểm tra lưu plaintext trong SQLite (`SEC-01`) thực hiện bằng đối chiếu kết quả response/DB và ghi vào Bug Report nếu phát hiện. |
| `LOGIN-SEC-04` | `INCOMPLETE` | Yêu cầu so sánh 2 response nhưng chưa tách thành 2 bước lưu biến để tự động hóa assertion. | Bước 1 gọi với email không tồn tại, lưu `error` vào biến `err_nonexist`; Bước 2 gọi sai mật khẩu trên user riêng, assert `res.error === err_nonexist` và cùng status `401`. |
| `LOGIN-SEC-05` | `INCOMPLETE` | Chứa 2 request và 2 expected status (`200 / 403`) trong cùng 1 test case. | Tách rõ: lấy `token` từ `LOGIN-DP-01`, chỉnh sửa 1 ký tự ở payload/chữ ký trong Pre-request, gửi `GET /api/users/me` và assert duy nhất `403 Forbidden`. |
| `LOGIN-SEC-06` | `VALID` | Kiểm tra Mass Assignment / Parameter Pollution khi gửi kèm `"role": "admin"`. | Giữ nguyên. |
| `LOGIN-SEC-07` | `VALID` | Kiểm tra từ chối phương thức `GET /api/login` để tránh lộ mật khẩu trên URL/log. | Giữ nguyên (assert `status` thuộc `[404, 405]`). |
| `LOGIN-SEC-08` | `VALID` | Kiểm tra từ chối request sai `Content-Type: text/plain` và đảm bảo server không crash `500`. | Bổ sung rõ assertion `status !== 500` và `status` thuộc `[400, 415]`. |
| `LOGIN-SEC-09` | `VALID` | Kiểm tra xử lý malformed JSON an toàn, trả `400` dạng JSON và không lộ stack trace HTML. | Bổ sung assertion kiểm tra `Content-Type` là `application/json` và body không chứa thẻ `<html>` hay `SyntaxError` stack trace. |

### Phần 1.4 — Schema Validation (`LOGIN-SCH-01` → `LOGIN-SCH-06`)

| TC_ID | Audit Label | Lý do đánh giá (Reasoning) | Chỉnh sửa (Correction) |
| :--- | :---: | :--- | :--- |
| `LOGIN-SCH-01` | `VALID` | Kiểm tra đầy đủ `Content-Type` và cấu trúc JSON top-level cho `200 OK`. | Giữ nguyên. |
| `LOGIN-SCH-02` | `VALID` | Kiểm tra chính xác kiểu dữ liệu từng trường cơ bản trong object `user`. | Giữ nguyên. |
| `LOGIN-SCH-03` | `VALID` | Rất quan trọng: phát hiện rò rỉ trường nhạy cảm nội bộ (`password`, `reset_token`, `login_attempts`, `locked_until`). | Giữ nguyên. |
| `LOGIN-SCH-04` | `VALID` | Kiểm tra định dạng 3 phần Base64URL của JWT và đối chiếu claim `id`, `role` với `user`. | Giữ nguyên. |
| `LOGIN-SCH-05` | `VALID` | Kiểm tra schema lỗi `401` không rò rỉ `token`/`user`/`stack`. | Dùng user riêng khi gửi sai mật khẩu để tránh ảnh hưởng `test@eshop.com`. |
| `LOGIN-SCH-06` | `INCOMPLETE` | Thiếu precondition cụ thể cách đưa tài khoản vào trạng thái `Locked` trước khi kiểm tra schema `403`. | Bổ sung precondition: sử dụng tài khoản `st_user_2@eshop.com` ngay sau khi kích hoạt khóa ở `LOGIN-ST-04`. |
