import json
import re
import unicodedata

import pandas as pd

from ..domain import sap_tables

PKHD_COLUMNS = frozenset({"PKNUM", "MATNR", "PRVBE"})


def detect_table(columns):
    names = {str(c).strip().upper() for c in columns}
    for table, needed in sap_tables.DETECT:
        if needed <= names:
            return table
    if "MATNR" in names and names & set(sap_tables.MARA_TEXT_ALIASES):
        return "MAKT"
    return None


def unknown_table_message(columns):
    names = {str(c).strip().upper() for c in columns}
    if PKHD_COLUMNS <= names:
        return "This sheet is the table PKHD. Use the card of PKHD."
    return "Not recognised as one of CRHD, MAPL, PLKO, PLAS, PLPO, PLMZ, STPO, MAST, MAKT, T001L or PVBE."


def clean(series, kind):
    series = series.where(series.notna(), "").astype(str).str.strip()
    if kind == "d":
        return series.str[:10].where(~series.str.startswith("0000"), "")
    if kind == "n":
        return pd.to_numeric(series.str.replace(",", ".", regex=False), errors="coerce").fillna(0.0)
    return series


def plain(name):
    text = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode().upper()
    return " ".join(re.sub(r"[^A-Z0-9]+", " ", text).split())


def language_rank(code):
    code = str(code or "").strip().upper()
    for rank, names in enumerate(sap_tables.MAKT_LANGUAGES):
        if code in names:
            return rank
    return 9


def renamed(table, frame):
    if table == "MAKT" and "MAKTX" not in frame.columns:
        alias = next((a for a in sap_tables.MARA_TEXT_ALIASES if a in frame.columns), None)
        if alias:
            frame = frame.rename(columns={alias: "MAKTX"})
    if table == "PVBE" and "PVBET" not in frame.columns:
        wanted = {plain(a) for a in sap_tables.PVBE_TEXT_ALIASES}
        alias = next((c for c in frame.columns if plain(c) in wanted or plain(c).startswith("DENOMINACAO")), None)
        if alias:
            frame = frame.rename(columns={alias: "PVBET"})
    return frame


def finished(table, out, frame):
    if table == "MAKT":
        out["description"] = out["description"].str.replace(r"\s+", " ", regex=True).str.strip()
        out["_rank"] = frame["SPRAS"].map(language_rank) if "SPRAS" in frame.columns else 0
        out = out[(out["material"] != "") & (out["description"] != "")]
        out = out.sort_values("_rank", kind="stable").drop_duplicates("material", keep="first")
        out["portuguese"] = out["_rank"] == 0
        return out.drop(columns="_rank")
    if table == "T001L":
        return out[out["storage_location"] != ""]
    if table == "PVBE":
        out["description"] = out["description"].str.replace(r"\s+", " ", regex=True).str.strip()
        return out[out["supply_area"] != ""]
    if table == "MAST":
        return out[(out["material"] != "") & (out["bom_no"] != "")]
    return out


def prepare(table, frame):
    table = sap_tables.canonical(table)
    columns = sap_tables.TABLES[table][1]
    frame = frame.copy()
    frame.columns = [str(c).strip().upper() for c in frame.columns]
    frame = renamed(table, frame)
    missing = [sap for _c, sap, _k in columns if sap not in frame.columns and sap in sap_tables.KEY_COLUMNS]
    if missing:
        raise ValueError(f"{table}: required columns are missing: {', '.join(missing)}")
    out = pd.DataFrame(index=frame.index)
    for column, sap, kind in columns:
        out[column] = clean(frame[sap], kind) if sap in frame.columns else (0.0 if kind == "n" else "")
    if "deletion_flag" in out:
        out["deletion_flag"] = out["deletion_flag"].where(out["deletion_flag"] == "X", "")
    return finished(table, out, frame)


def work_center_details(frame):
    raw = frame.copy()
    raw.columns = [str(c).strip().upper() for c in raw.columns]
    ids = clean(raw["OBJID"], "s")
    rows = []
    for obj_id, record in zip(ids, raw.to_dict("records")):
        values = sap_tables.without_user_fields({k: ("" if pd.isna(v) else str(v)) for k, v in record.items()
                                                 if not pd.isna(v) and str(v).strip() not in ("", "0")})
        rows.append((obj_id, json.dumps(values, ensure_ascii=False)))
    return rows
