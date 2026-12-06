import sqlite3
import threading

from relowisa_shared.parameters import FIXED

from ..domain import oee_stats
from ..repositories import history_repository

SOURCE_TABLES = ("oee_history", "oee_sheets", "oee_rows", "oee_items", "ref_materials", "ref_machines", "areas",
                 "area_machines", "machine_processes", "ref_cycle_times")


class OeeStatistics:

    def __init__(self, database, collector, parameters=FIXED):
        self.database = database
        self.collector = collector
        self.parameters = parameters
        self._lock = threading.Lock()
        self._hit = None

    def all_stats(self, today):
        first, last = oee_stats.window(today, self.parameters.current()["oee.stats_months"])
        stamp = self.database.stamp(SOURCE_TABLES)
        with self._lock:
            hit = self._hit
        if hit is not None and stamp is not None and hit[0] == (first, last) and hit[1] == stamp:
            return hit[2]
        try:
            facts = self.collector.collect_now(first.isoformat(), last.isoformat())
        except sqlite3.Error:
            facts = []
        built = oee_stats.with_window(oee_stats.compile_stats(facts), first, last)
        with self._lock:
            self._hit = ((first, last), stamp, built)
        return built

    def daily_history(self, maes, until, limit):
        with self.database.reading() as conn:
            return {mae: history_repository.daily(conn, mae, until, limit) for mae in maes if mae}
