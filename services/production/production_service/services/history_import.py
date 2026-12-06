from dataclasses import dataclass

from relowisa_shared.parameters import FIXED
from relowisa_shared.timekeeping import clock

from ..readers import history_file
from ..repositories import areas_repository, history_repository


@dataclass(frozen=True)
class HistoryImportResult:
    rows: int
    month: str
    message: str


class HistoryImport:

    def __init__(self, database, catalog, parameters=FIXED):
        self.database = database
        self.catalog = catalog
        self.parameters = parameters

    def load(self, path, file_name, zone_name):
        month = history_file.read_history_file(path, history_file.limits_of(self.parameters.current()))
        with self.database.writing() as conn:
            frame = history_file.with_processes(month.frame, areas_repository.by_machine_code(conn),
                                                self.catalog.links())
            rows = history_file.stored_rows(frame)
            history_repository.replace_month(conn, month.month, rows, file_name, int(frame["mae"].nunique()),
                                             clock.stamp(zone_name))
        return HistoryImportResult(rows=len(rows), month=month.month, message=month.describe())
