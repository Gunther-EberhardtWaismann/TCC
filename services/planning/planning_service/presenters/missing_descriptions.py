import io

import pandas as pd

WIDTHS = (("A", 18), ("B", 28), ("C", 50), ("D", 50))


def workbook(rows):
    buffer = io.BytesIO()
    frame = pd.DataFrame(rows, columns=["material", "used_as", "routing_text"]).rename(
        columns={"material": "Material", "used_as": "Used as", "routing_text": "Routing text (hint)"})
    frame["Description"] = ""
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        frame.to_excel(writer, index=False, sheet_name="Missing descriptions")
        sheet = writer.sheets["Missing descriptions"]
        for column, width in WIDTHS:
            sheet.column_dimensions[column].width = width
    return buffer.getvalue()
