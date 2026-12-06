from dataclasses import dataclass

import pandas as pd

from .columns import column_index, days, numbers, texts

NEEDED = (("mae", ("mae", "maquina", "machine")),
          ("day", ("data", "date", "dia", "postingdate", "budatmkpf")),
          ("pn", ("partnumber", "pn", "material", "matnr")),
          ("qty", ("qtdmseg", "mseg", "quantidade", "qty", "menge")))


@dataclass
class ConfirmationSheet:
    frame: pd.DataFrame
    raw: bool


def read_confirmations(df):
    cols = column_index(df)
    pick = {name: next((cols[a] for a in aliases if a in cols), None) for name, aliases in NEEDED}
    raw = pick["mae"] is None and "matnr" in cols and "menge" in cols
    missing = [k for k, v in pick.items() if v is None and not (raw and k == "mae")]
    if missing:
        raise ValueError("The sheet needs the columns MAE, data, partnumber and qtd_mseg, or the SAP table MSEG with "
                         "MATNR, MENGE and BUDAT_MKPF (missing: " + ", ".join(missing) + ").")
    if raw:
        mae = pd.Series([""] * len(df), index=df.index)
    else:
        mae = texts(df[pick["mae"]]).str.replace(r"\.0$", "", regex=True)
    out = pd.DataFrame({"mae": mae, "day": days(df[pick["day"]]),
                        "pn": texts(df[pick["pn"]]).str.upper(), "qty": numbers(df[pick["qty"]]).fillna(0),
                        "pdcl": texts(df[cols["pdcl"]]) if "pdcl" in cols else "",
                        "process": texts(df[cols["processo"]]) if "processo" in cols else ""})
    out = out[(out["pn"] != "") & out["day"].notna() & (raw | (out["mae"] != ""))]
    return ConfirmationSheet(frame=out, raw=raw)
