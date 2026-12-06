# HW06 – API Testing Submission README

- **Student ID:** `23120279`
- **Public GitHub Repository:** https://github.com/chubedan4605/HW6_API_Testing
- **GitHub Issues (Bugs):** https://github.com/chubedan4605/HW6_API_Testing/issues
- **GitHub Actions CI/CD:**
  - Sample Run 1 (All Passing — commit `08244f0`): https://github.com/chubedan4605/HW6_API_Testing/actions/runs/47692691810
  - Sample Run 2 (1 Failing Test Case — commit `2bc1296`): https://github.com/chubedan4605/HW6_API_Testing/actions/runs/47692891249/job/146219184836

---

## 1. Self-Assessment Table (Assessment Template)

| No. | Criteria | Grade | Self-Assessed Grade |
| :---: | :--- | :---: | :---: |
| 1 | API 1 — `POST /api/login` (FR-02): full pipeline (generate + audit + extend + execute + bugs) | 30 | 28 |
| 2 | API 2 — `POST /api/apply-coupon` (FR-09): full pipeline (generate + audit + extend + execute + bugs) | 30 | 28 |
| 3 | API 3 — `PUT /api/admin/orders/:id/status` (FR-18/FR-10): full pipeline (generate + audit + extend + execute + bugs) | 30 | 29 |
| 4 | Agent Skills (AI-driven test generator: self-drawn diagram + pseudocode + reusable SKILL.md) | 10 | 10 |
| | **Total** | **100** | **95** |

*(Sinh viên có thể điều chỉnh lại điểm tự đánh giá trong bảng trên và khớp với tên file `.zip` `23120279_HW06_AI_API_<Grade>.zip` trước khi nộp.)*

---

## 2. Test Summary Report

| Metric | API 1 (`POST /api/login`) | API 2 (`POST /api/apply-coupon`) | API 3 (`PUT /api/admin/orders/:id/status`) | **Total** |
| :--- | :---: | :---: | :---: | :---: |
| **Number of APIs** | 1 (Pool A — FR-02) | 1 (Pool B — FR-09) | 1 (Pool C — FR-18/FR-10) | **3** |
| **Test Cases Generated (AI)** | 39 | 38 | 39 | **116** |
| **Audit: VALID / INCOMPLETE / INVALID** | 24 / 13 / 2 | 26 / 10 / 2 | 22 / 16 / 1 | **72 / 39 / 5** |
| **Test Cases Added (Manual Extend)** | 6 | 6 | 6 | **18** |
| **Total Test Cases Executed (Newman)** | 45 | 44 | 45 | **134** |
| **Passed** | 24 | 24 | 40 | **88** |
| **Failed (Real SUT Bugs)** | 21 | 20 | 5 | **46** |
| **Number of Distinct Genuine Bugs** | 5 | 5 | 2 | **12** |

---

## 3. Contents Directory

- `README.md` — Self-assessment table & test summary report
- `HW06_Main_Report_23120279.md` & `HW06_Main_Report_23120279.pdf` — Main API Testing Report
- `AI_Audit_Report.md`, `AI_Critique.md` & `AI_Audit_and_Critique_23120279.pdf` — Mandatory AI Audit Log & AI Critique (200–300 words)
- `HW06_TestCases_23120279.xlsx` — Excel test cases (134 TCs across 3 APIs + Audit + Extend + Newman results)
- `CICD_Report.md` — CI/CD configuration & 2 sample commits/runs with screenshots
- `Bug_Report.md` — Detailed report of 12 genuine bugs + GitHub Issues screenshots
- `git_commit_log.txt` — Full Git commit history
- `postman/` — Postman collections (`.json`), environments (`.json`), Data-Driven CSV (`data/coupon_bva_data.csv`)
- `reports/` — Newman HTML reports (`newman_report.html`, `newman_datadriven_report.html`)
- `agent_skill/` — Self-drawn diagram (`test_generator_diagram.png`), `pseudocode.md`, `test_generator_pseudocode.py`, reusable `SKILL.md`
- `openapi/` — Converted OpenAPI 3.0.3 spec (`eshop_openapi.yaml`) + audit (`openapi_audit.md`)
- `screenshots/` — Postman Console (`X-Student-Id: 23120279`), Data-Driven Runner, Mock Server, CI Pass/Fail, and GitHub Issues screenshots
