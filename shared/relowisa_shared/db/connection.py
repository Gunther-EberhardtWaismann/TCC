import os
import re
import sqlite3
import threading

import pymysql

from . import catalog, config, recovery
from .change_tracking import written_table
from .errors import maybe_translate
from .pool import close_quietly
from .rows import Row, plain
from .sql_lexer import split_statements
from .sql_translator import translate

RETRY_CODES = (2006, 2013, 2014, 2055)
IF_NOT_EXISTS = re.compile(r"\s*CREATE\s+(UNIQUE\s+)?(TABLE|INDEX)\s+IF\s+NOT\s+EXISTS\b", re.I)
NO_DATA_DDL = re.compile(r"\s*(?:CREATE\s+(?:UNIQUE\s+)?(?:TABLE\s+IF\s+NOT\s+EXISTS|INDEX)\b|DROP\s+INDEX\b)", re.I)
SCHEMA_CHANGE = re.compile(r"\s*(DROP|ALTER)\b", re.I)
READ_HEADS = ("SELECT", "WITH", "SHOW", "SET ", "PRAGMA", "DESCRIBE", "EXPLAIN")
DDL_HEADS = ("CREATE", "ALTER", "DROP", "RENAME", "TRUNCAT")


def trace(sql, params, rows, description, rowcount):
    target = os.environ.get("MYSQL_TRACE")
    if not target:
        return
    count = len(rows) if description else rowcount
    with open(target, "a", encoding="utf-8") as fh:
        fh.write("%d\t%s\t%s\n" % (count, " ".join(sql.split())[:400], str(params)[:200]))


def parameter_value(value):
    if type(value).__module__ == "numpy" and hasattr(value, "item"):
        value = value.item()
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, float) and (value != value or value in (float("inf"), float("-inf"))):
        return None
    if isinstance(value, memoryview):
        return bytes(value)
    return value


def parameters(params):
    if params is None:
        return ()
    if isinstance(params, dict):
        raise sqlite3.ProgrammingError("named parameters are not supported with MySQL")
    return tuple(parameter_value(v) for v in params)


class EnsuredStatements:

    def __init__(self):
        self._lock = threading.Lock()
        self._keys = set()

    def known(self, database, sql):
        with self._lock:
            return (database, sql) in self._keys

    def remember(self, database, sql):
        with self._lock:
            self._keys.add((database, sql))

    def forget(self, database):
        with self._lock:
            self._keys = {k for k in self._keys if k[0] != database}


class Connection:

    def __init__(self, engine, database, path=None):
        self.database = database
        self.path = config.strip_uri(str(path)) if path else ""
        self.row_factory = None
        self.text_factory = str
        self.isolation_level = ""
        self.engine = engine
        self._raw = engine.pool.take(database)
        self._lock = threading.RLock()
        self.dirty = False
        self.written = set()
        self.total_changes = 0

    def cursor(self):
        return Cursor(self)

    def execute(self, sql, params=()):
        return Cursor(self).execute(sql, params)

    def executemany(self, sql, seq):
        return Cursor(self).executemany(sql, seq)

    def executescript(self, script):
        self.commit()
        cur = Cursor(self)
        for statement in split_statements(script):
            cur.execute(statement)
        self.commit()
        return cur

    def commit(self):
        with self._lock:
            if self._raw is not None and self.dirty:
                self._raw.commit()
                self.engine.tracker.changed(self.written)
            self.dirty = False
            self.written = set()

    def rollback(self):
        with self._lock:
            if self._raw is not None:
                self._raw.rollback()
            self.dirty = False
            self.written = set()

    def close(self):
        with self._lock:
            if self._raw is not None:
                self.engine.pool.give_back(self.database, self._raw)
                self._raw = None

    @property
    def in_transaction(self):
        return self.dirty

    def __enter__(self):
        return self

    def __exit__(self, kind, value, tb):
        if kind is None:
            self.commit()
        else:
            self.rollback()
        return False

    def __del__(self):
        try:
            self.close()
        except Exception:
            return

    def run_raw(self, sql, params, many=False):
        with self._lock:
            if self._raw is None:
                raise sqlite3.ProgrammingError("Cannot operate on a closed database.")
            for attempt in (1, 2):
                cur = self._raw.cursor()
                try:
                    if many:
                        cur.executemany(sql, params)
                    else:
                        cur.execute(sql, params if params else None)
                    rows = cur.fetchall() if cur.description else []
                    out = (cur.description, rows, cur.rowcount, cur.lastrowid)
                    trace(sql, params, rows, cur.description, cur.rowcount)
                    cur.close()
                    return out
                except pymysql.err.OperationalError as exc:
                    cur.close()
                    if attempt == 1 and not self.dirty and exc.args and exc.args[0] in RETRY_CODES:
                        close_quietly(self._raw)
                        self._raw = self.engine.pool.open_raw(self.database)
                        continue
                    raise
            raise sqlite3.OperationalError("unreachable")

    def register_write(self, text, count=-1):
        head = text.lstrip()[:8].upper()
        if head.startswith(READ_HEADS):
            return
        if head.startswith(DDL_HEADS):
            if not NO_DATA_DDL.match(text):
                self.written.add(written_table(text) or "*")
            self.dirty = False
            if self.written:
                self.engine.tracker.changed(self.written)
            self.written = set()
            return
        self.dirty = True
        if count != 0:
            self.written.add(written_table(text) or "*")

    def mark_written(self, tables):
        self.dirty = True
        self.written.update(tables)


class Cursor:
    arraysize = 1

    def __init__(self, conn):
        self.connection = conn
        self.description = None
        self.rowcount = -1
        self.lastrowid = None
        self.row_factory = None
        self._rows = []
        self._pos = 0

    def execute(self, sql, params=()):
        conn = self.connection
        params = parameters(params)
        local = catalog.answer_locally(conn, sql, params)
        if local is not None:
            self._load(*local)
            return self
        ensure = IF_NOT_EXISTS.match(sql) is not None
        if ensure and conn.engine.ensured.known(conn.database, sql):
            self._load(None, [], 0, None)
            return self
        statements = translate(sql, bool(params))
        for text in statements:
            self._exec_one(text, params if text is statements[-1] else (), sql)
        if ensure:
            conn.engine.ensured.remember(conn.database, sql)
        elif SCHEMA_CHANGE.match(sql):
            conn.engine.ensured.forget(conn.database)
        return self

    def executemany(self, sql, seq):
        seq = [parameters(p) for p in seq]
        if not seq:
            self.rowcount = 0
            return self
        statements = translate(sql, True)
        try:
            desc, rows, count, last = self.connection.run_raw(statements[-1], seq, many=True)
        except Exception as exc:
            raise maybe_translate(exc) from exc
        self.connection.register_write(statements[-1], count)
        self._load(desc, rows, count, last)
        return self

    def executescript(self, script):
        self.connection.executescript(script)
        return self

    def _exec_one(self, text, params, original):
        try:
            desc, rows, count, last = self.connection.run_raw(text, params)
        except Exception as exc:
            fixed = recovery.recover(self.connection, text, params, exc)
            if fixed is None:
                raise maybe_translate(exc) from exc
            desc, rows, count, last = fixed
        self.connection.register_write(text, count)
        self._load(desc, rows, count, last)

    def _load(self, desc, rows, count, last):
        if desc:
            names = tuple(d[0] for d in desc)
            self.description = tuple((n, None, None, None, None, None, None) for n in names)
        else:
            names = ()
            self.description = None
        factory = self.row_factory or self.connection.row_factory
        out = []
        for r in rows:
            values = tuple(plain(v) for v in r)
            if factory is None:
                out.append(values)
            elif factory is sqlite3.Row or factory is Row:
                out.append(Row(names, values))
            else:
                out.append(factory(self, values))
        self._rows = out
        self._pos = 0
        self.rowcount = count if not desc else -1
        if count and count > 0 and not desc:
            self.connection.total_changes += count
        self.lastrowid = last if last else self.lastrowid

    def fetchone(self):
        if self._pos >= len(self._rows):
            return None
        row = self._rows[self._pos]
        self._pos += 1
        return row

    def fetchmany(self, size=None):
        size = size or self.arraysize
        rows = self._rows[self._pos:self._pos + size]
        self._pos += len(rows)
        return rows

    def fetchall(self):
        rows = self._rows[self._pos:]
        self._pos = len(self._rows)
        return rows

    def __iter__(self):
        while True:
            row = self.fetchone()
            if row is None:
                return
            yield row

    def close(self):
        self._rows = []

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()
        return False
