import re
import unicodedata

import pandas as pd


def norm(name):
    plain = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", plain.lower())


def number(series):
    return pd.to_numeric(series.astype(str).str.replace(",", ".", regex=False), errors="coerce")


def text(series):
    return series.where(series.notna(), "").astype(str).str.strip().replace({"nan": "", "<NA>": "", "None": ""})


def day(series):
    values = pd.to_datetime(series, errors="coerce", dayfirst=False)
    if values.isna().mean() > 0.5:
        values = pd.to_datetime(series, errors="coerce", dayfirst=True)
    return values.dt.strftime("%Y-%m-%d")


def picked(frame):
    return {norm(c): c for c in frame.columns}


def code(series):
    return text(series).str.replace(r"\.0$", "", regex=True)
