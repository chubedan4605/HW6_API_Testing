# API 1: `POST /api/login` (FR-02) — AI-Generated Test Cases

- **Endpoint:** `POST http://localhost:3000/api/login`
- **Spec Reference:** `api_specification.md` (Section 1.2), `README.md` (FR-02, SEC-01–SEC-07)
- **Header bắt buộc (mọi request):** `Content-Type: application/json`, `X-Student-Id: 23120279`

---

## Phần 1.1 — Domain Partitions (EP & BVA)

| TC_ID | Category | Technique | Scenario | Request Body | Expected Status | Expected Result |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `LOGIN-DP-01` | Domain Partition | EP (Valid) | Đăng nhập hợp lệ với tài khoản User mặc định | `{"email":"test@eshop.com","password":"Test1234!"}` | `200` | Trả về `token` (JWT hợp lệ) và object `user` có `email="test@eshop.com"`, `role="user"` |
| `LOGIN-DP-02` | Domain Partition | EP (Valid) | Đăng nhập hợp lệ với tài khoản Admin mặc định | `{"email":"admin@eshop.com","password":"Admin123!"}` | `200` | Trả về `token` (JWT hợp lệ) và object `user` có `email="admin@eshop.com"`, `role="admin"` |
| `LOGIN-DP-03` | Domain Partition | EP (Invalid) | Email tồn tại, mật khẩu sai | `{"email":"test@eshop.com","password":"WrongPassword1!"}` | `401` | Từ chối đăng nhập, trả thông báo lỗi chung (không lộ nguyên nhân cụ thể) |
| `LOGIN-DP-04` | Domain Partition | EP (Invalid) | Email đúng định dạng nhưng chưa đăng ký | `{"email":"unknown@eshop.com","password":"Test1234!"}` | `401` | Từ chối đăng nhập, trả thông báo lỗi chung giống `LOGIN-DP-03` |
| `LOGIN-DP-05` | Domain Partition | EP (Invalid) | Email sai định dạng (thiếu `@` và domain) | `{"email":"invalid-email","password":"Test1234!"}` | `400` | Từ chối do sai định dạng email |
| `LOGIN-DP-06` | Domain Partition | EP / BVA (Empty) | Trường `email` là chuỗi rỗng `""` | `{"email":"","password":"Test1234!"}` | `400` | Từ chối do thiếu/rỗng email |
| `LOGIN-DP-07` | Domain Partition | EP / BVA (Empty) | Trường `password` là chuỗi rỗng `""` | `{"email":"test@eshop.com","password":""}` | `400` | Từ chối do thiếu/rỗng mật khẩu |
| `LOGIN-DP-08` | Domain Partition | EP (Missing Field) | Thiếu trường `email` trong body | `{"password":"Test1234!"}` | `400` | Từ chối do thiếu trường bắt buộc `email` |
| `LOGIN-DP-09` | Domain Partition | EP (Missing Field) | Thiếu trường `password` trong body | `{"email":"test@eshop.com"}` | `400` | Từ chối do thiếu trường bắt buộc `password` |
| `LOGIN-DP-10` | Domain Partition | BVA (Empty Body) | Request body là JSON rỗng `{}` | `{}` | `400` | Từ chối do thiếu cả `email` và `password` |
| `LOGIN-DP-11` | Domain Partition | EP (Null Value) | `email` và `password` đều là `null` | `{"email":null,"password":null}` | `400` | Từ chối, không phát sinh lỗi `500` |
| `LOGIN-DP-12` | Domain Partition | EP (Wrong Type) | Sai kiểu dữ liệu (`email` là số, `password` là boolean) | `{"email":12345,"password":true}` | `400` | Từ chối do sai kiểu dữ liệu, không trả `500` |
| `LOGIN-DP-13` | Domain Partition | BVA (Whitespace) | Email có khoảng trắng thừa ở đầu và cuối | `{"email":"  test@eshop.com  ","password":"Test1234!"}` | `401` | Từ chối (không khớp email chuẩn) hoặc trim hợp lệ theo đặc tả |
| `LOGIN-DP-14` | Domain Partition | BVA (Case) | Email viết in hoa toàn bộ | `{"email":"TEST@ESHOP.COM","password":"Test1234!"}` | `200` | Đăng nhập thành công (email không phân biệt hoa thường) |
| `LOGIN-DP-15` | Domain Partition | BVA (Max Length) | Email và password siêu dài (300 ký tự) | `{"email":"aaa...a@eshop.com","password":"P...300chars"}` | `400` / `401` | Từ chối an toàn, không crash server (`500`) |

---

## Phần 1.2 — State Transitions (FR-02: Account Lockout Lifecycle)

| TC_ID | Category | Technique | Precondition / State | Action / Request Body | Expected Status | Expected Result |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `LOGIN-ST-01` | State Transition | State Transition (0 → 1) | Tài khoản ở trạng thái `Active` (`login_attempts = 0`, chưa khóa) | Gửi `POST /api/login` với mật khẩu sai lần 1: `{"email":"test@eshop.com","password":"Wrong1!"}` | `401` | Từ chối đăng nhập; `login_attempts` tăng lên `1` (+1), tài khoản chưa bị khóa |
| `LOGIN-ST-02` | State Transition | State Transition (1 → 2) | Tài khoản ở trạng thái `Failed-1` (`login_attempts = 1`) | Gửi `POST /api/login` với mật khẩu sai lần 2: `{"email":"test@eshop.com","password":"Wrong2!"}` | `401` | Từ chối đăng nhập; `login_attempts` tăng lên `2` (+1), tài khoản **vẫn chưa bị khóa** |
| `LOGIN-ST-03` | State Transition | State Transition (2 → Reset 0) | Tài khoản ở trạng thái `Failed-2` (`login_attempts = 2`, chưa khóa) | Gửi `POST /api/login` với mật khẩu đúng: `{"email":"test@eshop.com","password":"Test1234!"}` | `200` | Đăng nhập thành công, trả về JWT `token`, reset `login_attempts = 0` và `locked_until = NULL` |
| `LOGIN-ST-04` | State Transition | State Transition (2 → Locked) | Tài khoản ở trạng thái `Failed-2` (`login_attempts = 2`) | Gửi `POST /api/login` với mật khẩu sai lần 3 liên tiếp: `{"email":"test@eshop.com","password":"Wrong3!"}` | `401` | Từ chối đăng nhập; `login_attempts = 3`, tài khoản chuyển sang trạng thái `Locked` trong **30 giây** |
| `LOGIN-ST-05` | State Transition | State Transition (Locked → Blocked) | Tài khoản đang ở trạng thái `Locked` (trong khoảng `< 30s` sau lần sai thứ 3) | Gửi `POST /api/login` với **mật khẩu đúng**: `{"email":"test@eshop.com","password":"Test1234!"}` | `403` | Từ chối đăng nhập với thông báo tài khoản đang bị khóa; không cấp `token` |
| `LOGIN-ST-06` | State Transition | State Transition (Locked → Locked) | Tài khoản đang ở trạng thái `Locked` (trong khoảng `< 30s`) | Gửi `POST /api/login` với **mật khẩu sai**: `{"email":"test@eshop.com","password":"Wrong4!"}` | `403` | Giữ nguyên trạng thái bị khóa, trả về lỗi tài khoản đang bị khóa (không trả `401` thông thường) |
| `LOGIN-ST-07` | State Transition | State Transition (Locked → Unlocked) | Tài khoản từng bị `Locked`, đã chờ qua **30 giây** (`t > 30s`) | Gửi `POST /api/login` với **mật khẩu đúng**: `{"email":"test@eshop.com","password":"Test1234!"}` | `200` | Tự động mở khóa, đăng nhập thành công, trả về JWT `token`, reset `login_attempts = 0` |
| `LOGIN-ST-08` | State Transition | State Transition (Expired Lock → Failed-1) | Tài khoản từng bị `Locked`, đã chờ qua **30 giây** (`t > 30s`) | Gửi `POST /api/login` với **mật khẩu sai** 1 lần: `{"email":"test@eshop.com","password":"WrongAfterUnlock!"}` | `401` | Từ chối đăng nhập, tính lại từ lần sai thứ 1 (chưa bị khóa lại ngay sau 1 lần sai) |
| `LOGIN-ST-09` | State Transition | Account Isolation | Tài khoản A (`test@eshop.com`) đang ở trạng thái `Locked` | Gửi `POST /api/login` bằng tài khoản B hợp lệ: `{"email":"admin@eshop.com","password":"Admin123!"}` | `200` | Tài khoản B đăng nhập bình thường; trạng thái khóa chỉ áp dụng riêng cho tài khoản A |

---

## Phần 1.3 — Security (`SEC-01`–`SEC-07`)

| TC_ID | Category | Technique | Precondition / State | Action / Request Body | Expected Status | Expected Result |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `LOGIN-SEC-01` | Security | SQL Injection (`SEC-05`) | Hệ thống có ít nhất 1 tài khoản hợp lệ | `POST /api/login` với `{"email":"' OR '1'='1' --","password":"any"}` | `401` | Không bypass đăng nhập, không trả `500` hay lộ thông báo lỗi SQL |
| `LOGIN-SEC-02` | Security | SQL Injection (`SEC-05`) | Tài khoản `admin@eshop.com` tồn tại | `POST /api/login` với `{"email":"admin@eshop.com","password":"' OR '1'='1"}` | `401` | Không bypass mật khẩu Admin, truy vấn được tham số hóa an toàn |
| `LOGIN-SEC-03` | Security | Sensitive Data Exposure (`SEC-01`) | Tài khoản `test@eshop.com` ở trạng thái `Active` | `POST /api/login` với `{"email":"test@eshop.com","password":"Test1234!"}` | `200` | Response `user` **không chứa** trường `password` (đặc biệt không lộ plaintext) hay `reset_token`; DB không lưu mật khẩu plaintext |
| `LOGIN-SEC-04` | Security | User Enumeration (`FR-02`) | `test@eshop.com` tồn tại, `notfound@eshop.com` không tồn tại | So sánh response giữa login sai pass (`test@eshop.com`) và login email chưa đăng ký (`notfound@eshop.com`) | `401` | Cả 2 trả về cùng HTTP status `401` và **cùng chuỗi thông báo lỗi chung**, không tiết lộ email có tồn tại |
| `LOGIN-SEC-05` | Security | JWT Validation (`SEC-02`) | Đăng nhập thành công lấy được JWT `token` | Giải mã JWT kiểm tra `id`, `role`; thử sửa payload/chữ ký rồi gọi `GET /api/users/me` | `200` / `403` | JWT gốc hợp lệ (đúng `role="user"`), JWT bị chỉnh sửa bị từ chối `403 Forbidden` |
| `LOGIN-SEC-06` | Security | Parameter Pollution / Role Escalation (`SEC-03`, `SEC-06`) | Tài khoản user thường `test@eshop.com` | `POST /api/login` với `{"email":"test@eshop.com","password":"Test1234!","role":"admin"}` | `200` | Bỏ qua trường thừa `role`; `user.role` và JWT claim vẫn là `"user"` |
| `LOGIN-SEC-07` | Security | HTTP Method Tampering | Endpoint chỉ hỗ trợ `POST` | Gửi `GET /api/login?email=test@eshop.com&password=Test1234!` | `404` / `405` | Từ chối method `GET`; không cho phép đăng nhập qua URL query string |
| `LOGIN-SEC-08` | Security | Content-Type Enforcement | Endpoint yêu cầu `application/json` | `POST /api/login` với `Content-Type: text/plain` và body `email=test@eshop.com&password=Test1234!` | `400` / `415` | Từ chối request không đúng định dạng JSON, không crash `500` |
| `LOGIN-SEC-09` | Security | Malformed JSON / Error Leakage | Endpoint parse JSON body | `POST /api/login` với `Content-Type: application/json` và body lỗi cú pháp `{"email":"test@eshop.com","password":` | `400` | Trả về JSON lỗi `400 Bad Request`, không trả `500` và không lộ stack trace HTML |

---

## Phần 1.4 — Schema Validation

| TC_ID | Category | Technique | Precondition / State | Action / Request Body | Expected Status | Expected Result |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `LOGIN-SCH-01` | Schema Validation | Top-level JSON Schema & Headers | Tài khoản `test@eshop.com` ở trạng thái `Active` | `POST /api/login` với `{"email":"test@eshop.com","password":"Test1234!"}` | `200` | Header `Content-Type` chứa `application/json`; body là JSON object gồm đủ 3 trường bắt buộc: `message` (string), `token` (non-empty string), `user` (object) |
| `LOGIN-SCH-02` | Schema Validation | Nested `user` Object Type Check | Tài khoản `test@eshop.com` ở trạng thái `Active` | `POST /api/login` với `{"email":"test@eshop.com","password":"Test1234!"}` | `200` | `user.id` là integer > 0, `user.name` là string, `user.email` là string khớp input, `user.role` thuộc enum `["user", "admin"]` |
| `LOGIN-SCH-03` | Schema Validation | Forbidden Fields Check | Tài khoản `test@eshop.com` ở trạng thái `Active` | `POST /api/login` với `{"email":"test@eshop.com","password":"Test1234!"}` | `200` | Object `user` **không được chứa** các trường nhạy cảm nội bộ: `password`, `reset_token`, `login_attempts`, `locked_until` |
| `LOGIN-SCH-04` | Schema Validation | JWT Structure & Claims Schema | Tài khoản `test@eshop.com` ở trạng thái `Active` | `POST /api/login` hợp lệ, tách và giải mã Base64URL phần header + payload của `token` | `200` | `token` có đúng 3 phần `header.payload.signature`; header có `alg`, `typ="JWT"`; payload có `id` (integer = `user.id`) và `role` (string = `user.role`) |
| `LOGIN-SCH-05` | Schema Validation | Error Schema (`401`) | Tài khoản `test@eshop.com` đang `Active` | `POST /api/login` với `{"email":"test@eshop.com","password":"WrongPassword!"}` | `401` | `Content-Type` chứa `application/json`; body chứa `error` (non-empty string), không có `token`, `user`, hay `stack` |
| `LOGIN-SCH-06` | Schema Validation | Error Schema (`403`) | Tài khoản đang ở trạng thái `Locked` | `POST /api/login` với tài khoản đang bị khóa | `403` | `Content-Type` chứa `application/json`; body chứa `error` (non-empty string mô tả bị khóa), không có `token`, `user`, hay `stack` |
