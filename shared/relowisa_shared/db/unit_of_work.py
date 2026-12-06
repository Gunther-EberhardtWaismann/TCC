import sqlite3
from contextlib import contextmanager

from . import config
from .engine import ENGINE
from .maintenance import database_size
from .rows import Row


class Database:

    def __init__(self, key, engine=None):
        self.key = key
        self.engine = engine or ENGINE

    def open(self, rows=True):
        conn = self.engine.connect(self.key)
        if rows:
            conn.row_factory = Row
        return conn

    @contextmanager
    def reading(self, rows=True):
        conn = self.open(rows)
        try:
            yield conn
        finally:
            conn.close()

    @contextmanager
    def writing(self, rows=True):
        conn = self.open(rows)
        try:
            yield conn
            conn.commit()
        except BaseException:
            conn.rollback()
            raise
        finally:
            conn.close()

    @contextmanager
    def readonly(self):
        conn = self.engine.connect_readonly(self.key)
        conn.row_factory = Row
        try:
            yield conn
        finally:
            try:
                conn.rollback()
            finally:
                conn.close()

    def stamp(self, tables=None):
        return self.engine.tracker.stamp(self.key, tables=tables)

    def memo(self, name, tables, compute, extra=None):
        return self.engine.memos.get(self.key, name, tables, compute, extra)

    def safe_read(self, compute, default=None):
        try:
            with self.reading() as conn:
                return compute(conn)
        except sqlite3.Error:
            return default

    def size(self):
        return database_size(self.engine, self.key)

    def describe(self):
        return "MySQL %s/%s" % (config.settings()["host"], config.database_for(self.key))
