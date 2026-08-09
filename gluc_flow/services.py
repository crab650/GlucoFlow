from datetime import date


GLUCOSE_FIELDS = {
    "fasting_glucose": 5.1,
    "breakfast_glucose": 7.8,
    "lunch_glucose": 7.8,
    "dinner_glucose": 7.8,
}
GLUCOSE_UNITS = ("mmol/L", "mg/dL")


def normalize_glucose_unit(value):
    return value if value in GLUCOSE_UNITS else "mmol/L"


def glucose_to_mmol(value, unit):
    if value is None:
        return None
    return float(value) / 18 if normalize_glucose_unit(unit) == "mg/dL" else float(value)


def glucose_from_mmol(value, unit):
    if value is None:
        return None
    if normalize_glucose_unit(unit) == "mg/dL":
        return int(round(float(value) * 18))
    return round(float(value), 1)

TEXT_FIELDS = (
    "breakfast_time",
    "breakfast_food",
    "lunch_time",
    "lunch_food",
    "dinner_time",
    "dinner_food",
    "notes",
)


def parse_iso_date(value: str) -> date:
    return date.fromisoformat(value)


def normalize_record(form, unit="mmol/L"):
    values = {}
    errors = []
    for field, limit in GLUCOSE_FIELDS.items():
        raw = form.get(field, "").strip()
        if not raw:
            values[field] = None
            continue
        try:
            number = float(raw)
            minimum, maximum = (18, 720) if normalize_glucose_unit(unit) == "mg/dL" else (1, 40)
            if not minimum <= number <= maximum:
                raise ValueError
            values[field] = round(glucose_to_mmol(number, unit), 1)
        except ValueError:
            errors.append(("invalid_glucose", {"value": raw}))

    for field in TEXT_FIELDS:
        value = form.get(field, "").strip()
        max_length = 1000 if field == "notes" else 300
        if len(value) > max_length:
            errors.append(("field_too_long", {"field": field}))
        values[field] = value or None
    return values, errors


def glucose_status(value, threshold):
    if value is None:
        return "empty"
    return "normal" if value <= threshold else "high"
