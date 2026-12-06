import io
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

from ..domain import oee_sheet
from ..domain.errors import ProductionError

SLOT_HEADERS = ("Date", "Machine", "Shift", "Time", "Slot min", "Programmed stop min", "Weighted TC", "Target",
                "Good", "Non-conforming", "OEE", "Setup min", "Technical min", "Organizational min",
                "Programmed reason", "Setup reason", "Technical reason", "Broken tool", "Organizational reason", "Note")
PART_HEADERS = ("Date", "Machine", "Shift", "Time", "Part number", "TC (min)", "Good", "Non-conforming")
SLOT_FIELDS = ("slot_minutes", "stop_min", "wtc", "target", "good", "scrap", "oee", "setup_min", "tech_min",
               "org_min", "r_programmed", "r_setup", "r_technical", "r_tool", "r_organizational", "note")
OEE_COLUMN = 11


def checked_month(month):
    try:
        datetime.strptime(month + "-01", "%Y-%m-%d")
    except ValueError as exc:
        raise ProductionError("Invalid month, use YYYY-MM") from exc
    return month


def styled(sheet):
    for cell in sheet[1]:
        cell.font = Font(bold=True)
    sheet.freeze_panes = "A2"
    for idx in range(1, sheet.max_column + 1):
        sheet.column_dimensions[get_column_letter(idx)].width = 16


class SheetExport:

    def __init__(self, sheets):
        self.sheets = sheets

    def workbook(self, machine_id, month, translate):
        checked_month(month)
        machine = self.sheets.find_machine(machine_id)
        wb = Workbook()
        slots = wb.active
        slots.title = translate("Slots")
        slots.append([translate(h) for h in SLOT_HEADERS])
        parts = wb.create_sheet(translate("Parts"))
        parts.append([translate(h) for h in PART_HEADERS])
        for work_date, rows, tcs in self.sheets.month_sheets(machine_id, month):
            for r in rows:
                if not oee_sheet.row_has_data(r):
                    continue
                shift = translate(oee_sheet.SHIFT_NAMES[r["shift"]])
                slots.append([work_date, machine["code"], shift, r["label"]] + [r[f] for f in SLOT_FIELDS])
                for i in r["items"]:
                    parts.append([work_date, machine["code"], shift, r["label"], i["material"],
                                  tcs.get(i["material"]) or None, i["good"], i["scrap"]])
        for sheet in (slots, parts):
            styled(sheet)
        for row in slots.iter_rows(min_row=2, min_col=OEE_COLUMN, max_col=OEE_COLUMN):
            row[0].number_format = "0.0%"
        buffer = io.BytesIO()
        wb.save(buffer)
        return machine, buffer.getvalue()
