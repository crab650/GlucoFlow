import calendar
from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, send_file, session, url_for

from .db import get_db
from .security import login_required, validate_csrf
from .services import (GLUCOSE_FIELDS, glucose_from_mmol, glucose_status,
                       normalize_glucose_unit, normalize_record, parse_iso_date)
from .i18n import LANGUAGES, translate
from .export import build_month_workbook


bp = Blueprint("web", __name__)


def selected_month():
    raw = request.args.get("month", date.today().strftime("%Y-%m"))
    try:
        year, month = (int(part) for part in raw.split("-"))
        if not 1 <= month <= 12:
            raise ValueError
        return year, month
    except (ValueError, TypeError):
        abort(400, description=translate("invalid_month"))


def user_glucose_units(db=None):
    db = db or get_db()
    row = db.execute(
        "SELECT input_glucose_unit, display_glucose_unit FROM users WHERE id = ?",
        (session["user_id"],),
    ).fetchone()
    if not row:
        return "mmol/L", "mmol/L"
    return (normalize_glucose_unit(row["input_glucose_unit"]),
            normalize_glucose_unit(row["display_glucose_unit"]))


def chart_data(rows, days_in_month, glucose_unit="mmol/L"):
    definitions = (
        ("fasting_glucose", translate("fasting"), "#1769d2"),
        ("breakfast_glucose", translate("breakfast"), "#0b9b67"),
        ("lunch_glucose", translate("lunch"), "#f2a93b"),
        ("dinner_glucose", translate("dinner"), "#9b6ee5"),
    )
    values = [glucose_from_mmol(row[field], glucose_unit) for row in rows for field, _, _ in definitions if row[field] is not None]
    if not values:
        return {"series": [], "y_ticks": [], "has_data": False}
    y_min = max(0, int(min(values)) - 1)
    y_max = int(max(values)) + 2
    if y_max - y_min < 4:
        y_max = y_min + 4

    def point(day, value):
        x = 55 + ((day - 1) / max(1, days_in_month - 1)) * 920
        y = 205 - ((float(value) - y_min) / (y_max - y_min)) * 170
        return round(x, 1), round(y, 1)

    series = []
    for field, label, color in definitions:
        points = [point(int(row["record_date"][-2:]), glucose_from_mmol(row[field], glucose_unit)) for row in rows if row[field] is not None]
        series.append({"label": label, "color": color, "points": points})
    ticks = []
    for index in range(5):
        value = y_min + (y_max - y_min) * index / 4
        ticks.append({"value": f"{value:.2f}", "y": round(205 - index * 42.5, 1)})
    return {"series": series, "y_ticks": list(reversed(ticks)), "has_data": True}


@bp.post("/language/<code>")
def set_language(code):
    validate_csrf()
    if code in LANGUAGES:
        session["language"] = code
    next_url = request.form.get("next", "")
    if not next_url.startswith("/") or next_url.startswith("//"):
        next_url = url_for("web.dashboard")
    return redirect(next_url)


@bp.get("/")
@login_required
def dashboard():
    year, month = selected_month()
    first = f"{year:04d}-{month:02d}-01"
    last = f"{year:04d}-{month:02d}-{calendar.monthrange(year, month)[1]:02d}"
    rows = get_db().execute(
        "SELECT * FROM daily_records WHERE user_id = ? AND record_date BETWEEN ? AND ?",
        (session["user_id"], first, last),
    ).fetchall()
    records = {row["record_date"]: row for row in rows}
    days = []
    for day_number in range(1, calendar.monthrange(year, month)[1] + 1):
        current = date(year, month, day_number)
        days.append((current, records.get(current.isoformat())))
    previous = (date(year, month, 1).replace(day=1).toordinal() - 1)
    previous_date = date.fromordinal(previous)
    next_date = date.fromordinal(date(year, month, calendar.monthrange(year, month)[1]).toordinal() + 1)
    _input_unit, display_unit = user_glucose_units()
    chart = chart_data(rows, calendar.monthrange(year, month)[1], display_unit)
    return render_template(
        "dashboard.html", days=days, year=year, month=month,
        previous_month=previous_date.strftime("%Y-%m"), next_month=next_date.strftime("%Y-%m"),
        today_iso=date.today().isoformat(), chart=chart, glucose_unit=display_unit,
    )


@bp.post("/display-unit")
@login_required
def set_display_unit():
    validate_csrf()
    unit = normalize_glucose_unit(request.form.get("display_glucose_unit"))
    db = get_db()
    db.execute("UPDATE users SET display_glucose_unit = ? WHERE id = ?", (unit, session["user_id"]))
    db.commit()
    next_url = request.form.get("next", "")
    if not next_url.startswith("/") or next_url.startswith("//"):
        next_url = url_for("web.dashboard")
    return redirect(next_url)


@bp.get("/export.xlsx")
@login_required
def export_excel():
    year, month = selected_month()
    first = f"{year:04d}-{month:02d}-01"
    last = f"{year:04d}-{month:02d}-{calendar.monthrange(year, month)[1]:02d}"
    rows = get_db().execute(
        "SELECT * FROM daily_records WHERE user_id = ? AND record_date BETWEEN ? AND ? ORDER BY record_date",
        (session["user_id"], first, last),
    ).fetchall()
    _input_unit, display_unit = user_glucose_units()
    output = build_month_workbook(rows, year, month, session.get("display_name", ""), display_unit)
    return send_file(
        output,
        as_attachment=True,
        download_name=f"glucoflow-{year}-{month:02d}.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@bp.route("/records/<record_date>", methods=("GET", "POST"))
@login_required
def edit_record(record_date):
    try:
        selected_date = parse_iso_date(record_date)
    except ValueError:
        abort(404)
    db = get_db()
    record = db.execute(
        "SELECT * FROM daily_records WHERE user_id = ? AND record_date = ?",
        (session["user_id"], selected_date.isoformat()),
    ).fetchone()
    input_unit, _display_unit = user_glucose_units(db)
    if request.method == "POST":
        validate_csrf()
        input_unit = normalize_glucose_unit(request.form.get("input_glucose_unit", input_unit))
        db.execute("UPDATE users SET input_glucose_unit = ? WHERE id = ?", (input_unit, session["user_id"]))
        values, errors = normalize_record(request.form, input_unit)
        # Preserve fields omitted by a partial/mobile submission. An explicitly
        # submitted blank still clears that field, while an absent field keeps
        # the value saved earlier in the day.
        if record is not None:
            for field in values:
                if field not in request.form:
                    values[field] = record[field]
        if errors:
            for error in errors:
                key, context = error
                flash(translate(key, **context), "error")
            record = values
        else:
            columns = list(GLUCOSE_FIELDS) + [
                "breakfast_time", "breakfast_food", "lunch_time", "lunch_food",
                "dinner_time", "dinner_food", "notes"
            ]
            ordered = [values[name] for name in columns]
            updates = ", ".join(f"{name} = excluded.{name}" for name in columns)
            placeholders = ", ".join("?" for _ in range(len(columns) + 2))
            db.execute(
                f"INSERT INTO daily_records (user_id, record_date, {', '.join(columns)}) "
                f"VALUES ({placeholders}) ON CONFLICT(user_id, record_date) DO UPDATE SET "
                f"{updates}, updated_at = CURRENT_TIMESTAMP",
                [session["user_id"], selected_date.isoformat(), *ordered],
            )
            db.commit()
            flash(translate("saved"), "success")
            return redirect(url_for("web.dashboard", month=selected_date.strftime("%Y-%m")))
    # Existing records are sqlite3.Row objects; convert them because the form
    # uses dict.get() for fields that users may complete later in the day.
    record_values = dict(record) if record is not None else {}
    for field in GLUCOSE_FIELDS:
        if field in record_values:
            record_values[field] = glucose_from_mmol(record_values[field], input_unit)
    return render_template("record_form.html", record=record_values, selected_date=selected_date, glucose_unit=input_unit)


@bp.app_template_filter("glucose_status")
def status_filter(value, threshold):
    return glucose_status(value, threshold)


@bp.app_template_filter("glucose_value")
def glucose_value_filter(value, unit):
    converted = glucose_from_mmol(value, unit)
    return f"{converted:.2f}" if converted is not None else ""
