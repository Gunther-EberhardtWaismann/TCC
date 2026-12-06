import io

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

HEADER_FILL = "0A6ED1"


def template_sheet(wb, spec):
    ws = wb.active
    ws.title = "Template"
    ws.append(list(spec.headers))
    ws.append(list(spec.example))
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=HEADER_FILL)
    for i, header in enumerate(spec.headers, start=1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = max(12, min(34, len(str(header)) + 4))
    ws.freeze_panes = "A2"


def instructions_sheet(wb, spec):
    info = wb.create_sheet("Instructions")
    info.column_dimensions["A"].width = 26
    info.column_dimensions["B"].width = 110
    info.append(["Sheet", spec.title])
    info.append(["Required columns", spec.required])
    info.append(["Example row", "Row 2 of the sheet Template is only an example: overwrite or delete it."])
    for line in spec.notes:
        info.append(["Note", line])
    info.append(["Columns", ", ".join(map(str, spec.headers))])
    for row in info.iter_rows():
        row[0].font = Font(bold=True)
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")


def build_workbook(spec):
    wb = Workbook()
    template_sheet(wb, spec)
    instructions_sheet(wb, spec)
    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
