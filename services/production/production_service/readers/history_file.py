import os
import re
import sqlite3
from dataclasses import dataclass, field
from urllib.parse import quote

import pandas as pd

from relowisa_shared import db
from relowisa_shared.parameters import DEFAULTS

from .columns import column_index, days, norm, numbers, texts

HISTORY_NEEDED = ("mae", "data", "hora")
EXTENSIONS = (".db", ".sqlite", ".sqlite3")
MAIN_TABLE = "oee_consolidado_unificado"
TABLE_NEEDED = ("mae", "data", "hora", "tipopn", "qtdpecaboa")
MEGABYTE = 1024 * 1024
SLOT = re.compile(r"^\s*\d{1,2}:\d{2}\s*-\s*\d{1,2}:\d{2}\s*$")
REASONS = ("r_programmed", "r_technical", "r_tool", "r_organizational")
MEASURES = ("good", "nc", "stop_min", "setup_min", "tech_min", "org_min")
COLUMNS = ("mae", "day", "shift", "slot", "pn", "good", "nc", "target", "oee", "stop_min", "setup_min", "tech_min",
           "org_min", "r_programmed", "r_technical", "r_tool", "r_organizational", "pdcl", "process", "source")


@dataclass
class HistoryMonth:
    frame: pd.DataFrame
    month: str
    tables: list = field(default_factory=list)
    repeated: int = 0
    junk: int = 0

    def describe(self):
        tables = "; ".join(f"{t} {n}" for t, n in self.tables)
        return (f"Month {self.month}: {self.frame['mae'].nunique()} machines, {len(self.frame)} rows ({tables}); "
                f"{self.repeated} repeated rows and {self.junk} rows without hour slot left out")


def read_history(df):
    cols = column_index(df)
    missing = [n for n in HISTORY_NEEDED if n not in cols]
    if missing:
        raise ValueError("The sheet needs the columns MAE, Data and Hora (found: "
                         + ", ".join(map(str, df.columns[:8])) + "…).")

    def col(*names):
        for n in names:
            if n in cols:
                return df[cols[n]]
        return pd.Series([None] * len(df), index=df.index)

    out = pd.DataFrame({
        "mae": texts(col("mae")).str.replace(r"\.0$", "", regex=True),
        "day": days(col("data")),
        "shift": texts(col("turno")),
        "slot": texts(col("hora")),
        "pn": texts(col("tipopn")).str.replace(r"\.0$", "", regex=True),
        "good": numbers(col("qtdpecaboa")).fillna(0),
        "nc": numbers(col("pcsnc")),
        "nc2": numbers(col("qtdpecanaoconforme")),
        "target": numbers(col("objpcsoee")),
        "oee": numbers(col("oeepercentual")),
        "stop_min": numbers(col("paradasprogramadasmin")).fillna(0),
        "setup_min": numbers(col("setup")).fillna(0),
        "tech_min": numbers(col("tecnicas")).fillna(0),
        "org_min": numbers(col("organiz")).fillna(0),
        "r_programmed": texts(col("paradasprogramadasjustificativa")),
        "r_technical": texts(col("desviostecnicosjustificativa")),
        "r_tool": texts(col("ferramentaquebradajustificativa")),
        "r_organizational": texts(col("desviosorganizacionaisjustificativa", "desviosoganizacionaisjustificativa")),
        "pdcl": texts(col("pdcl")),
        "process": texts(col("processo")),
        "source": texts(col("origemtabela")),
    })
    out["nc"] = out["nc"].fillna(out["nc2"]).fillna(0)
    out = out.drop(columns=["nc2"])
    return out[(out["mae"] != "") & out["day"].notna()]


def quoted(name):
    return '"' + str(name).replace('"', '""') + '"'


@dataclass(frozen=True)
class FileLimits:
    megabytes: int = DEFAULTS["oee.history_mb"]
    rows: int = DEFAULTS["oee.history_rows"]


DEFAULT_LIMITS = FileLimits()


def limits_of(values=DEFAULTS):
    return FileLimits(int(values["oee.history_mb"]), int(values["oee.history_rows"]))


def open_month_file(path, limits=DEFAULT_LIMITS):
    if os.path.getsize(path) > limits.megabytes * MEGABYTE:
        raise ValueError(f"The file is larger than {limits.megabytes} MB: load one month per file.")
    with open(path, "rb") as fh:
        if fh.read(16) != b"SQLite format 3\x00":
            raise ValueError("The file is not a SQLite database (.db).")
    src = db.history_file_connect("file:" + quote(os.path.abspath(path)) + "?mode=ro&immutable=1", uri=True)
    try:
        src.execute("PRAGMA trusted_schema = OFF")
        src.execute("PRAGMA query_only = ON")
        check = src.execute("PRAGMA quick_check").fetchone()[0]
    except sqlite3.DatabaseError as exc:
        src.close()
        raise ValueError(f"The file is not a readable SQLite database ({exc}).") from exc
    if check != "ok":
        src.close()
        raise ValueError(f"The SQLite file is damaged ({check}).")
    return src


def history_tables(src):
    found = []
    names = [r[0] for r in src.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'")]
    for name in names:
        columns = [r[1] for r in src.execute(f"PRAGMA table_info({quoted(name)})")]
        if all(n in {norm(c) for c in columns} for n in TABLE_NEEDED):
            found.append((name, columns))
    found.sort(key=lambda t: (t[0].lower() != MAIN_TABLE, t[0].lower()))
    return found


def table_frames(src, tables):
    frames, seen, used, repeated = [], set(), [], 0
    for table, columns in tables:
        keep = [c for c in columns if c.lower() != "id"]
        rows = src.execute(f"SELECT DISTINCT {', '.join(map(quoted, keep))} FROM {quoted(table)}").fetchall()
        repeated += src.execute(f"SELECT COUNT(*) FROM {quoted(table)}").fetchone()[0] - len(rows)
        df = pd.DataFrame(rows, columns=keep, dtype=object)
        df["Origem_Tabela"] = table
        frame = read_history(df)
        new = ~frame["mae"].isin(seen)
        seen |= set(frame["mae"])
        frame = frame[new]
        used.append((table, len(frame)))
        frames.append(frame)
    return frames, used, repeated


def without_junk(out):
    empty = ~out["slot"].astype(str).str.match(SLOT)
    carries = (out["pn"] != "") | (out[list(MEASURES)].fillna(0) != 0).any(axis=1)
    for col in REASONS:
        carries |= out[col] != ""
    junk = empty & ~carries
    return out[~junk].reset_index(drop=True), int(junk.sum())


def read_history_file(path, limits=DEFAULT_LIMITS):
    src = open_month_file(path, limits)
    try:
        tables = history_tables(src)
        if not tables:
            raise ValueError("The file has no table oee_consolidado_unificado "
                             "(columns MAE, Data, Hora, Tipo_PN, Qtd_Peca_Boa …).")
        total = sum(src.execute(f"SELECT COUNT(*) FROM {quoted(t)}").fetchone()[0] for t, _c in tables)
        if total > limits.rows:
            raise ValueError(f"The file has {total} rows; one month has far fewer: load one month per file.")
        frames, used, repeated = table_frames(src, tables)
    finally:
        src.close()
    out, junk = without_junk(pd.concat(frames, ignore_index=True))
    months = sorted(set(out["day"].str[:7]))
    if not months:
        raise ValueError("The file has no rows with machine and date.")
    if len(months) > 1:
        raise ValueError("The file has rows of more than one month (" + ", ".join(months) + "): load one .db per month.")
    counts = dict(out["source"].value_counts())
    return HistoryMonth(frame=out, month=months[0], tables=[(t, int(counts.get(t, 0))) for t, _n in used],
                        repeated=int(repeated), junk=junk)


def with_processes(frame, areas_by_code, links):
    frame = frame.copy()
    area = frame["mae"].map(lambda m: areas_by_code.get(m, ("", ""))[0])
    pdcl = frame["mae"].map(lambda m: areas_by_code.get(m, ("", ""))[1])
    frame["process"] = frame["process"].where(frame["process"] != "", area)
    frame["pdcl"] = frame["pdcl"].where(frame["pdcl"] != "", pdcl)
    if links:
        hit = frame["mae"].map(links)
        picked = hit.notna()
        frame.loc[picked, "process"] = hit[picked].map(lambda link: link[0])
        frame.loc[picked, "pdcl"] = hit[picked].map(lambda link: link[1])
    return frame


def stored_rows(frame):
    columns = list(COLUMNS)
    data = frame[columns].astype(object).where(frame[columns].notna(), None)
    return list(data.itertuples(index=False, name=None))
