from dataclasses import dataclass

import pandas as pd

from ..domain import confirmation_matching
from ..repositories import confirmations_repository, history_repository, materials_repository
from . import leader_scope

COLUMNS = ("mae", "day", "pn", "qty", "pdcl", "process")


@dataclass(frozen=True)
class ConfirmationImportResult:
    saved: object
    raw: bool = False
    left_out: float = 0.0
    family_left_out: int = 0

    @property
    def rows(self):
        return len(self.saved)

    def describe(self):
        text = f"{self.saved['mae'].nunique()} machines, {self.saved['day'].min()} to {self.saved['day'].max()}"
        if self.raw:
            text += f"; MSEG: {int(self.left_out):,} pieces of materials no machine produces were left out"
        if self.family_left_out:
            text += f"; {self.family_left_out:,} rows of machines of other families were left out"
        return text


class ConfirmationImport:

    def __init__(self, database, collector):
        self.database = database
        self.collector = collector

    def resolve_machines(self, conn, frame):
        days = frame["day"]
        facts = self.collector.collect(conn, days.min(), days.max())
        by_day, overall, info = confirmation_matching.production_maps(facts, history_repository.part_totals(conn),
                                                                     history_repository.machine_lines(conn))
        grouped = frame.groupby(["day", "pn"], as_index=False)["qty"].sum()
        rows, left_out = confirmation_matching.assign_machines(grouped.itertuples(index=False, name=None), by_day,
                                                               overall, materials_repository.registered_machines(conn),
                                                               info)
        return pd.DataFrame(rows, columns=list(COLUMNS)), left_out

    def save(self, sheet, view):
        with self.database.writing() as conn:
            frame, left_out = sheet.frame, 0.0
            if sheet.raw:
                frame, left_out = self.resolve_machines(conn, frame)
            frame = frame.groupby(["mae", "day", "pn"], as_index=False).agg(
                qty=("qty", "sum"), pdcl=("pdcl", "first"), process=("process", "first"))
            mine = leader_scope.machine_codes(conn, view)
            family_left_out = 0
            if mine is not None:
                kept = frame[frame["mae"].astype(str).isin(mine)]
                family_left_out = len(frame) - len(kept)
                frame = kept
            rows = list(frame[list(COLUMNS)].itertuples(index=False, name=None))
            confirmations_repository.replace_days(conn, frame["day"].unique().tolist(), mine, rows)
        return ConfirmationImportResult(saved=frame, raw=sheet.raw, left_out=left_out, family_left_out=family_left_out)
