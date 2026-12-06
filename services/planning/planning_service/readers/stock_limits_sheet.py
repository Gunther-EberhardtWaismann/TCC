import pandas as pd

from .sheet_columns import number, picked, text

MATERIAL_NAMES = ("materialnumber", "material", "matnr", "item")
MIN_NAMES = ("minimo", "min", "minimum", "minqty")
MAX_NAMES = ("maximo", "max", "maximum", "maxqty")
SAFETY_NAMES = ("estoquedeseguranca", "estqseguranca", "safety", "safetystock", "eisbe")


def first(cols, names):
    return next((cols[k] for k in names if k in cols), None)


def read_limits(frame):
    cols = picked(frame)
    material = first(cols, MATERIAL_NAMES)
    if material is None:
        raise ValueError("The sheet needs a column Material Number (or Material).")
    low, high, safety = first(cols, MIN_NAMES), first(cols, MAX_NAMES), first(cols, SAFETY_NAMES)
    if not (low or high or safety):
        raise ValueError("The sheet needs the columns Mínimo and Máximo (or the safety stock).")
    out = pd.DataFrame({"material": text(frame[material]).str.upper(),
                        "min_qty": number(frame[low]) if low else None, "max_qty": number(frame[high]) if high else None,
                        "safety_qty": number(frame[safety]) if safety else None})
    out = out[out["material"] != ""]
    return out.drop_duplicates("material", keep="last")


def limit_rows(frame):
    data = frame.astype(object).where(frame.notna(), None)
    return list(data[["material", "min_qty", "max_qty", "safety_qty"]].itertuples(index=False, name=None))
