import sqlite3

from . import config
from .change_tracking import ChangeTracker, MemoCache
from .connection import Connection, EnsuredStatements
from .pool import ConnectionPool


class Engine:

    def __init__(self, pool_size=None):
        self.pool = ConnectionPool(pool_size)
        self.ensured = EnsuredStatements()
        self.tracker = ChangeTracker(self.connect)
        self.memos = MemoCache(self.tracker)

    def connect(self, path=None):
        if not config.enabled():
            raise sqlite3.OperationalError(config.MISSING)
        return Connection(self, config.database_for(path), path)

    def connect_readonly(self, path=None):
        conn = self.connect(path)
        conn.run_raw("START TRANSACTION READ ONLY", ())
        return conn


ENGINE = Engine()
