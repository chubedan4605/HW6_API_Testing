# CI/CD Integration Report — HW06 API Testing

- **Student Name:** Nguyễn Lê Quang Kan
- **Student ID:** `23120279`
- **Public GitHub Repository:** https://github.com/chubedan4605/HW6_API_Testing
- **Workflow File:** `.github/workflows/api-tests.yml`
- **CI Collection & Environment:** `hw06/postman/EShop_CI_Regression.postman_collection.json` + `hw06/postman/EShop_CI.postman_environment.json`

---

## 1. Cấu hình Pipeline (GitHub Actions + Newman)

Pipeline `HW06 API Tests (Newman)` tự động kích hoạt khi `push` / `pull_request` vào nhánh `main` (hoặc kích hoạt thủ công bằng `workflow_dispatch`):

1. **Checkout & Runtime:** Dùng `actions/checkout@v4` và `actions/setup-node@v4` (Node.js 20 trên `ubuntu-latest`).
2. **Install Dependencies:** Cài thư viện backend bằng `npm ci` trong `backend/`, cài global `newman` và `newman-reporter-htmlextra`.
3. **Start SUT & Health Check:** Khởi chạy `node server.js` ở nền (tự động seed lại `database.sqlite` sạch), dùng vòng lặp `curl http://127.0.0.1:3000/api/products` chờ backend sẵn sàng (tối đa 20 giây).
4. **Execute Newman:** Chạy bộ regression suite với môi trường `EShop_CI` (`baseUrl = http://127.0.0.1:3000`, tự động chèn header `X-Student-Id: 23120279` qua Collection Pre-request Script), xuất đồng thời log CLI và báo cáo HTML (`hw06/reports/ci_newman_report.html`).
5. **Upload Artifact:** Bước `actions/upload-artifact@v4` đặt điều kiện `if: always()` để luôn lưu trữ báo cáo Newman HTML ngay cả khi pipeline fail.

---

## 2. Hai Sample Commits minh chứng

> **Chiến lược giữ nguyên SUT gốc:** Mã nguồn `eshop-sut` không bị chỉnh sửa. Commit #1 chạy bộ regression baseline (20 requests, 32 assertions trên cả 3 API) để chứng minh pipeline chạy xanh ổn định; Commit #2 kích hoạt thêm đúng 1 test case phát hiện bug thật (`ORDER-EXT-01` — `BUG-12: canceled → delivered`) để chứng minh CI chặn lỗi chính xác.

### Sample Run 1 — ALL PASSING
- **Commit:** [`08244f0`](https://github.com/chubedan4605/HW6_API_Testing/commit/08244f0156dc034f12830cac26def689ef266bd1) — `ci(hw06): add GitHub Actions Newman pipeline (all passing baseline)`
- **GitHub Actions Run:** https://github.com/chubedan4605/HW6_API_Testing/actions/runs/47692691810
- **Kết quả:** **Success** (thời gian chạy: `21s`, `20/20` requests pass, `0` failed assertions, upload thành công 1 artifact `newman-ci-report`).

![CI/CD Sample Run 1 - All Passing](screenshots/ci_pass.png)

### Sample Run 2 — 1 TEST CASE FAILING (`ORDER-EXT-01 / BUG-12`)
- **Commit:** [`2bc1296`](https://github.com/chubedan4605/HW6_API_Testing/commit/2bc12960542c8ee3c2b4cb872fec9621c50fbf72) — `ci(hw06): enable ORDER-EXT-01 (BUG-12) demonstrating 1 failing test case`
- **GitHub Actions Run:** https://github.com/chubedan4605/HW6_API_Testing/actions/runs/47692891249/job/146219184836
- **Kết quả:** **Failed** (`21` requests executed, `33` assertions executed, **`1` assertion failed**):
  - `AssertionError` trong `[ORDER-EXT-01] Cross-Final-State: canceled -> delivered MUST be rejected (400, BUG-12)`: `expected response to have status code 400 but got 200` trên `PUT http://127.0.0.1:3000/api/admin/orders/2/status`.
  - Bước `Upload Newman HTML Report Artifact` vẫn hoàn tất thành công (`if: always()`).

![CI/CD Sample Run 2 - 1 Failing Test Case](screenshots/ci_fail.png)
