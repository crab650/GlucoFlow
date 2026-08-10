from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .i18n import translate
from .services import GLUCOSE_FIELDS, glucose_from_mmol


def build_month_workbook(rows, year, month, display_name, glucose_unit="mmol/L"):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = f"{year}-{month:02d}"
    sheet.freeze_panes = "A4"

    sheet.merge_cells("A1:L1")
    sheet["A1"] = f"GlucoFlow · {translate('tracking_title')} · {year}-{month:02d}"
    sheet["A1"].font = Font(size=16, bold=True, color="FFFFFF")
    sheet["A1"].fill = PatternFill("solid", fgColor="123A73")
    sheet["A1"].alignment = Alignment(horizontal="center")
    sheet.merge_cells("A2:L2")
    sheet["A2"] = display_name

    headings = [
        translate("date"), translate("fasting"),
        f"{translate('breakfast')} {translate('time')}", f"{translate('breakfast')} {translate('food')}", f"{translate('breakfast')} {translate('after_hour')}",
        f"{translate('lunch')} {translate('time')}", f"{translate('lunch')} {translate('food')}", f"{translate('lunch')} {translate('after_hour')}",
        f"{translate('dinner')} {translate('time')}", f"{translate('dinner')} {translate('food')}", f"{translate('dinner')} {translate('after_hour')}",
        translate("notes"),
    ]
    for column, heading in enumerate(headings, 1):
        if column in (2, 5, 8, 11):
            heading = f"{heading} ({glucose_unit})"
        cell = sheet.cell(3, column, heading)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1769D2")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    fields = (
        "record_date", "fasting_glucose", "breakfast_time", "breakfast_food", "breakfast_glucose",
        "lunch_time", "lunch_food", "lunch_glucose", "dinner_time", "dinner_food", "dinner_glucose", "notes",
    )
    for row_index, record in enumerate(rows, 4):
        for column, field in enumerate(fields, 1):
            value = record[field]
            if field in GLUCOSE_FIELDS:
                value = glucose_from_mmol(value, glucose_unit)
            cell = sheet.cell(row_index, column, value)
            if field in GLUCOSE_FIELDS and value is not None:
                cell.number_format = "0.00"
        for column, field, limit in ((2, "fasting_glucose", 5.1), (5, "breakfast_glucose", 7.8), (8, "lunch_glucose", 7.8), (11, "dinner_glucose", 7.8)):
            value = record[field]
            if value is not None:
                sheet.cell(row_index, column).fill = PatternFill("solid", fgColor="E7F8F1" if value <= limit else "FFF0EF")
                sheet.cell(row_index, column).font = Font(color="0B9B67" if value <= limit else "D74B4B", bold=True)

    widths = [14, 15, 14, 28, 18, 14, 28, 18, 14, 28, 18, 35]
    for index, width in enumerate(widths, 1):
        sheet.column_dimensions[get_column_letter(index)].width = width
    sheet.auto_filter.ref = f"A3:L{max(3, len(rows) + 3)}"

    output = BytesIO()
    workbook.save(output)
    output.seek(0)
    return output
