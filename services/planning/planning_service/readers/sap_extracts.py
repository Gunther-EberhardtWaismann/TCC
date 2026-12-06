import re
from types import MappingProxyType

import pandas as pd

from ..repositories.requirements_repository import REQUIREMENT_COLUMNS
from ..repositories.stock_repository import STOCK_COLUMNS

STOCK_HEADERS = MappingProxyType({
    "warehouse_no": ("LGNUM", "WAREHOUSE NO", "WAREHOUSE_NO"), "quant_no": ("LQNUM", "QUANT NO", "QUANT_NO"),
    "material": ("MATNR", "MATERIAL"), "plant": ("WERKS", "PLANT"),
    "storage_location": ("LGORT", "STORAGE LOCATION", "STORAGE_LOCATION"), "batch": ("CHARG", "BATCH"),
    "stock_category": ("BESTQ", "STOCK CATEGORY", "STOCK_CATEGORY"), "total_qty": ("GESME", "TOTAL QTY", "TOTAL_QTY"),
    "available_qty": ("VERME", "AVAILABLE QTY", "AVAILABLE_QTY"), "unit": ("MEINS", "UNIT"),
    "storage_type": ("LGTYP", "STORAGE TYPE", "STORAGE_TYPE"), "storage_bin": ("LGPLA", "STORAGE BIN", "STORAGE_BIN"),
})
REQUIREMENT_HEADERS = MappingProxyType({
    "customer_name": ("NOME DO CLIENTE", "CUSTOMER NAME", "CUSTOMER_NAME"), "material": ("MATERIAL",),
    "short_text": ("TEXTO BREVE DE MATERIAL", "MATERIAL SHORT TEXT", "SHORT TEXT", "SHORT_TEXT"),
    "mrp_element_data": ("DADOS PARA ELEMENTO MRP", "MRP ELEMENT DATA", "MRP_ELEMENT_DATA"),
    "mrp_element": ("ELEMENTO MRP", "MRP ELEMENT", "MRP_ELEMENT"), "net_value": ("NET VALUE", "NET_VALUE"),
    "quantity": ("ENTRADA/NECESS.", "RECEIPT/REQUIREMENT", "QUANTITY"), "stock": ("STOCK",),
    "mrp_date": ("DATA REM./FIM BASE", "MRP DATE", "MRP_DATE"), "req_av_date": ("REQAVDATE", "REQ AV DATE", "REQ_AV_DATE"),
    "req_delivery_date": ("REQDLVDATE(ITEM)", "REQDLVDATE(HEADER)", "REQ DELIVERY DATE", "REQ_DELIVERY_DATE"),
    "mrp_controller": ("MRP CONTROLLER", "MRP_CONTROLLER"),
})
REQUIRED_REQUIREMENT_COLUMNS = ("material", "mrp_element", "quantity", "mrp_date", "mrp_controller")
REQUIRED_STOCK_COLUMNS = ("material", "storage_location", "available_qty")
QUANTITY_COLUMNS = ("total_qty", "available_qty")
ISO_DATE = re.compile(r"^\d{4}-\d{1,2}-\d{1,2}")
EXCEL_SERIAL = re.compile(r"^\d{5}(\.\d+)?$")


def pick_columns(frame, header_map):
    lookup = {alias.upper(): column for column, aliases in header_map.items() for alias in aliases}
    frame.columns = [lookup.get(str(c).strip().upper(), str(c).strip().lower()) for c in frame.columns]
    return frame


def clean_quantity(series, absolute=False):
    text = series.astype(str).str.replace(" ", "", regex=False)
    if absolute:
        text = text.str.replace("-", "", regex=False)
    text = text.str.replace(",", ".", regex=False)
    numbers = pd.to_numeric(text, errors="coerce").fillna(0.0)
    return (numbers.abs() if absolute else numbers).round().astype(int)


def clean_date(series):
    text = series.where(series.notna(), "").astype(str).str.strip().replace({"NaT": "", "nan": "", "None": ""})
    parsed = pd.Series(pd.NaT, index=series.index, dtype="datetime64[ns]")
    iso = text.str.match(ISO_DATE)
    serial = text.str.match(EXCEL_SERIAL)
    other = (text != "") & ~iso & ~serial
    if iso.any():
        parsed[iso] = pd.to_datetime(text[iso].str[:10], errors="coerce", format="%Y-%m-%d")
    if serial.any():
        parsed[serial] = pd.to_datetime("1899-12-30") + pd.to_timedelta(pd.to_numeric(text[serial]), unit="D")
    if other.any():
        parsed[other] = pd.to_datetime(text[other], errors="coerce", dayfirst=True, format="mixed")
    out = parsed.dt.strftime("%Y-%m-%d")
    return out.where(parsed.notna(), text.where(text != "", ""))


def read_requirements(frame):
    frame = pick_columns(frame.dropna(how="all").copy(), REQUIREMENT_HEADERS)
    missing = [c for c in REQUIRED_REQUIREMENT_COLUMNS if c not in frame.columns]
    if missing:
        raise ValueError("The file is missing required columns: "
                         + ", ".join(REQUIREMENT_HEADERS[c][0] for c in missing))
    frame = frame.loc[:, ~frame.columns.duplicated()]
    for column in REQUIREMENT_COLUMNS:
        if column not in frame.columns:
            frame[column] = "0" if column in ("net_value", "quantity", "stock") else ""
    for column in ("customer_name", "material", "short_text", "mrp_element_data", "mrp_element", "mrp_controller"):
        frame[column] = frame[column].fillna("").astype(str).str.strip()
    frame = frame[frame["material"] != ""].copy()
    for column in ("net_value", "quantity", "stock"):
        frame[column] = clean_quantity(frame[column], absolute=True)
    for column in ("mrp_date", "req_av_date", "req_delivery_date"):
        frame[column] = clean_date(frame[column])
    return frame


def requirement_rows(frame):
    return [tuple(r) for r in frame[list(REQUIREMENT_COLUMNS)].itertuples(index=False, name=None)]


def requirement_texts(frame):
    return dict(zip(frame["material"], frame["short_text"]))


def read_stock(frame):
    frame = pick_columns(frame.dropna(how="all").copy(), STOCK_HEADERS)
    missing = [c for c in REQUIRED_STOCK_COLUMNS if c not in frame.columns]
    if missing:
        raise ValueError("The file is missing required columns: " + ", ".join(STOCK_HEADERS[c][0] for c in missing))
    frame = frame.loc[:, ~frame.columns.duplicated()]
    for column in STOCK_COLUMNS:
        if column not in frame.columns:
            frame[column] = ""
    for column in QUANTITY_COLUMNS:
        frame[column] = clean_quantity(frame[column])
    for column in STOCK_COLUMNS:
        if column not in QUANTITY_COLUMNS:
            frame[column] = frame[column].fillna("").astype(str).str.strip()
    if (frame["quant_no"] == "").all():
        frame["quant_no"] = [f"Q{i + 1:07d}" for i in range(len(frame))]
    frame = frame[frame["material"] != ""].drop_duplicates(subset="quant_no", keep="last")
    return [tuple(r) for r in frame[list(STOCK_COLUMNS)].itertuples(index=False, name=None)]
