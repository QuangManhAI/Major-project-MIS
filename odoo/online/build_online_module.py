"""Sinh data/models.xml và data/server_actions.xml cho phân hệ dữ liệu tpc_labour_online, rồi đóng gói .zip.

Odoo Online không cho cài mã Python, nên mọi tính toán nằm trong:
- trường tính toán (ir.model.fields.compute) – chạy bằng safe_eval, biến có sẵn: self, datetime, dateutil, time
- hành động máy chủ (ir.actions.server.code) – có thêm env, records, timezone, UserError
Script kiểm tra mọi đoạn mã biên dịch được và không dùng thuộc tính bắt đầu bằng "_" hay import
(safe_eval cấm), rồi ghi XML.

Chạy:  py odoo/online/build_online_module.py
"""
import ast
import os
import zipfile
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, "tpc_labour_online")
NAME = "tpc_labour_online"

WAGE_DEFAULT, COL_DEFAULT, PROD_DEFAULT = 40254.0, 0.1365, 330000.0


def check_code(code, where):
    tree = ast.parse(code, where)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            raise SystemExit(f"{where}: safe_eval cấm import")
        if isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            raise SystemExit(f"{where}: safe_eval cấm thuộc tính '{node.attr}'")
        if isinstance(node, ast.JoinedStr):
            raise SystemExit(f"{where}: tránh f-string, dùng % để chạy trên mọi phiên bản")
    compile(code, where, "exec")


def field(model_xmlid, name, ttype, label, **kw):
    """Một bản ghi ir.model.fields. kw: relation, required, compute, depends, store, readonly, help, on_delete."""
    rid = f"field_{model_xmlid.split('.')[-1].replace('model_', '', 1)}_{name}"
    out = [f'    <record id="{rid}" model="ir.model.fields">',
           f'        <field name="name">{name}</field>',
           f'        <field name="model_id" ref="{model_xmlid}"/>',
           f'        <field name="ttype">{ttype}</field>',
           f'        <field name="field_description">{escape(label)}</field>']
    if kw.get("relation"):
        out.append(f'        <field name="relation">{kw["relation"]}</field>')
    if kw.get("relation_table"):
        out += [f'        <field name="relation_table">{kw["relation_table"]}</field>',
                f'        <field name="column1">{kw["column1"]}</field>',
                f'        <field name="column2">{kw["column2"]}</field>']
    if kw.get("on_delete"):
        out.append(f'        <field name="on_delete">{kw["on_delete"]}</field>')
    if kw.get("required"):
        out.append('        <field name="required" eval="True"/>')
    if kw.get("help"):
        out.append(f'        <field name="help">{escape(kw["help"])}</field>')
    if kw.get("compute"):
        check_code(kw["compute"], rid)
        out += [f'        <field name="depends">{kw["depends"]}</field>',
                f'        <field name="compute">{escape(kw["compute"])}</field>',
                f'        <field name="store" eval="{kw.get("store", True)}"/>',
                '        <field name="readonly" eval="True"/>']
    out.append('    </record>')
    return "\n".join(out)


def model(xmlid, technical, label, mail=False):
    out = [f'    <record id="{xmlid}" model="ir.model">',
           f'        <field name="name">{escape(label)}</field>',
           f'        <field name="model">{technical}</field>']
    if mail:
        out += ['        <field name="is_mail_thread" eval="True"/>',
                '        <field name="is_mail_activity" eval="True"/>']
    out.append('    </record>')
    return "\n".join(out)


def default(field_xmlid, json_value, rid):
    return (f'    <record id="{rid}" model="ir.default">\n'
            f'        <field name="field_id" ref="{field_xmlid}"/>\n'
            f'        <field name="json_value" eval="{json_value}"/>\n'
            f'    </record>')


# ------------------------------------------------------------------ mã tính toán
C = "record.x_company_id"
WAGE = f"({C}.x_tpc_avg_wage_hour or {WAGE_DEFAULT})"

COMPUTE = {
    "x_name": """for record in self:
    record['x_name'] = '%s %s' % (record.x_company_id.name or '', record.x_date.strftime('%d/%m/%Y') if record.x_date else '')""",
    "x_weekday": """names = ['Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy', 'Chủ nhật']
for record in self:
    record['x_weekday'] = names[record.x_date.weekday()] if record.x_date else False""",
    "x_min_hours": """for record in self:
    total = 0.0
    if record.x_date:
        wd = str(record.x_date.weekday())
        tmpls = self.env['x_tpc_khung_ca'].search([('x_company_id', '=', record.x_company_id.id)])
        for t in tmpls:
            if wd in (t.x_weekdays or '0123456'):
                total += (t.x_min_staff or 0) * max((t.x_hour_to or 0) - (t.x_hour_from or 0), 0)
    record['x_min_hours'] = round(total, 2)""",
    # Giống planning_algo.required_hours của bản tự cài
    "x_required_hours": f"""for record in self:
    company = record.x_company_id
    sales = record.x_forecast_sales or 0.0
    base = 0.0
    if sales > 0:
        if company.x_tpc_use_productivity:
            base = sales / (company.x_tpc_productivity_target or {PROD_DEFAULT})
        else:
            base = sales * (company.x_tpc_col_target or {COL_DEFAULT}) / (company.x_tpc_avg_wage_hour or {WAGE_DEFAULT})
    record['x_required_hours'] = round(max(base, record.x_min_hours or 0.0), 2)""",
    "x_actual_hours": """for record in self:
    record['x_actual_hours'] = record.x_attendance_hours or record.x_actual_wh_input or 0.0""",
    "x_variance_hours": """for record in self:
    record['x_variance_hours'] = (record.x_actual_hours - record.x_required_hours) if record.x_actual_hours else 0.0""",
    "x_labour_cost": f"""for record in self:
    record['x_labour_cost'] = round(record.x_actual_hours * {WAGE})""",
    "x_planned_cost": f"""for record in self:
    record['x_planned_cost'] = round(record.x_required_hours * {WAGE})""",
    "x_col_actual": """for record in self:
    record['x_col_actual'] = record.x_labour_cost / record.x_actual_sales if record.x_actual_sales else 0.0""",
    "x_col_planned": """for record in self:
    record['x_col_planned'] = record.x_planned_cost / record.x_actual_sales if record.x_actual_sales else 0.0""",
    "x_productivity": """for record in self:
    record['x_productivity'] = round(record.x_actual_sales / record.x_actual_hours) if record.x_actual_hours else 0.0""",
    "x_over_threshold": f"""for record in self:
    limit = record.x_company_id.x_tpc_alert_threshold or {COL_DEFAULT}
    record['x_over_threshold'] = bool(record.x_actual_sales and record.x_col_actual > limit)""",
    "x_hours": """for record in self:
    record['x_hours'] = max((record.x_hour_to or 0) - (record.x_hour_from or 0), 0)""",
}

FC = "model_x_tpc_forecast"
KC = "model_x_tpc_khung_ca"
CO = "base.model_res_company"


def build_models():
    parts = ['<?xml version="1.0" encoding="utf-8"?>', "<odoo>",
             "    <!-- Định mức trên hồ sơ cửa hàng (mỗi cửa hàng là một công ty) -->"]
    company_fields = [
        ("x_tpc_col_target", "float", "%COL mục tiêu", {"help": "Tỷ lệ 0–1; 13,65% = 0,1365. Để trống dùng 0,1365"}),
        ("x_tpc_avg_wage_hour", "float", "Lương bình quân/giờ (đ)", {"help": "Để trống dùng 40.254 đ. P7 cập nhật hằng tháng"}),
        ("x_tpc_productivity_target", "float", "Năng suất mục tiêu (đ/giờ)", {"help": "Để trống dùng 330.000 đ/giờ"}),
        ("x_tpc_use_productivity", "boolean", "Tính giờ theo năng suất", {"help": "Bỏ chọn: tính theo %COL mục tiêu (cách tính cột Forecast WH)"}),
        ("x_tpc_alert_threshold", "float", "Ngưỡng cảnh báo %COL", {"help": "Tỷ lệ 0–1. Để trống dùng 0,1365"}),
        ("x_tpc_store_manager_id", "many2one", "Quản lý cửa hàng (nhận việc cần làm)", {"relation": "res.users", "on_delete": "set null"}),
        ("x_tpc_alert_user_ids", "many2many", "Người nhận email cảnh báo",
         {"relation": "res.users", "relation_table": "x_tpc_company_alert_user_rel", "column1": "company_id", "column2": "user_id"}),
    ]
    for name, ttype, label, kw in company_fields:
        parts.append(field(CO, name, ttype, label, **kw))

    parts += ["", "    <!-- Khung ca mẫu: mỗi khung gắn một vai trò Planning (= quầy) -->",
              model(KC, "x_tpc_khung_ca", "Khung ca mẫu TPC")]
    parts += [field(KC, "x_name", "char", "Tên khung ca", required=True),
              field(KC, "x_company_id", "many2one", "Cửa hàng", relation="res.company", required=True, on_delete="cascade"),
              field(KC, "x_role_id", "many2one", "Quầy (vai trò Planning)", relation="planning.role", required=True, on_delete="restrict"),
              field(KC, "x_hour_from", "float", "Bắt đầu", required=True),
              field(KC, "x_hour_to", "float", "Kết thúc", required=True),
              field(KC, "x_hours", "float", "Số giờ", compute=COMPUTE["x_hours"], depends="x_hour_from,x_hour_to"),
              field(KC, "x_is_peak", "boolean", "Cao điểm"),
              field(KC, "x_weight", "float", "Tỷ trọng giờ công", help="Giờ đề xuất của ngày chia cho các khung theo tỷ lệ này"),
              field(KC, "x_min_staff", "integer", "Số NV tối thiểu"),
              field(KC, "x_weekdays", "char", "Áp dụng thứ", help="0 = thứ Hai … 6 = Chủ nhật; để trống = mọi ngày")]

    parts += ["", "    <!-- Dự báo & giờ công theo ngày -->", model(FC, "x_tpc_forecast", "Dự báo & giờ công TPC", mail=True)]
    dep_company = "x_company_id.x_tpc_avg_wage_hour"
    fc_fields = [
        ("x_name", "char", "Tên", dict(compute=COMPUTE["x_name"], depends="x_date,x_company_id")),
        ("x_company_id", "many2one", "Cửa hàng", dict(relation="res.company", required=True, on_delete="cascade")),
        ("x_date", "date", "Ngày", dict(required=True)),
        ("x_weekday", "char", "Thứ", dict(compute=COMPUTE["x_weekday"], depends="x_date")),
        ("x_forecast_sales", "float", "Doanh thu dự báo", {}),
        ("x_actual_sales", "float", "Doanh thu thực tế", {}),
        ("x_bp_target", "float", "BP Target", {}),
        ("x_forecast_wh_file", "float", "Forecast WH", dict(help="Cột Forecast WH trong file doanh nghiệp, để đối chiếu")),
        ("x_actual_wh_input", "float", "Actual WH", dict(help="Giờ thực tế nhập từ file khi chưa có chấm công")),
        ("x_attendance_hours", "float", "Giờ chấm công", dict(help="Do hành động 'Cập nhật giờ chấm công' hoặc tác vụ 23:00 điền")),
        ("x_is_estimated", "boolean", "Dự báo ước tính", {}),
        ("x_alert_sent", "boolean", "Đã cảnh báo", {}),
        ("x_min_hours", "float", "Giờ tối thiểu", dict(compute=COMPUTE["x_min_hours"], depends="x_date,x_company_id")),
        ("x_required_hours", "float", "Giờ đề xuất", dict(
            compute=COMPUTE["x_required_hours"],
            depends="x_forecast_sales,x_min_hours,x_company_id.x_tpc_col_target,x_company_id.x_tpc_avg_wage_hour,"
                    "x_company_id.x_tpc_productivity_target,x_company_id.x_tpc_use_productivity")),
        ("x_actual_hours", "float", "Giờ thực tế", dict(compute=COMPUTE["x_actual_hours"], depends="x_attendance_hours,x_actual_wh_input")),
        ("x_variance_hours", "float", "Chênh lệch giờ", dict(compute=COMPUTE["x_variance_hours"], depends="x_actual_hours,x_required_hours")),
        ("x_labour_cost", "float", "Chi phí nhân công", dict(compute=COMPUTE["x_labour_cost"], depends="x_actual_hours," + dep_company)),
        ("x_planned_cost", "float", "Chi phí theo đề xuất", dict(compute=COMPUTE["x_planned_cost"], depends="x_required_hours," + dep_company)),
        ("x_col_actual", "float", "%COL thực tế", dict(compute=COMPUTE["x_col_actual"], depends="x_labour_cost,x_actual_sales")),
        ("x_col_planned", "float", "%COL theo đề xuất", dict(compute=COMPUTE["x_col_planned"], depends="x_planned_cost,x_actual_sales")),
        ("x_productivity", "float", "Productivity (đ/giờ)", dict(compute=COMPUTE["x_productivity"], depends="x_actual_sales,x_actual_hours")),
        ("x_over_threshold", "boolean", "Vượt ngưỡng %COL", dict(
            compute=COMPUTE["x_over_threshold"], depends="x_col_actual,x_actual_sales,x_company_id.x_tpc_alert_threshold")),
    ]
    for name, ttype, label, kw in fc_fields:
        parts.append(field(FC, name, ttype, label, **kw))

    parts += ["", "    <!-- Mặc định cửa hàng = công ty chính (đổi được trên form) -->",
              default("field_x_tpc_forecast_x_company_id", "str(ref('base.main_company'))", "default_forecast_company"),
              default("field_x_tpc_khung_ca_x_company_id", "str(ref('base.main_company'))", "default_khung_ca_company"),
              default("field_x_tpc_khung_ca_x_weight", "'1.0'", "default_khung_ca_weight"),
              default("field_x_tpc_khung_ca_x_min_staff", "'1'", "default_khung_ca_min_staff"),
              "</odoo>", ""]
    return "\n".join(parts)


# ------------------------------------------------------------------ hành động máy chủ
UTC_HELPERS = """tz = timezone(env.user.tz or 'Asia/Ho_Chi_Minh')
utc = timezone('UTC')
def to_utc(day, hours):
    local = tz.localize(datetime.datetime.combine(day, datetime.time(0, 0)) + datetime.timedelta(hours=hours))
    return local.astimezone(utc).replace(tzinfo=None)
"""

ACTIONS = {
    "action_tpc_generate_slots": ("Đề xuất ca trống cho Planning", "list,form", UTC_HELPERS + """
Slot = env['planning.slot']
created = 0
for rec in records:
    if not rec.x_date:
        continue
    company = rec.x_company_id
    old = Slot.search([('company_id', '=', company.id), ('resource_id', '=', False), ('state', '=', 'draft'),
                       ('name', '=', 'TPC đề xuất'),
                       ('start_datetime', '>=', to_utc(rec.x_date, 0)), ('start_datetime', '<', to_utc(rec.x_date, 24))])
    old.unlink()
    wd = str(rec.x_date.weekday())
    tmpls = env['x_tpc_khung_ca'].search([('x_company_id', '=', company.id)]).filtered(
        lambda t: wd in (t.x_weekdays or '0123456'))
    if not tmpls:
        raise UserError('Cửa hàng %s chưa có khung ca mẫu (Nhân công TPC → Cấu hình → Khung ca mẫu).' % company.name)
    total_w = sum(t.x_weight for t in tmpls if t.x_weight > 0)
    vals = []
    # khung cao điểm tạo trước để Auto Plan ưu tiên người rảnh cho giờ đông khách
    for t in tmpls.sorted(lambda t: (not t.x_is_peak, t.x_hour_from)):
        hours = t.x_hour_to - t.x_hour_from
        share = 0.0
        if total_w and hours > 0 and t.x_weight > 0:
            share = rec.x_required_hours * t.x_weight / total_w / hours
        people = max(int(t.x_min_staff or 0), int(share + 0.5))
        for i in range(people):
            vals.append({'name': 'TPC đề xuất', 'company_id': company.id, 'role_id': t.x_role_id.id,
                         'start_datetime': to_utc(rec.x_date, t.x_hour_from),
                         'end_datetime': to_utc(rec.x_date, t.x_hour_to)})
    Slot.create(vals)
    created += len(vals)
    rec.message_post(body='Đã tạo %s ca trống (%.1f giờ đề xuất). Mở Planning, bấm Auto Plan để gán nhân viên.'
                     % (len(vals), rec.x_required_hours))
action = {'type': 'ir.actions.client', 'tag': 'display_notification', 'params': {
    'title': 'Đã tạo %s ca trống' % created, 'type': 'success', 'sticky': False,
    'message': 'Mở Planning → chọn tuần → Auto Plan để gán nhân viên theo quầy, nghỉ phép và giờ làm. '
               'Sau đó chạy “Kiểm tra ca trống” trước khi công bố.'}}
"""),
    "action_tpc_check_open": ("Kiểm tra ca trống trước khi công bố", "list,form", UTC_HELPERS + """
dates = records.mapped('x_date')
if not dates:
    raise UserError('Chọn ít nhất một ngày.')
domain = [('company_id', 'in', records.mapped('x_company_id').ids), ('resource_id', '=', False),
          ('start_datetime', '>=', to_utc(min(dates), 0)), ('start_datetime', '<', to_utc(max(dates), 24))]
count = env['planning.slot'].search_count(domain)
if count:
    action = {'type': 'ir.actions.act_window', 'name': 'Còn %s ca chưa có người – gán người hoặc xoá trước khi công bố' % count,
              'res_model': 'planning.slot', 'view_mode': 'list,form', 'domain': domain, 'target': 'current'}
else:
    action = {'type': 'ir.actions.client', 'tag': 'display_notification', 'params': {
        'title': 'Không còn ca trống', 'type': 'success', 'sticky': False,
        'message': 'Có thể công bố lịch trong Planning (nút Publish).'}}
"""),
    "action_tpc_refresh_attendance": ("Cập nhật giờ chấm công", "list,form", UTC_HELPERS + """
Attendance = env['hr.attendance'].sudo()
for rec in records:
    if not rec.x_date:
        continue
    atts = Attendance.search([('employee_id.company_id', '=', rec.x_company_id.id), ('check_out', '!=', False),
                              ('check_in', '>=', to_utc(rec.x_date, 0)), ('check_in', '<', to_utc(rec.x_date, 24))])
    rec.write({'x_attendance_hours': round(sum(atts.mapped('worked_hours')), 2)})
"""),
    "action_tpc_send_alert": ("Gửi cảnh báo %COL", "list,form", """
todo = records.filtered(lambda r: r.x_over_threshold and not r.x_alert_sent)
if not todo:
    raise UserError('Không có ngày nào vượt ngưỡng %COL cần cảnh báo.')
for company in todo.mapped('x_company_id'):
    days = todo.filtered(lambda r: r.x_company_id == company).sorted('x_date')
    limit = (company.x_tpc_alert_threshold or 0.1365) * 100
    rows = ''.join('<tr><td>%s</td><td style="text-align:right">%.2f%%</td><td style="text-align:right">%.1f</td>'
                   '<td style="text-align:right">%.1f</td></tr>'
                   % (d.x_date.strftime('%d/%m/%Y'), d.x_col_actual * 100, d.x_actual_hours, d.x_required_hours)
                   for d in days)
    body = ('<p>Cửa hàng <b>%s</b> có %s ngày %%COL vượt ngưỡng %.2f%%.</p>'
            '<table border="1" cellpadding="4" style="border-collapse:collapse">'
            '<tr><th>Ngày</th><th>%%COL</th><th>Giờ thực tế</th><th>Giờ đề xuất</th></tr>%s</table>'
            '<p>Vui lòng xem lại xếp ca các ngày tới.</p>') % (company.name, len(days), limit, rows)
    emails = [u.email for u in company.x_tpc_alert_user_ids if u.email]
    if emails:
        env['mail.mail'].sudo().create({'subject': '[TPC] Cảnh báo %%COL – %s – %s ngày' % (company.name, len(days)),
                                        'body_html': body, 'email_to': ','.join(emails)})
    for d in days:
        d.message_post(body='Cảnh báo: %%COL %.2f%% vượt ngưỡng %.2f%%.' % (d.x_col_actual * 100, limit))
    manager = company.x_tpc_store_manager_id or company.x_tpc_alert_user_ids[:1]
    if manager:
        days[0].activity_schedule('mail.mail_activity_data_todo', user_id=manager.id,
                                  summary='Xem lại xếp ca: %s ngày vượt %%COL' % len(days),
                                  note=', '.join(d.x_date.strftime('%d/%m') for d in days))
    days.write({'x_alert_sent': True})
"""),
    "action_tpc_estimate": ("Ước tính dự báo còn thiếu (TB cùng thứ 4 tuần)", "list", """
Forecast = env['x_tpc_forecast']
done = 0
for rec in records.filtered(lambda r: r.x_date and not r.x_forecast_sales):
    values = []
    for k in range(1, 5):
        prev = Forecast.search([('x_company_id', '=', rec.x_company_id.id),
                                ('x_date', '=', rec.x_date - datetime.timedelta(days=7 * k))], limit=1)
        if prev and prev.x_actual_sales:
            values.append(prev.x_actual_sales)
    if values:
        rec.write({'x_forecast_sales': round(sum(values) / len(values)), 'x_is_estimated': True})
        done += 1
action = {'type': 'ir.actions.client', 'tag': 'display_notification', 'params': {
    'title': 'Đã ước tính %s ngày' % done, 'type': 'info', 'sticky': False,
    'message': 'Ngày không có doanh thu cùng thứ trong 4 tuần trước được giữ nguyên.'}}
"""),
}


def build_actions():
    parts = ['<?xml version="1.0" encoding="utf-8"?>', "<odoo>"]
    for xmlid, (name, vtypes, code) in ACTIONS.items():
        code = code.strip("\n")
        check_code(code, xmlid)
        parts.append(
            f'    <record id="{xmlid}" model="ir.actions.server">\n'
            f'        <field name="name">{escape(name)}</field>\n'
            f'        <field name="model_id" ref="{FC}"/>\n'
            f'        <field name="binding_model_id" ref="{FC}"/>\n'
            f'        <field name="binding_view_types">{vtypes}</field>\n'
            f'        <field name="state">code</field>\n'
            f'        <field name="code">{escape(code)}</field>\n'
            f'    </record>')
    parts += ["</odoo>", ""]
    return "\n".join(parts)


CRON_CODE = """today = datetime.date.today()
recs = model.search([('x_date', '>=', today - datetime.timedelta(days=7)), ('x_date', '<=', today)])
if recs:
    env.ref('tpc_labour_online.action_tpc_refresh_attendance').with_context(
        active_model='x_tpc_forecast', active_ids=recs.ids).run()
    pending = recs.filtered(lambda r: r.x_over_threshold and not r.x_alert_sent)
    if pending:
        env.ref('tpc_labour_online.action_tpc_send_alert').with_context(
            active_model='x_tpc_forecast', active_ids=pending.ids).run()"""


def build_cron():
    check_code(CRON_CODE, "cron")
    return f"""<?xml version="1.0" encoding="utf-8"?>
<odoo noupdate="1">
    <record id="cron_tpc_daily_col" model="ir.cron">
        <field name="name">TPC: %COL hằng ngày và cảnh báo (23:00)</field>
        <field name="model_id" ref="{FC}"/>
        <field name="state">code</field>
        <field name="code">{escape(CRON_CODE)}</field>
        <field name="interval_number">1</field>
        <field name="interval_type">days</field>
        <!-- 23:00 giờ Việt Nam = 16:00 UTC -->
        <field name="nextcall" eval="(DateTime.now().replace(hour=16, minute=0, second=0)).strftime('%Y-%m-%d %H:%M:%S')"/>
        <field name="active" eval="True"/>
    </record>
</odoo>
"""


def main():
    os.makedirs(os.path.join(MOD, "data"), exist_ok=True)
    files = {"data/models.xml": build_models(), "data/server_actions.xml": build_actions(), "data/cron.xml": build_cron()}
    for rel, text in files.items():
        with open(os.path.join(MOD, rel), "w", encoding="utf-8") as fh:
            fh.write(text)
    zpath = os.path.join(HERE, NAME + ".zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _dirs, names in os.walk(MOD):
            for n in names:
                full = os.path.join(root, n)
                z.write(full, os.path.join(NAME, os.path.relpath(full, MOD)))
    print("Đã ghi", ", ".join(files), "và", zpath)


if __name__ == "__main__":
    main()
