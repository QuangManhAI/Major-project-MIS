"""Thuật toán xếp ca theo dự báo doanh thu – không phụ thuộc Odoo.

Tách riêng để kiểm thử được bằng Python thuần (xem odoo/tests_offline) và để các model
Odoo chỉ lo phần đọc/ghi dữ liệu. Mọi số giờ tính bằng giờ thập phân (10.5 = 10:30).
"""
import math
from datetime import timedelta


def required_hours(forecast_sales, col_target, avg_wage_hour, method="col",
                   productivity_target=0.0, min_hours=0.0):
    """Giờ công đề xuất của một ngày.

    method="col":          doanh thu dự báo × %COL mục tiêu ÷ lương bình quân/giờ
                           (cách doanh nghiệp đang tính cột Forecast WH).
    method="productivity": doanh thu dự báo ÷ năng suất mục tiêu (330.000 đ/giờ).
    Kết quả không thấp hơn min_hours (tổng giờ tối thiểu để mỗi quầy luôn có người).
    """
    if forecast_sales <= 0:
        base = 0.0
    elif method == "productivity":
        if productivity_target <= 0:
            raise ValueError("Năng suất mục tiêu phải lớn hơn 0")
        base = forecast_sales / productivity_target
    else:
        if avg_wage_hour <= 0:
            raise ValueError("Lương bình quân/giờ phải lớn hơn 0")
        base = forecast_sales * col_target / avg_wage_hour
    return round(max(base, min_hours), 2)


def min_hours_from_templates(templates):
    """Tổng giờ tối thiểu = Σ (số người tối thiểu × số giờ) của các khung ca."""
    return round(sum(t["min_staff"] * t["hours"] for t in templates), 2)


def allocate_slots(total_hours, templates):
    """Chia tổng giờ cho các khung ca theo tỷ trọng.

    templates: list dict {id, hours, weight, min_staff}.
    Số người của khung i = max(min_staff, làm tròn(H × w_i / Σw / số giờ của khung)).
    Trả về list (template_id, số người).
    """
    total_weight = sum(t["weight"] for t in templates if t["weight"] > 0)
    out = []
    for t in templates:
        share = 0.0
        if total_weight > 0 and t["hours"] > 0 and t["weight"] > 0:
            share = total_hours * t["weight"] / total_weight / t["hours"]
        # làm tròn nửa lên để 2,5 người thành 3 người (không dùng round() kiểu ngân hàng)
        people = int(math.floor(share + 0.5))
        out.append((t["id"], max(int(t["min_staff"]), people)))
    return out


def overlaps(a_from, a_to, b_from, b_to):
    return a_from < b_to and b_from < a_to


def assign(slots, employees):
    """Gán nhân viên vào từng chỗ trống của ca.

    slots: list dict {key, date, station, hour_from, hour_to}; thứ tự trong list là thứ tự ưu tiên.
    employees: list dict {
        id, stations (set quầy đã ĐẠT), max_week_hours,
        week_hours: dict {week_key: giờ đã có}, busy: dict {date: [(from, to)]},
        leave_dates: set ngày có đơn nghỉ đã duyệt,
        availability: dict {date: [(from, to)]} hoặc None nếu không khai (coi như rảnh) }
    Điều kiện: đạt quầy, không nghỉ, không trùng ca, không vượt giờ tối đa/tuần, nằm trong lịch rảnh.
    Nhiều người cùng đủ điều kiện thì ưu tiên người ít giờ nhất trong tuần, rồi theo id.
    Trả về dict {slot_key: employee_id hoặc None}.
    """
    result = {}
    for slot in slots:
        day = slot["date"]
        week = week_key(day)
        hours = slot["hour_to"] - slot["hour_from"]
        candidates = []
        for emp in employees:
            if slot["station"] not in emp["stations"]:
                continue
            if day in emp["leave_dates"]:
                continue
            busy = emp["busy"].get(day, [])
            if any(overlaps(slot["hour_from"], slot["hour_to"], f, t) for f, t in busy):
                continue
            used = emp["week_hours"].get(week, 0.0)
            if used + hours > emp["max_week_hours"] + 1e-6:
                continue
            avail = emp.get("availability")
            if avail is not None:
                windows = avail.get(day, [])
                if not any(f <= slot["hour_from"] and slot["hour_to"] <= t for f, t in windows):
                    continue
            candidates.append((used, emp["id"], emp))
        if not candidates:
            result[slot["key"]] = None
            continue
        candidates.sort(key=lambda c: (c[0], c[1]))
        emp = candidates[0][2]
        emp["busy"].setdefault(day, []).append((slot["hour_from"], slot["hour_to"]))
        emp["week_hours"][week] = emp["week_hours"].get(week, 0.0) + hours
        result[slot["key"]] = emp["id"]
    return result


def week_key(day):
    """Tuần bắt đầu từ thứ Hai."""
    return day - timedelta(days=day.weekday())


def labour_metrics(actual_sales, actual_hours, avg_wage_hour):
    """Chi phí nhân công, %COL (tỷ lệ 0–1) và Productivity của một ngày."""
    cost = actual_hours * avg_wage_hour
    col = cost / actual_sales if actual_sales else 0.0
    productivity = actual_sales / actual_hours if actual_hours else 0.0
    return round(cost), col, productivity


def suggest_forecast(history, target_date, weeks=4):
    """Dự báo doanh thu khi thiếu số liệu: trung bình cùng thứ của `weeks` tuần gần nhất.

    history: dict {date: doanh thu thực tế}. Trả None nếu không có tuần nào có dữ liệu.
    """
    values = []
    for k in range(1, weeks + 1):
        d = target_date - timedelta(days=7 * k)
        if history.get(d):
            values.append(history[d])
    if not values:
        return None
    return round(sum(values) / len(values))
