# Đề xuất nâng cấp đồ án: TPC Labour Copilot

> Tài liệu bàn giao để tiếp tục làm ở phiên chat AI khác.
> Mục tiêu: nâng đồ án từ mức "cài và cấu hình Odoo" lên **Hệ thống hỗ trợ ra quyết định (DSS) nhân sự F&B**, nhắm 9+ điểm.

---

## 1. Bối cảnh hiện tại

### Đồ án
- Đề tài: quản lý nhân công, lịch ca và chi phí nhân công (%COL, Cost of Labour) cho chuỗi F&B **TPC**.
- Repo: `Major-project-MIS` (nhánh làm việc `manh`, nhánh chính `main`).
- Thư mục chính:
  - `odoo/addons/tpc_labour_planning`: module Odoo tự viết
  - `odoo/online/`: build module cho Odoo online, eLearning, dữ liệu import
  - `odoo/scripts/`: `configure_hr.py`, `setup_db.py`, `powerbi_readonly.sql`
  - `odoo/data/`: dữ liệu xlsx
  - `bao_cao_7_inter/`: báo cáo Word (`DoAnHTTTQL_Nhom7.docx`)

### Odoo online
- Instance: `https://edu-tpc.odoo.com` (bản Odoo 19)
- MCP server: `https://edu-tpc.odoo.com/mcp` (JSON-RPC, header `Authorization: Bearer <key>`)
- Key nằm trong `.env` ở gốc repo, biến `API_CLAUDE_MCP_ODOO` (đã gitignore, **không commit, không in key ra**).
- Các tool MCP: `ai_tool_get_models`, `ai_tool_get_fields`, `ai_tool_search`, `ai_tool_read_group`, `ai_tool_create_records`, `ai_tool_update_records`.
  - Hạn chế: tool search **không đọc được nội dung trường binary** (chỉ trả về metadata).

### Dữ liệu chính (số bản ghi lúc kiểm tra, 2026-12-06)
| Model | Ý nghĩa | Số bản ghi |
|---|---|---|
| `x_tpc_forecast` | Dự báo nhu cầu (tự tạo) | 243 |
| `x_tpc_khung_ca` | Khung ca làm việc | 8 |
| `x_tpc_col_doi_chieu` | Đối chiếu %COL trước và sau | 1 |
| `hr.employee` | Nhân viên | 25 |
| `hr.payslip` | Phiếu lương | 25 |
| `hr.appraisal` | Đánh giá | 25 |
| `account.move` | Hóa đơn/bút toán | 26 |

### Dashboard (model `spreadsheet.dashboard`)
- Đã bật hiển thị cả 10 dashboard.
- **Dashboard 5, 6, 8, 9 đang rỗng** (file spreadsheet chỉ 372 byte, không có biểu đồ):
  - 5: Báo cáo Nhân sự & Tiền lương TPC
  - 6: Báo cáo Nhân sự & Tiền lương Chi tiết
  - 8: Báo cáo Bảng lương & Nhân sự TPC
  - 9: Báo cáo Chi phí Bảng lương TPC
- Dashboard 10 "TPC – Nhân công & %COL: Trước và Sau" đã có nội dung (32 KB).
- Định dạng nội dung là JSON o-spreadsheet, lưu ở trường `spreadsheet_binary_data` (base64). Biểu đồ Odoo dùng các loại `odoo_bar`, `odoo_line`, `odoo_pie` với `metaData {groupBy, measure, resModel}`. **Chưa thử** việc ghi trường này qua MCP. Nếu MCP không ghi được, phải tạo thủ công trong Odoo bằng "Chèn vào bảng tính" từ graph view hoặc pivot view.

---

## 2. Kiến trúc đề xuất

Giữ Odoo làm nền ERP (tầng tác nghiệp, nơi chứa dữ liệu) và xây tầng "thông minh" lên trên:

```
 Dữ liệu bán hàng/lịch sử ─► [1] Dự báo nhu cầu (ML)
                                   │
                                   ▼
                        [2] Tối ưu xếp ca (solver)  ──► ghi lịch ca vào Odoo
                                   │
                                   ▼
                 [3] Dashboard %COL realtime + cảnh báo vượt ngưỡng
                                   │
                                   ▼
             [4] Trợ lý AI chat với dữ liệu Odoo (qua MCP)
```

Ba tầng của một hệ thống thông tin quản lý:
- **Tác nghiệp:** Odoo (nhân sự, ca, lương)
- **Quản lý:** dashboard, cảnh báo
- **Hỗ trợ ra quyết định:** dự báo, tối ưu, trợ lý AI

---

## 3. Bốn thành phần

### [1] Dự báo nhu cầu theo giờ/ngày
- **Đầu vào:** lịch sử doanh thu và lượt khách (có thể sinh dữ liệu giả lập có tính mùa vụ: cuối tuần, lễ, giờ cao điểm), cùng `x_tpc_forecast`.
- **Mô hình:** Prophet hoặc LightGBM, so với baseline là trung bình tuần trước.
- **Đầu ra:** số khách hoặc doanh thu dự báo theo khung ca, ghi lại vào `x_tpc_forecast`.
- **Điểm ăn tiền:** báo cáo sai số (MAPE/RMSE) và biểu đồ thực tế so với dự báo.
- **Độ khó:** trung bình.

### [2] Tối ưu xếp ca tự động (vũ khí chính)
- **Bài toán:** tối thiểu chi phí nhân công sao cho số người mỗi ca vẫn đủ nhu cầu dự báo.
- **Ràng buộc:** kỹ năng/vị trí (bếp, phục vụ, thu ngân), số giờ tối đa mỗi tuần, nghỉ giữa ca, nguyện vọng nhân viên, luật lao động.
- **Công cụ:** Google OR-Tools (CP-SAT).
- **Đầu vào:** `hr.employee` (lương giờ, kỹ năng), `x_tpc_khung_ca`, kết quả dự báo [1].
- **Đầu ra:** lịch ca ghi vào Odoo; %COL trước và sau ghi vào `x_tpc_col_doi_chieu`.
- **Điểm ăn tiền:** con số chứng minh được, ví dụ "xếp ca thủ công %COL 32%, sau tối ưu còn 26%". Rất ít nhóm làm phần này.
- **Độ khó:** trung bình–khó.

### [3] Dashboard điều hành
- **Bước nhanh:** điền nội dung cho 4 dashboard rỗng (5, 6, 8, 9) trong Odoo:
  - Lương theo phòng ban (`hr.payslip`)
  - Nhân sự theo phòng ban hoặc chức vụ (`hr.employee`)
  - Dự báo theo thời gian (`x_tpc_forecast`)
  - %COL trước và sau
- **Bước nâng cao:** Power BI (dùng `odoo/scripts/powerbi_readonly.sql`) hoặc Streamlit, có drill-down và cảnh báo khi %COL vượt ngưỡng.
- **Độ khó:** dễ.

### [4] Trợ lý AI chat với dữ liệu Odoo
- Quản lý hỏi bằng tiếng Việt, AI tự gọi tool MCP để truy vấn Odoo rồi trả lời. Ví dụ:
  - "Tuần sau ca tối thứ 7 cần mấy người?"
  - "Tháng này %COL bao nhiêu, có vượt ngưỡng không?"
  - "Ai có tổng lương cao nhất phòng bếp?"
- **Công nghệ:** Claude API (tool use) kết nối Odoo MCP, giao diện Streamlit hoặc web đơn giản.
- **Nền tảng có sẵn:** MCP Odoo đã kết nối và chạy được.
- **Điểm ăn tiền:** demo trực tiếp khi bảo vệ.
- **Độ khó:** dễ–trung bình.

---

## 4. Lộ trình (3–4 tuần)

| Tuần | Việc | Kết quả |
|---|---|---|
| 1 | Làm sạch hoặc sinh dữ liệu; điền 4 dashboard rỗng; dựng dashboard Power BI/Streamlit | Odoo có biểu đồ đầy đủ |
| 2 | Mô hình dự báo, đo độ chính xác | Notebook và biểu đồ dự báo, MAPE |
| 3 | Bộ tối ưu xếp ca, ghi lịch ca và %COL vào Odoo | Bảng %COL trước và sau |
| 4 | Trợ lý AI; viết báo cáo; quay video demo | App chat và báo cáo hoàn chỉnh |

**Nếu ít thời gian:** làm [3] và [4] trước. **Nếu muốn điểm tối đa:** bắt buộc có [2].

### Thứ tự làm ngay
1. Điền nội dung dashboard 5, 6, 8, 9.
2. Tạo thư mục `copilot/` trong repo:
   ```
   copilot/
   ├── odoo_client.py      # gọi Odoo MCP, đọc key từ .env
   ├── forecast/           # [1] dự báo
   ├── scheduler/          # [2] OR-Tools xếp ca
   ├── dashboard/          # [3] Streamlit (tuỳ chọn)
   └── assistant/          # [4] chat AI
   ```
3. Viết script tối ưu xếp ca, đọc khung ca và dự báo từ Odoo.
4. App chat AI để demo.

---

## 5. Lưu ý cho phiên AI tiếp theo
- Trả lời bằng **tiếng Việt**.
- **Không in hoặc commit** API key; luôn đọc key từ `.env`.
- Dữ liệu Odoo là dữ liệu chung của nhóm: **hỏi trước** khi xoá hoặc ghi đè.
- Máy chạy Windows; Python có thể chưa cài (lệnh `python` trỏ tới Microsoft Store), còn Node.js thì có sẵn.
