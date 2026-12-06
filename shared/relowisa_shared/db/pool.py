import os
import queue
import threading
import time

import pymysql

from ..timekeeping.session_zone import SESSION_ZONE
from . import config, server

MAX_IDLE = 240
SESSION_STATEMENTS = ("SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED",
                      "SET NAMES utf8mb4 COLLATE " + config.COLLATION,
                      "SET SESSION group_concat_max_len = 1048576",
                      "SET SESSION information_schema_stats_expiry = 0")


def close_quietly(raw):
    try:
        raw.close()
    except Exception:
        return


class ConnectionPool:

    def __init__(self, size=None):
        self._size = size or int(os.environ.get("MYSQL_POOL_SIZE", "12"))
        self._lock = threading.Lock()
        self._queues = {}
        self._created = set()

    def _queue(self, database):
        with self._lock:
            return self._queues.setdefault(database, queue.LifoQueue())

    def open_raw(self, database):
        with self._lock:
            known = database in self._created
        if not known and config.per_file_databases():
            server.create_database(database)
        raw = pymysql.connect(**config.settings(database))
        zone = SESSION_ZONE.offset()
        with raw.cursor() as cur:
            if config.tls_wanted() and not server.tls_version(cur):
                close_quietly(raw)
                raise RuntimeError(config.TLS_OFF)
            cur.execute("SET SESSION sql_mode = '%s'" % config.SQL_MODE)
            cur.execute("SET SESSION time_zone = '%s'" % zone)
            for statement in SESSION_STATEMENTS:
                cur.execute(statement)
        raw.commit()
        raw.relowisa_zone = zone
        with self._lock:
            self._created.add(database)
        return raw

    def _zoned(self, raw):
        zone = SESSION_ZONE.offset()
        if getattr(raw, "relowisa_zone", None) != zone:
            with raw.cursor() as cur:
                cur.execute("SET SESSION time_zone = '%s'" % zone)
            raw.relowisa_zone = zone
        return raw

    def take(self, database):
        pool = self._queue(database)
        while True:
            try:
                raw, since = pool.get_nowait()
            except queue.Empty:
                return self.open_raw(database)
            try:
                if time.time() - since >= MAX_IDLE:
                    raw.ping(reconnect=False)
                return self._zoned(raw)
            except Exception:
                close_quietly(raw)

    def give_back(self, database, raw):
        try:
            raw.rollback()
        except Exception:
            close_quietly(raw)
            return
        pool = self._queue(database)
        if pool.qsize() >= self._size:
            close_quietly(raw)
        else:
            pool.put((raw, time.time()))

    def discard(self, database):
        with self._lock:
            pool = self._queues.pop(database, None)
            self._created.discard(database)
        while pool is not None and not pool.empty():
            close_quietly(pool.get_nowait()[0])

    def close_all(self):
        with self._lock:
            pools = list(self._queues.values())
            self._queues.clear()
        for pool in pools:
            while not pool.empty():
                close_quietly(pool.get_nowait()[0])
