# AI Audit Report — HW06 API Testing

- **Student ID:** 23120279
- **Public GitHub Repository:** https://github.com/chubedan4605/HW6_API_Testing
- **Selected APIs:**
  - Pool A: `POST /api/login` (FR-02)
  - Pool B: `POST /api/apply-coupon` (FR-09)
  - Pool C: `PUT /api/admin/orders/:id/status` (FR-18 + FR-10)

**Declaration:**

> "I use AI tools for the following tasks," including: understanding assignment requirements, setting up the SUT, selecting APIs across Pools A–C, step-by-step API test case generation (domain partitions, state transitions, security, schema validation), reviewing Postman/Newman scripts, CI/CD workflow configuration, and structuring documentation. All AI outputs are reviewed, audited (`VALID`/`INVALID`/`INCOMPLETE`), corrected, and extended by the student.

---

## Interaction Log

### Interaction 01 — Assignment Breakdown & Roadmap
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-06 15:52 (GMT+7)
- **Prompt:** `@[2026.HW06.API Testing_En.pdf] hướng dẫn tôi làm bài tập này đi`
- **AI Output (Summary):** Summarized HW06 requirements (3 APIs from Pools A/B/C, ≥35 test cases/API covering domain partitions, state transitions, security SEC-01–SEC-07, schema validation; human audit; ≥5 manual extensions; Postman + Newman with `X-Student-Id`; GitHub Issues bugs; CI/CD with 1 pass + 1 fail commit; self-drawn Agent Skill diagram + pseudocode; AI Audit Report & Critique; `.zip` checklist).

### Interaction 02 — Start SUT & Recommend 3 APIs
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-06 18:51 (GMT+7)
- **Prompt:** `@[eshop-sut] chạy hệ thống và gợi ý 3 api cho tôi đi`
- **AI Output (Summary):** Started EShop backend on `http://localhost:3000` (seeded SQLite DB; noted admin password `Admin123!` vs typo in `setup_guide.md`), and recommended `POST /api/login` (Pool A), `POST /api/apply-coupon` (Pool B), and `PUT /api/admin/orders/:id/status` (Pool C) with fallback options.

### Interaction 03 — Confirm API Selection & Student ID
- **AI Tool:** Antigravity (Gemini 4)
- **Date & Time:** 2026-12-06 18:59 (GMT+7)
- **Prompt:** `chọn bộ api bạn đề xuất này. mssv 23120279` *(attached screenshot of selected 3 APIs table)*
- **AI Output (Summary):** Initialized `.gitignore` and `hw06/AI_Audit_Report.md`, provided public GitHub fork/remote setup instructions, and prepared the 4-step generation workflow for API 1 (`POST /api/login`).

