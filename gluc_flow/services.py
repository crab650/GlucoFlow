from datetime import date


GLUCOSE_FIELDS = {
    "fasting_glucose": 5.1,
    "breakfast_glucose": 7.8,
    "lunch_glucose": 7.8,
    "dinner_glucose": 7.8,
}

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


def normalize_record(form):
    values = {}
    errors = []
    for field, limit in GLUCOSE_FIELDS.items():
        raw = form.get(field, "").strip()
        if not raw:
            values[field] = None
            continue
        try:
            number = float(raw)
            if not 1 <= number <= 40:
                raise ValueError
            values[field] = round(number, 1)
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
