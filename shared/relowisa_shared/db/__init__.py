import sqlite3

from ..timekeeping.session_zone import SESSION_ZONE
from . import config, maintenance, server
from .change_tracking import ACTIVITY_TABLES, DATA, written_table
from .connection import Connection, Cursor
from .engine import ENGINE, Engine
from .rows import Row
from .sql_lexer import split_statements
from .sql_translator import translate
from .unit_of_work import Database

enabled = config.enabled
on_azure = config.on_azure
require_mysql = config.require_mysql
settings = config.settings
describe = config.describe
history_file_connect = getattr(sqlite3, "real_connect", sqlite3.connect)


def backend():
    return "mysql"


def connect(path=None, timeout=None, check_same_thread=True, uri=False, isolation_level="", **_ignored):
    return ENGINE.connect(path)


def connect_readonly(path=None):
    return ENGINE.connect_readonly(path)


def path_of(conn):
    if isinstance(conn, Connection):
        return conn.path
    try:
        for _seq, name, file in conn.execute("PRAGMA database_list"):
            if name == "main":
                return file or ""
    except Exception:
        return ""
    return ""


def change_stamp(path=None, tables=None):
    return ENGINE.tracker.stamp(path, tables=tables)


def memo(path, name, tables, compute, extra=None):
    return ENGINE.memos.get(path, name, tables, compute, extra)


def set_session_zone(name):
    SESSION_ZONE.set(name)


def database_size(path=None):
    return maintenance.database_size(ENGINE, path)


def database_exists(name):
    return server.database_exists(name)


def tls_status():
    return server.tls_status()


def database_exists_for(path):
    return maintenance.database_exists_for(path)


def drop_database_of(path):
    maintenance.drop_database_of(ENGINE, path)


def copy_database(source, path=None):
    return maintenance.copy_database(ENGINE, source, path)


def copy_tables(source, names, path=None):
    return maintenance.copy_tables(ENGINE, source, names, path)


def close_pools():
    maintenance.close_pools(ENGINE)


__all__ = ("ACTIVITY_TABLES", "Connection", "Cursor", "DATA", "Database", "ENGINE", "Engine", "Row", "backend",
           "change_stamp", "close_pools", "connect", "connect_readonly", "copy_database", "copy_tables",
           "database_exists", "database_exists_for", "database_size", "describe", "drop_database_of", "enabled",
           "history_file_connect", "memo", "on_azure", "path_of", "require_mysql", "set_session_zone", "settings",
           "split_statements", "tls_status", "translate", "written_table")
