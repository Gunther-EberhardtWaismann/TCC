SCHEMA = """
CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    at TEXT NOT NULL,
    method TEXT NOT NULL,
    path TEXT NOT NULL,
    status INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_audit_at ON audit_log(at);
CREATE TABLE IF NOT EXISTS app_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    at TEXT NOT NULL,
    level TEXT NOT NULL,
    source TEXT NOT NULL,
    computer TEXT,
    method TEXT,
    path TEXT,
    status INTEGER,
    ms INTEGER,
    message TEXT
);
CREATE INDEX IF NOT EXISTS idx_app_log_at ON app_log(at);
"""


def column_flags(conn, table):
    return {r[1]: bool(r[3]) for r in conn.execute(f"PRAGMA table_info({table})")}


def forget_people(conn):
    audit = column_flags(conn, "audit_log")
    if audit.get("user"):
        conn.execute("ALTER TABLE audit_log MODIFY COLUMN user LONGTEXT NULL")
    if "user" in audit:
        conn.execute("UPDATE audit_log SET user = NULL WHERE user IS NOT NULL")
    if "groups" in audit:
        conn.execute("UPDATE audit_log SET groups = NULL WHERE groups IS NOT NULL")
    conn.execute("DELETE FROM audit_log WHERE path LIKE '%@%'")
    if "user" in column_flags(conn, "app_log"):
        conn.execute("DROP INDEX IF EXISTS idx_app_log_user")
        conn.execute("UPDATE app_log SET user = NULL WHERE user IS NOT NULL")
    conn.execute("DELETE FROM app_log WHERE message LIKE '%@%' OR path LIKE '%@%'")
    conn.execute("DROP TABLE IF EXISTS access_seen")


def ensure(conn):
    conn.executescript(SCHEMA)
    forget_people(conn)
