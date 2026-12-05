import base64
import io
import unicodedata
from datetime import date, datetime

from odoo import _, fields, models
from odoo.exceptions import UserError

# Tên cột chấp nhận (đã bỏ dấu, viết thường) -> trường của tpc.sales.forecast
COLUMN_ALIASES = {
    "date": ["ngay", "date"],
    "forecast_sales": ["doanh thu du bao", "forecast sales", "fc sales"],
    "actual_sales": ["doanh thu thuc te", "net sales", "actual sales", "sales"],
    "bp_target": ["bp target", "doanh thu ke hoach"],
    "forecast_wh_file": ["forecast wh", "gio dinh muc"],
    "actual_wh_input": ["actual wh", "gio thuc te"],
}


def _norm(text):
    text = unicodedata.normalize("NFD", str(text or "")).encode("ascii", "ignore").decode()
    return " ".join(text.lower().replace("đ", "d").replace("_", " ").split())


def _to_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value or "").strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def _to_float(value):
    if value in (None, ""):
        return 0.0
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().replace(" ", "")
    # 27.465.622 hoặc 27,465,622 hoặc 93,14
    if text.count(".") > 1 or (text.count(".") == 1 and text.count(",") == 1 and text.index(".") < text.index(",")):
        text = text.replace(".", "").replace(",", ".")
    elif text.count(",") > 1:
        text = text.replace(",", "")
    else:
        text = text.replace(",", ".")
    return float(text)


class TpcForecastImport(models.TransientModel):
    """Nhập dự báo từ file .xlsx đúng mẫu cửa hàng đang dùng.
    Dòng tiêu đề được dò trong 10 dòng đầu; tên cột không phân biệt hoa thường, có dấu hay không.
    Nhập lại cùng file chỉ cập nhật dòng cũ (khoá: cửa hàng + ngày), không tạo trùng."""
    _name = "tpc.forecast.import"
    _description = "Nhập dự báo doanh thu từ Excel"

    company_id = fields.Many2one("res.company", "Cửa hàng", required=True, default=lambda s: s.env.company)
    file = fields.Binary("File Excel (.xlsx)", required=True)
    filename = fields.Char()
    sheet_name = fields.Char("Tên sheet", help="Để trống: dùng sheet đầu tiên")
    result = fields.Text("Kết quả", readonly=True)

    def action_import(self):
        self.ensure_one()
        try:
            import openpyxl
        except ImportError as exc:  # pragma: no cover
            raise UserError(_("Máy chủ thiếu thư viện openpyxl.")) from exc
        try:
            wb = openpyxl.load_workbook(io.BytesIO(base64.b64decode(self.file)), data_only=True, read_only=True)
        except Exception as exc:
            raise UserError(_("Không đọc được file. Hãy lưu lại dưới dạng .xlsx.")) from exc
        ws = wb[self.sheet_name] if self.sheet_name else wb.worksheets[0]
        rows = list(ws.iter_rows(values_only=True))
        header_idx, mapping = self._find_header(rows)
        if "date" not in mapping:
            raise UserError(_("Không tìm thấy cột 'Ngày' trong 10 dòng đầu của sheet."))

        Forecast = self.env["tpc.sales.forecast"]
        created = updated = 0
        errors = []
        for n, row in enumerate(rows[header_idx + 1:], start=header_idx + 2):
            if not row or all(v in (None, "") for v in row):
                continue
            day = _to_date(row[mapping["date"]])
            if not day:
                errors.append(f"Dòng {n}: ngày không hợp lệ ({row[mapping['date']]!r})")
                continue
            try:
                vals = {f: _to_float(row[i]) for f, i in mapping.items() if f != "date"}
            except ValueError as exc:
                errors.append(f"Dòng {n}: số không hợp lệ ({exc})")
                continue
            if any(v < 0 for v in vals.values()):
                errors.append(f"Dòng {n}: có giá trị âm")
                continue
            rec = Forecast.search([("company_id", "=", self.company_id.id), ("date", "=", day)], limit=1)
            if rec:
                rec.write(dict(vals, is_estimated=False))
                updated += 1
            else:
                Forecast.create(dict(vals, company_id=self.company_id.id, date=day))
                created += 1
        lines = [f"Tạo mới: {created} ngày", f"Cập nhật: {updated} ngày", f"Lỗi: {len(errors)}"] + errors[:50]
        self.result = "\n".join(lines)
        return {"type": "ir.actions.act_window", "res_model": self._name, "res_id": self.id,
                "view_mode": "form", "target": "new"}

    @staticmethod
    def _find_header(rows):
        for idx, row in enumerate(rows[:10]):
            mapping = {}
            for col, cell in enumerate(row or []):
                name = _norm(cell)
                for field, aliases in COLUMN_ALIASES.items():
                    if field not in mapping and name in aliases:
                        mapping[field] = col
            if "date" in mapping and len(mapping) >= 2:
                return idx, mapping
        return 0, {}
