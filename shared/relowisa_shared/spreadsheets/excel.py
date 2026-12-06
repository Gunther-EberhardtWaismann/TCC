import pandas as pd

EXCEL_EXTENSIONS = (".xlsx", ".xlsm")


def read_excel_fast(path_or_file):
    try:
        return pd.read_excel(path_or_file, dtype=str, engine="calamine")
    except ImportError:
        if hasattr(path_or_file, "seek"):
            path_or_file.seek(0)
        return pd.read_excel(path_or_file, dtype=str, engine="openpyxl")


def read_upload(upload):
    if not upload.filename.lower().endswith(EXCEL_EXTENSIONS):
        raise ValueError(f"{upload.filename}: only Excel files (.xlsx) are accepted.")
    return read_excel_fast(upload.file)
