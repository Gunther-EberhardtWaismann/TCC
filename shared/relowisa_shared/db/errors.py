import sqlite3
from types import MappingProxyType

import pymysql

MESSAGES = MappingProxyType({1062: "UNIQUE constraint failed: ", 1146: "no such table: ", 1054: "no such column: ",
            1060: "duplicate column name: "})


def translate_error(exc):
    code = exc.args[0] if exc.args else 0
    msg = exc.args[1] if len(exc.args) > 1 else str(exc)
    text = MESSAGES.get(code, "") + "%s (MySQL %s)" % (msg, code)
    if isinstance(exc, pymysql.err.IntegrityError):
        return sqlite3.IntegrityError(text)
    if isinstance(exc, (pymysql.err.ProgrammingError, pymysql.err.OperationalError, pymysql.err.InternalError)):
        return sqlite3.OperationalError(text)
    if isinstance(exc, pymysql.err.DataError):
        return sqlite3.DataError(text)
    return sqlite3.DatabaseError(text)


def maybe_translate(exc):
    if isinstance(exc, pymysql.err.MySQLError):
        return translate_error(exc)
    return exc
