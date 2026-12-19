// Gọi API Kiosk có sẵn của Odoo (hr_attendance). Không cần đăng nhập, chỉ cần mã kiosk của công ty.
// Đã thử trên edu-tpc.odoo.com ngày 19/12/2026, xem BAO_CAO_CHAM_CONG.md mục 6.

// Người dùng dán cả đường link Kiosk: https://<tên>.odoo.com/hr_attendance/<mã kiosk>
export function parseKioskUrl(text) {
  const m = String(text).trim().match(/^(https?:\/\/[^/]+)\/hr_attendance\/([A-Za-z0-9-]+)\/?$/);
  return m ? { baseUrl: m[1], token: m[2] } : null;
}

async function rpc(cfg, path, params) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), 15000);
  try {
    const r = await fetch(cfg.baseUrl + path, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ jsonrpc: '2.0', method: 'call', id: Date.now(), params: { token: cfg.token, ...params } }),
      signal: ctrl.signal,
    });
    if (!r.ok) throw new Error('Odoo trả lỗi HTTP ' + r.status);
    const j = await r.json();
    if (j.error) throw new Error(j.error.data?.message || j.error.message || 'Lỗi Odoo');
    return j.result;
  } finally {
    clearTimeout(timer);
  }
}

// API Kiosk không trả mã nhân viên (Tham chiếu nhân viên / Mã số thẻ) và chỉ cho lọc theo tên.
// Trên edu-tpc cả 49 nhân viên có mã = "TPC" + (ID - 25), kiểm tra ngày 19/12/2026;
// thêm nhân viên mới mà mã không theo quy luật này thì sửa CODE_OFFSET hoặc bỏ phần mã.
const CODE_OFFSET = 25;
const employeeCode = (id) => (id > CODE_OFFSET ? 'TPC' + String(id - CODE_OFFSET).padStart(3, '0') : '');

// Danh sách nhân viên hiện trên máy. Sai mã kiosk thì Odoo trả {} -> báo lỗi.
export async function getEmployees(cfg) {
  const res = await rpc(cfg, '/hr_attendance/employees_infos', { limit: 500, offset: 0, domain: [] });
  if (!res || !Array.isArray(res.records)) throw new Error('Mã kiosk không đúng');
  return res.records.map((e) => ({
    id: e.id,
    name: e.display_name,
    code: employeeCode(e.id),
    job: e.job_id || '',
    checkedIn: e.status === 'checked_in',
  }));
}

// Chấm công: Odoo tự quyết vào ca hay ra ca. Sai PIN thì trả {} -> null.
export async function punch(cfg, employeeId, pin) {
  const res = await rpc(cfg, '/hr_attendance/manual_selection', { employee_id: employeeId, pin_code: pin });
  if (!res || !res.id) return null;
  return {
    checkedIn: res.attendance_state === 'checked_in',
    workedHours: res.last_attendance_worked_hours || 0,
    hoursToday: res.hours_today || 0,
  };
}
