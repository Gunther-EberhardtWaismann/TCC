import functools
import importlib
import inspect
import re

from relowisa_shared.db import split_statements
from relowisa_shared.timekeeping import clock

CREATE_TABLE = re.compile(r"\s*CREATE\s+TABLE\s+IF\s+NOT\s+EXISTS\s+[\"`]?(\w+)", re.I)


class EmptyResult:
    rowcount = 0
    lastrowid = None

    @staticmethod
    def fetchone():
        return None

    @staticmethod
    def fetchall():
        return []

    def __iter__(self):
        return iter(())


class StatementRecorder:

    def __init__(self):
        self.statements = []

    def execute(self, sql, _params=()):
        self.statements.append(sql)
        return EmptyResult()

    def executemany(self, sql, _rows):
        self.statements.append(sql)
        return EmptyResult()

    def executescript(self, script):
        self.statements.extend(split_statements(script))
        return EmptyResult()

    def commit(self):
        return None

    def rollback(self):
        return None

    def tables(self):
        found = []
        for statement in self.statements:
            match = CREATE_TABLE.match(statement)
            if match and match.group(1) not in found:
                found.append(match.group(1))
        return found


def ensure_function(service):
    module = importlib.import_module("%s_service.schema" % service)
    if "year" in inspect.signature(module.ensure).parameters:
        return functools.partial(module.ensure, year=clock.today().year)
    return module.ensure


def declared_tables(service):
    recorder = StatementRecorder()
    ensure_function(service)(recorder)
    return tuple(recorder.tables())
