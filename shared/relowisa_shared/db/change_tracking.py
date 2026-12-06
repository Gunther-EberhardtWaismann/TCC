import re
import sqlite3
import threading
import time

from . import config

WRITE_TARGET = re.compile(r"""^\s*(?:INSERT\s+(?:IGNORE\s+)?(?:INTO\s+)?|REPLACE\s+(?:INTO\s+)?|UPDATE\s+(?:IGNORE\s+)?|
                              DELETE\s+FROM\s+|TRUNCATE\s+(?:TABLE\s+)?|DROP\s+TABLE\s+(?:IF\s+EXISTS\s+)?|ALTER\s+TABLE\s+|
                              CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?|RENAME\s+TABLE\s+)[`"\[]?(\w+)""", re.I | re.X)
INDEX_TARGET = re.compile(r"""^\s*(?:CREATE\s+(?:UNIQUE\s+)?INDEX|DROP\s+INDEX)\s+(?:IF\s+(?:NOT\s+)?EXISTS\s+)?[`"\[]?\w+[`"\]]?
                              \s+ON\s+[`"\[]?(\w+)""", re.I | re.X)
ACTIVITY_TABLES = frozenset({"app_log", "audit_log", "directory_codes_seen"})
DATA = "data"
DATA_WATCH = "*data*"
REFRESH_SECONDS = 2


def written_table(sql):
    m = WRITE_TARGET.match(sql or "") or INDEX_TARGET.match(sql or "")
    return m.group(1).lower() if m else None


class ChangeTracker:

    def __init__(self, connect):
        self._connect = connect
        self._lock = threading.Lock()
        self._commits = 0
        self._table_commits = {}
        self._watched = set()
        self._database = {"at": 0.0, "db": None, "value": None}
        self._tables = {"at": 0.0, "db": None, "value": {}}

    def changed(self, tables=()):
        with self._lock:
            self._commits += 1
            for table in tables:
                self._table_commits[table] = self._table_commits.get(table, 0) + 1
            if self._watched.intersection(tables) or "*" in tables or (
                    DATA_WATCH in self._watched and any(t not in ACTIVITY_TABLES for t in tables)):
                self._tables["at"] = 0.0

    def stamp(self, path=None, tables=None):
        if not config.enabled():
            return None
        now = time.time()
        key = config.database_for(path)
        if tables is not None:
            return self._tables_stamp(path, key, None if tables == DATA else [t.lower() for t in tables], now)
        with self._lock:
            fresh = now - self._database["at"] <= REFRESH_SECONDS and self._database["db"] == key
            value = self._database["value"]
        if not fresh:
            try:
                conn = self._connect(path)
                try:
                    row = conn.execute("SELECT MAX(update_time), SUM(table_rows) FROM information_schema.tables "
                                       "WHERE table_schema = DATABASE()").fetchone()
                finally:
                    conn.close()
            except sqlite3.Error:
                return None
            value = (str(row[0]), row[1])
            with self._lock:
                self._database.update(at=now, value=value, db=key)
        with self._lock:
            return (self._commits, value)

    def _read_table_times(self, path):
        conn = self._connect(path)
        try:
            try:
                conn.run_raw("SET SESSION information_schema_stats_expiry = 0", ())
            except Exception:
                pass
            rows = conn.run_raw("SELECT table_name, update_time FROM information_schema.tables "
                                "WHERE table_schema = DATABASE()", ())[1]
        finally:
            conn.close()
        return {str(n).lower(): str(t) for n, t in rows}

    def _tables_stamp(self, path, key, names, now):
        with self._lock:
            self._watched.update([DATA_WATCH] if names is None else names)
            fresh = now - self._tables["at"] <= REFRESH_SECONDS and self._tables["db"] == key
        if not fresh:
            try:
                times = self._read_table_times(path)
            except Exception:
                return None
            with self._lock:
                self._tables.update(at=now, db=key, value=times)
        with self._lock:
            external = self._tables["value"]
            if names is None:
                return (tuple(sorted((t, n) for t, n in self._table_commits.items() if t not in ACTIVITY_TABLES)),
                        tuple(sorted((t, v) for t, v in external.items() if t not in ACTIVITY_TABLES)))
            local = tuple(self._table_commits.get(t, 0) for t in names) + (self._table_commits.get("*", 0),)
            return (local, tuple(external.get(t) for t in names))


class MemoCache:

    def __init__(self, tracker):
        self._tracker = tracker
        self._lock = threading.Lock()
        self._values = {}

    def get(self, path, name, tables, compute, extra=None):
        stamp = self._tracker.stamp(path, tables=tables) if path else None
        if stamp is None:
            return compute()
        with self._lock:
            hit = self._values.get((path, name))
            if hit and hit[0] == stamp and (hit[1] is extra or hit[1] == extra):
                return hit[2]
        value = compute()
        with self._lock:
            self._values[(path, name)] = (stamp, extra, value)
        return value
