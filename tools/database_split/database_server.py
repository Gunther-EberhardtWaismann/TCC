import pymysql

from relowisa_shared.db import ENGINE, Connection, config, server


def quoted(name):
    return "`%s`" % name.replace("`", "``")


def table_of(database, table):
    return "%s.%s" % (quoted(database), quoted(table))


class DatabaseServer:

    def __init__(self, engine=ENGINE):
        self.engine = engine

    @staticmethod
    def host():
        return config.settings()["host"]

    @staticmethod
    def exists(name):
        return server.database_exists(name)

    @staticmethod
    def create(name):
        server.create_database(name)

    @staticmethod
    def drop(name):
        server.drop_database(name)

    @staticmethod
    def _connect():
        return pymysql.connect(**config.server_settings())

    def _rows(self, sql, params=None):
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                return cur.fetchall()
        finally:
            conn.close()

    def tables(self, database):
        return tuple(r[0] for r in self._rows("SELECT table_name FROM information_schema.tables WHERE table_schema = %s "
                                               "AND table_type = 'BASE TABLE' ORDER BY table_name", (database,)))

    def columns(self, database, table):
        return tuple(r[0] for r in self._rows("SELECT column_name FROM information_schema.columns WHERE table_schema = %s "
                                               "AND table_name = %s ORDER BY ordinal_position", (database, table)))

    def count(self, database, origin):
        where = " WHERE " + origin.where if origin.where else ""
        return int(self._rows("SELECT COUNT(*) FROM %s%s" % (table_of(database, origin.table), where))[0][0])

    def ensure(self, database, ensure):
        conn = Connection(self.engine, database)
        try:
            ensure(conn)
            conn.commit()
        finally:
            conn.close()

    def _copy(self, statements):
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SET FOREIGN_KEY_CHECKS = 0")
                copied = 0
                for statement in statements:
                    copied = cur.execute(statement)
                cur.execute("SET FOREIGN_KEY_CHECKS = 1")
            conn.commit()
            return copied
        except BaseException:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def _insert(head, source, target, table, origin, columns):
        names = ", ".join(quoted(c) for c in columns)
        where = " WHERE " + origin.where if origin.where else ""
        return "%s INTO %s (%s) SELECT %s FROM %s%s" % (head, table_of(target, table), names, names,
                                                        table_of(source, origin.table), where)

    def replace_rows(self, source, target, table, origin, columns):
        return self._copy(("DELETE FROM %s" % table_of(target, table),
                           self._insert("INSERT", source, target, table, origin, columns)))

    def add_missing_rows(self, source, target, table, origin, columns):
        return self._copy((self._insert("INSERT IGNORE", source, target, table, origin, columns),))
