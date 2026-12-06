import pandas as pd

from relowisa_shared.parameters import DEFAULTS

from .sheet_columns import code, day, number, picked, text

PKHD_TEXT = ("werks", "prvbe", "rgver", "pkste", "rksta", "lgnum", "lgtyp", "lgpla", "meins")
PKHD_NUMBERS = ("behaz", "behmg", "kwbzd", "anzlt", "kcsaf", "kccon", "pkrmg", "pkfmg", "alsmg", "pintvd", "knfzd",
                "kwtzd", "kitzd", "kdmbuf", "kspbuf")
PKHD_COLUMNS = ("pknum", "matnr") + PKHD_TEXT + PKHD_NUMBERS
PKPS_COLUMNS = ("pkkey", "pknum", "pkpos", "pkbst", "pkimg", "saedt", "saeuz", "aufnr", "spkkz", "pkbmg", "pkbsa")


def parse_pkhd(frame):
    cols = picked(frame)
    if "pkkey" in cols and "pkbst" in cols:
        raise ValueError("This sheet is the table PKPS, not PKHD. Use the card of PKPS.")
    missing = [c.upper() for c in ("pknum", "matnr", "behaz", "behmg") if c not in cols]
    if missing:
        raise ValueError("The sheet is not the table PKHD: missing the columns " + ", ".join(missing) + ".")
    out = pd.DataFrame({"pknum": code(frame[cols["pknum"]]), "matnr": text(frame[cols["matnr"]]).str.upper()})
    for name in PKHD_TEXT:
        out[name] = text(frame[cols[name]]) if name in cols else ""
    for name in PKHD_NUMBERS:
        out[name] = number(frame[cols[name]]).fillna(0) if name in cols else 0.0
    out = out[out["pknum"] != ""].drop_duplicates("pknum", keep="last")
    return out[list(PKHD_COLUMNS)].reset_index(drop=True)


def kanban_cycles(frame, categories=DEFAULTS["sap.kanban_categories"]):
    if frame["rksta"].str.strip().ne("").any():
        out = frame[frame["rksta"].str.upper().isin(list(categories))]
    else:
        out = frame[(frame["behaz"] > 0) | (frame["behmg"] > 0)]
    return out.reset_index(drop=True)


def optional(frame, cols, name, reader, default):
    return reader(frame[cols[name]]) if name in cols else default


def read_pkps(frame):
    cols = picked(frame)
    if "pkkey" not in cols and "pknum" in cols and "behaz" in cols:
        raise ValueError("This sheet is the table PKHD, not PKPS. Use the card of PKHD.")
    missing = [c.upper() for c in ("pknum", "pkpos", "pkbst") if c not in cols]
    if missing:
        raise ValueError("The sheet is not the table PKPS: missing the columns " + ", ".join(missing) + ".")
    pknum, pkpos = code(frame[cols["pknum"]]), code(frame[cols["pkpos"]])
    out = pd.DataFrame({
        "pkkey": code(frame[cols["pkkey"]]) if "pkkey" in cols else pknum + "-" + pkpos, "pknum": pknum,
        "pkpos": pkpos, "pkbst": code(frame[cols["pkbst"]]),
        "pkimg": optional(frame, cols, "pkimg", lambda s: number(s).fillna(0), 0.0),
        "saedt": optional(frame, cols, "saedt", day, None), "saeuz": optional(frame, cols, "saeuz", text, ""),
        "aufnr": optional(frame, cols, "aufnr", text, ""), "spkkz": optional(frame, cols, "spkkz", text, ""),
        "pkbmg": optional(frame, cols, "pkbmg", lambda s: number(s).fillna(0), 0.0),
        "pkbsa": optional(frame, cols, "pkbsa", code, "")})
    out = out[(out["pknum"] != "") & (out["pkbst"] != "")]
    return out.drop_duplicates("pkkey", keep="last").reset_index(drop=True)


def records(frame, columns):
    data = frame[list(columns)].astype(object).where(frame[list(columns)].notna(), None)
    return list(data.itertuples(index=False, name=None))
