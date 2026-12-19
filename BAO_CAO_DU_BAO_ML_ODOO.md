# Dự báo ML và xếp ca chạy ngay trong Odoo (phân hệ `tpc_du_bao_ml`)

Cập nhật 19/12/2026.

## 1. Vì sao cần

Trước đây mô hình ML (`notebooks/machine_learning.ipynb`, `notebooks/van_hanh_tuan.py`) chạy trên máy cá nhân. Odoo chỉ nhận **kết quả**:
- dự báo 01–06/09 do Sơn ghi đè vào *Doanh thu dự báo*;
- lịch CP-SAT được nhập thành ca Planning.

Odoo không tự dự báo tiếp được. Hết ngày, muốn trượt cửa sổ thì phải chạy lại notebook trên máy rồi nhập tay.

Phân hệ này tách việc thành hai nơi, theo cách làm chuẩn khi đưa mô hình vào vận hành:
- **Huấn luyện offline** bằng sklearn trên máy, theo định kỳ (ví dụ hằng tháng).
- **Suy luận trong Odoo** mỗi ngày.

Bản đầu huấn luyện ngay trong Odoo bằng Python thuần, nhưng bị Odoo Online cắt vì chạy quá lâu: `safe_eval` của Odoo 20 bọc mọi lời gọi hàm, nên chậm hơn Python thường nhiều lần. Suy luận chỉ là duyệt cây, nên chạy trong vài giây.

| Bước | Notebook | Phân hệ Odoo |
|---|---|---|
| Huấn luyện | Extra Trees sklearn: 587 cây, 18 đặc trưng, mục tiêu log | `train_ml_model.py`: Extra Trees sklearn, 60 cây, 14 đặc trưng, mục tiêu là tỷ lệ doanh thu / TB 28 ngày; xuất cây nhúng vào phân hệ |
| Suy luận | Chạy tay trên máy | **Mỗi đêm** (cron 23:30) hoặc bấm menu: tính đặc trưng từ doanh thu mới nhất, duyệt cây |
| Nhu cầu người | Giờ × quầy, theo doanh thu từng kênh | Như notebook, nhưng dùng tỷ trọng kênh bình quân 01–08/2026, vì Odoo chỉ có tổng doanh thu |
| Xếp ca | CP-SAT (tối ưu) | Tham lam: dựng ca 4–8 giờ phủ nhu cầu, gán người theo quầy |

## 2. Cách chạy (cửa sổ trượt theo ngày)

```
Trên máy, định kỳ:  train_ml_model.py → tpc_du_bao_ml_model.py → build_ml_module.py → nhập lại phân hệ

Trong Odoo, hết ngày D: có doanh thu thực tế của D (POS, nhập tay hoặc giả lập)
     │
     ▼  (cron 23:30 hoặc menu "Chạy dự báo & xếp ca 7 ngày tới")
Tính đặc trưng từ doanh thu đến D (lịch sử 2025 + Odoo), duyệt 60 cây
     │
     ├─► Dự báo D+1 … D+7  →  ghi "Dự báo ML", tạo dòng mới cho ngày chưa có
     ├─► Sai số 28 ngày gần nhất: dự báo ML đã đưa ra so với thực tế, cạnh dự báo TPC và cùng thứ tuần trước
     └─► Xếp ca cho các ngày trong 7 ngày tới chưa có lịch → ca Planning tên "TPC ML" (nháp)
```

Mọi đặc trưng đều lùi ít nhất 7 ngày, nên mô hình dự báo thẳng được cả 7 ngày tới mà không phải dự báo chồng lên dự báo. Mỗi ngày cửa sổ dịch thêm một ngày:
- Mô hình không đổi, nhưng đặc trưng lấy từ doanh thu mới nhất, nên dự báo luôn bám số liệu mới.
- Ngày chưa công bố được xếp lại theo dự báo mới nhất. Ngày đã công bố (Publish) thì giữ nguyên.

## 3. Mô hình

**Đặc trưng (14):**
- lịch: thứ, ngày trong tháng, lễ, cửa sổ Tết ±7 ngày, ngày đặc biệt, ngày lương;
- doanh thu: trễ 7/14/21/28 ngày, TB cùng thứ 4 tuần, TB 7 ngày, độ lệch 28 ngày, cùng kỳ năm trước (364 ngày).

Mọi đặc trưng doanh thu đều chia cho TB 28 ngày trước đó. Lý do: cây quyết định không ngoại suy được khi mặt bằng doanh thu thay đổi, còn tỷ lệ thì ổn định. Cách này đóng vai trò giống phép log trong notebook.

Đặc trưng được tính bằng **cùng một hàm `ml_row`** (`odoo/online/tpc_du_bao_ml_core.py`) ở cả hai nơi: lúc huấn luyện trên máy và lúc suy luận trong Odoo. Nhờ vậy hai bên không lệch nhau.

**Extra Trees** (`odoo/online/train_ml_model.py`):
- Tham số: sklearn `ExtraTreesRegressor`, 60 cây, max_depth 10, min_samples_leaf 3, max_features 0,6, random_state 42.
- Số cây và độ sâu được giảm so với notebook để file mô hình nhỏ: 11.612 nút, 198 KB.
- **Định dạng xuất:** mỗi cây gồm 3 danh sách theo thứ tự duyệt trước:
  - đặc trưng của nút (-1 là lá);
  - ngưỡng tách, hoặc giá trị nếu là lá;
  - chỉ số con phải (con trái luôn là nút kế tiếp).
- Hàm `et_value` trong Odoo duyệt cây bằng vòng lặp không gọi hàm nào, nên không bị `safe_eval` làm chậm.
- Script tự đối chiếu: dự báo khi duyệt cây kiểu Odoo lệch sklearn tối đa **49 đồng** trên dự báo khoảng 50 triệu, do làm tròn giá trị lá.

**Mức quan trọng đặc trưng** (sklearn, mô hình huấn luyện đến 31/08/2026):

| Đặc trưng | Mức quan trọng |
|---|---|
| TB cùng thứ 4 tuần | 21,7% |
| Trễ 7 ngày | 14,5% |
| Thứ trong tuần | 11,9% |
| Lễ | 11,5% |
| Cùng kỳ năm trước | 11,3% |

### Kiểm tra

Walk-forward 13 tuần (01/06 – 30/08/2026, cùng kỳ test của notebook), huấn luyện lại mỗi tuần, 91 ngày:

| Mô hình | MAPE |
|---|---|
| **Extra Trees của phân hệ (60 cây, có lịch sử 2025)** | **11,72%** |
| Extra Trees notebook (sklearn, 587 cây) | 11,75% |
| XGBoost notebook | 12,05% |
| Dự báo gốc của TPC (*Forecast Sales*) | 12,21% |
| Cùng thứ tuần trước | 14,93% |

Mô hình huấn luyện offline đến 31/08/2026, trên 582 ngày từ 27/01/2025: 26 ngày đầu năm 2025 chưa đủ 28 ngày trước đó để tính đặc trưng nên bị bỏ.

**Phải có dữ liệu 2025.** Thiếu nó thì mất đặc trưng cùng kỳ năm trước. Ở bản thử trước, chỉ dùng dữ liệu 2026 cho MAPE khoảng 13,5%, thua cả dự báo TPC. Dữ liệu 2025 được nhập vào bảng riêng *Doanh thu lịch sử* (mục 5) để không lẫn vào báo cáo %COL.

## 4. Xếp ca

Cho mỗi ngày, thuật toán làm ba bước:
1. **Nhu cầu:** tính số người cần theo giờ (9–23h) × 5 quầy như notebook, kẹp giữa tối thiểu một người khi mở cửa và sức chứa của quầy. Hệ số k chọn bằng chia đôi, sao cho tổng người·giờ bằng ngân sách %COL của ngày (doanh thu × %COL mục tiêu / lương giờ − giờ quản lý).
2. **Dựng ca:** quét từ giờ mở cửa. Giờ nào còn thiếu người thì mở một ca 4–8 giờ, chọn độ dài phủ được nhiều giờ thiếu nhất (mỗi giờ thừa trừ 1,5).
3. **Gán người:** ca dài xếp trước. Chọn người thoả mọi điều kiện:
   - đúng quầy (`planning_role_ids`) và chưa có ca trong ngày;
   - không vượt giờ tối đa tuần (theo lịch làm việc 30 hoặc 48 giờ) và làm tối đa 6 ngày/tuần;
   - nghỉ ít nhất 12 giờ giữa hai ca;
   - không trong ngày nghỉ phép đã duyệt.

   Trong số người hợp lệ, ưu tiên lần lượt: người toàn thời gian chưa đủ 40 giờ, người ít giờ hơn, người ít quầy hơn. Không ai hợp lệ thì để **ca trống** cho quản lý xử lý.

Số giờ đã có trong Planning (kể cả ca nhập tay) được tính vào giới hạn tuần. Trên Odoo 20, ca gắn người qua trường `resource_ids`; `employee_ids` chỉ là trường tính từ `resource_ids`, ghi vào đó thì Odoo bỏ qua. Bản trước ghi `employee_ids` nên mọi ca "TPC ML" không có người; đã sửa ngày 19/12/2026.

Tuần 31/08 – 06/09/2026, đặt cạnh CP-SAT của notebook:

| | Tham lam (Odoo) | CP-SAT (notebook) |
|---|---|---|
| Số ca | 262 | 249 |
| Giờ quầy | 1.241 | 1.131 |
| %COL kế hoạch | 14,60% | 13,00% |
| Ca chưa có người | 34 (thiếu 94 người·giờ so với nhu cầu) | — (CP-SAT phạt thiếu người trong hàm mục tiêu) |
| Vượt giờ tuần / toàn thời gian dưới 40 giờ | 0 / 0 | 0 / 0 |

Bảng này đo bằng mô hình Extra Trees trong bản thử trước. Thuật toán xếp ca không đổi.

Thuật toán tham lam tốn giờ hơn CP-SAT khoảng 10% vì không tối ưu toàn tuần. Đổi lại, nó chạy được ngay trong Odoo và mỗi ngày tự trượt cửa sổ. Khi cần lịch tối ưu cho cả tuần thì vẫn dùng `notebooks/van_hanh_tuan.py` (CP-SAT) rồi nhập vào.

## 5. Cài đặt và demo

1. Huấn luyện và đóng gói:
   - `py -3.9 odoo/online/train_ml_model.py` (chỉ khi cần huấn luyện lại; mô hình hiện có đã nằm trong repo);
   - `py -3.12 odoo/online/build_ml_module.py`, tạo `odoo/online/tpc_du_bao_ml.zip`.
2. Odoo, chế độ nhà phát triển: **Ứng dụng → Nhập phân hệ** → chọn file zip.
3. Nhập lịch sử 2025:
   - Chạy `py -3.9 odoo/online/import/build_lich_su_ml.py`, script tạo `odoo/data/lich_su_doanh_thu_ml.xlsx` (365 ngày).
   - Trên Odoo: **Nhân công TPC → Cấu hình → Doanh thu lịch sử (dự báo ML)** → ⚙ → **Nhập bản ghi**.
4. Lần đầu: mở **Lịch sử dự báo**, chọn một dòng → ⚙ **Hành động → Bổ sung doanh thu đến hôm nay và chạy lại 7 ngày qua** (xem bên dưới).

Menu **Nhân công TPC → Dự báo ML & xếp ca** chỉ có 4 mục dùng hằng ngày:
   - **Chạy dự báo & xếp ca 7 ngày tới** (bình thường cron tự chạy lúc 23:30);
   - **Dự báo ML theo ngày**: danh sách và biểu đồ đường so thực tế, dự báo ML và dự báo TPC;
   - **Ca do ML xếp**;
   - **Lịch sử dự báo**: mỗi lần chạy có dự báo 7 ngày, kế hoạch xếp ca, sai số và mức quan trọng đặc trưng.

### Giả lập đến hôm nay và chạy tiếp hằng đêm

Doanh thu thật chỉ có đến 31/08/2026. Để demo đúng ngày (19/12/2026), phân hệ có thêm phần giả lập thay cho máy bán hàng (POS):

- **Giả lập doanh thu:**
  - Doanh thu một ngày = doanh thu cùng thứ năm trước (lùi 364 ngày), nhân tỷ lệ tăng trưởng 56 ngày gần nhất, cộng nhiễu khoảng 7%.
  - Ngày lễ và ngày đặc biệt (Noel, 20/10…) lấy đúng ngày dương lịch năm trước, để không bị trượt.
  - Nhiễu có seed theo ngày, nên chạy lại vẫn ra cùng số.
  - Năm sau giả lập tiếp từ chính số đã giả lập, nên chạy được mãi.
  - Mọi dòng giả lập đều gắn cờ **Doanh thu giả lập**.
- **Hành động "Bổ sung doanh thu đến hôm nay và chạy lại 7 ngày qua"** (⚙ Hành động trong *Lịch sử dự báo*, không có mục menu riêng):
  1. Giả lập doanh thu từ 01/09 đến hết hôm nay (110 ngày).
  2. Chạy lại cửa sổ trượt 8 lần, mốc dữ liệu lần lượt từ 7 ngày trước đến hôm nay. Các mốc trung gian chỉ xếp ngày kế tiếp; mốc hôm nay xếp đủ 7 ngày tới.

  Mỗi ngày 13–19/12 vì thế được ML dự báo và xếp ca trước ngày đó, đúng như khi chạy thật hằng đêm. Lịch sử dự báo có 8 lần chạy. Chạy thử trên Odoo giả mất **1,3 giây**, so với 30–40 giây khi còn huấn luyện trong Odoo.
- **Cron hằng đêm:**
  - 23:20: giả lập doanh thu của ngày (tắt cron này khi có POS thật);
  - 23:30: dự báo thêm một ngày mới và xếp ca.

  Không cần ai thao tác, Odoo tự chạy tiếp các ngày sau.
- **Hành động "Xoá doanh thu giả lập"** (cùng chỗ, ⚙ Hành động trong *Lịch sử dự báo*):
  - xoá các dòng do giả lập tạo;
  - trả cột thực tế của các dòng có sẵn về 0 (dòng 01–06/09 của Sơn);
  - các ca "TPC ML" giữ nguyên trong Planning, xoá tay nếu không cần.

Kết quả chạy thử trên Odoo giả, dữ liệu đến 19/12/2026:

| Ngày | Doanh thu giả lập | ML dự báo |
|---|---|---|
| CN 13/12 | 70,2 tr | 72,8 tr |
| T2 14/12 | 24,6 tr | 28,4 tr |
| T3 15/12 | 35,3 tr | 41,8 tr |
| T4 16/12 | 76,5 tr | 55,3 tr |
| T5 17/12 | 50,0 tr | 35,5 tr |
| T6 18/12 | 57,8 tr | 42,5 tr |
| T7 19/12 | 100,2 tr | 75,1 tr |

- **Sai số:** trong 28 ngày gần nhất, ML sai 14,7%, "cùng thứ tuần trước" sai 21,5%. Riêng 13–19/12, MAPE là 21%: từ 16/12, doanh thu giả lập nhảy cao hơn hẳn mức ML dự báo.
- **Số liệu này là trên dữ liệu giả lập.** Con số dùng để đánh giá mô hình vẫn là 11,72% ở mục 3, vì nó đo trên dữ liệu thật.
- **Ngày 19/12 trên edu-tpc** đang có 2 ca thử chấm công (slot 1033, 1034), nên ML coi như đã có lịch nhập tay và không xếp ngày này. Xoá 2 ca đó trước khi chạy hành động bổ sung thì 19/12 cũng được xếp.
- **Các dòng giả lập không có giờ chấm công.** Vì vậy %COL thực tế 09–12/2026 trong báo cáo cũ hiện là 0 và không sinh cảnh báo.

## 6. An toàn dữ liệu

- Phân hệ chỉ **thêm**: các trường mới trên *Dự báo & giờ công*, 2 bảng mới, menu, hành động và cron. Không sửa trường, view hay hành động có sẵn.
- Giả lập chỉ điền cột *Doanh thu thực tế* đang trống, gồm 6 dòng 01–06/09 của Sơn, và gắn cờ; xoá giả lập là trả về như cũ. Khi chưa chạy hành động bổ sung và cron 23:20 chưa chạy thì không có dữ liệu giả lập nào.
- *Doanh thu dự báo* chỉ được ghi ở dòng do phân hệ tạo (`Dòng do ML tạo` bật) hoặc dòng còn trống. Số của Sơn ở 01–06/09 giữ nguyên; dự báo ML nằm ở cột riêng.
- Không xếp vào ngày đã có ca của người khác hoặc ca đã công bố. Phân hệ chỉ xoá ca **nháp tên "TPC ML" do chính nó tạo** khi xếp lại.
- Kiểm tra trước khi đóng gói:
  - Builder dừng nếu code có import, thuộc tính `_`, f-string, closure hoặc `.localize`, và nếu trường tính toán khai báo trước trường nó phụ thuộc. Cả hai loại lỗi này đều đã gặp khi nhập lên edu-tpc.
  - Tên trường của Planning, nhân viên và nghỉ phép được đối chiếu với edu-tpc (Odoo 20).
  - Toàn bộ hành động đã chạy thử trên một Odoo giả, dùng múi giờ `ZoneInfo` và cách gắn người vào ca như Odoo 20:
    - bổ sung doanh thu và chạy lại 7 ngày qua;
    - chạy lại cron không đổi gì;
    - xoá giả lập trả đúng 6 dòng của Sơn về 0.

## 7. File

| File | Vai trò |
|---|---|
| `odoo/online/train_ml_model.py` | Huấn luyện Extra Trees offline (sklearn), walk-forward, xuất cây, đối chiếu với cách duyệt trong Odoo |
| `odoo/online/tpc_du_bao_ml_model.py` | Mô hình đã xuất (sinh tự động, 198 KB) |
| `odoo/online/tpc_du_bao_ml_core.py` | Lõi Python thuần dùng chung: đặc trưng, duyệt cây, giả lập, nhu cầu, dựng ca, gán người |
| `odoo/online/build_ml_module.py` | Sinh bảng nhu cầu, nhúng mô hình và lõi vào hành động máy chủ, kiểm tra safe_eval, ghi XML và zip |
| `odoo/online/import/build_lich_su_ml.py` | Tạo file nhập doanh thu 2025 |
| `odoo/online/tpc_du_bao_ml/` | Phân hệ sinh ra (XML) |
