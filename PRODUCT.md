# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Static HTML/CSS/JS (single-file slide deck, no framework). Inferred from the request for an ".html" deck; not separately asked.

## Users

Primary audience: the supervising lecturer (ThS. Lê Hữu Thanh Tùng) and defense panel of the course "Đồ án thực tế Hệ thống thông tin quản lý" (UTH, Viện Đào tạo Chất lượng cao). Group 7 presents in person; slides support speakers, they are not read alone. Secondary: the The Pizza Company area manager who provided data and interviews.

## Product Purpose

Group 7's project: design and prototype, on Odoo 18 Community, an HR system for The Pizza Company store level covering recruitment, onboarding/training, and shift scheduling driven by revenue forecast, plus daily %COL tracking. Success for the deck: the panel understands the problem (proven by real data), the AS-IS → TO-BE redesign, the system design, and the working Odoo prototype within 12–15 slides.

## Positioning

Every problem claim is backed by 20 months of the store's own revenue and working-hours data: the store already has the forecast and the 330.000 đ/h productivity norm, but applies them to ingredients, not labour. The self-written add-on `tpc_labour_planning` turns forecast into skill-aware draft shifts and daily %COL alerts.

## Operating Context

Projected on a classroom screen, presented by 6 students; navigated with keyboard/clicker. Vietnamese language throughout.

## Capabilities and Constraints

- Prototype for reference only, not replacing POS/SAP; data exchange by file.
- Out of scope: payroll, insurance, POS/SAP direct integration, inventory, promotions.
- Demo data uses fake names; no real personal data may appear.
- Some AS-IS steps (P3, part of P4) are assumptions pending confirmation.

## Brand Commitments

Use The Pizza Company's characteristic red/green colours (user choice). Do not use the TPC logo.

## Evidence on Hand

Source report: `documents/Nhóm_7_Đồ_Án_HTTTQL-2.pdf` (75 pages) with charts, 9 BPMN diagrams, use case, class and deployment diagrams, and Odoo screenshots. Key figures: Aug 2026 actual 5.882 h vs forecast 4.863 h (+1.018 h ≈ 41 tr.đ); %COL 15,5% vs target 13,65%; 162/243 days over norm in T1–T8/2026 (≈6.405 h ≈ 258 tr.đ); Monday +2.118 h, weekends short ≈1.600 h; 2025 revenue 17,08 tỷ. Server test: 243 rows imported, 0 errors; 110 draft shifts, 28 understaffed; 22 days over %COL alerted; 9/9 tests passed.

## Product Principles

1. Every claim cites the data.
2. Data entered once at source; the system does the repetitive work; managers decide.
3. Keep the business's familiar tools (same Excel forecast template).
4. Recruitment → training → scheduling → %COL is one closed loop.
