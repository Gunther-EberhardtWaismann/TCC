import pymysql

from . import config


def _server_connection():
    return pymysql.connect(**config.server_settings())


def database_exists(name):
    conn = _server_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM information_schema.schemata WHERE schema_name = %s", (name,))
            return cur.fetchone() is not None
    finally:
        conn.close()


def create_database(name):
    conn = _server_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("CREATE DATABASE IF NOT EXISTS `%s` CHARACTER SET utf8mb4 COLLATE %s" % (name, config.COLLATION))
        conn.commit()
    finally:
        conn.close()


def drop_database(name):
    conn = _server_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DROP DATABASE IF EXISTS `%s`" % name)
    finally:
        conn.close()


def databases_like(prefix):
    conn = _server_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SHOW DATABASES LIKE %s", (prefix.replace("_", "\\_") + "\\_%",))
            return [name for (name,) in cur.fetchall()]
    finally:
        conn.close()


def tls_version(cur):
    cur.execute("SHOW SESSION STATUS LIKE 'Ssl_version'")
    row = cur.fetchone()
    return str(row[1] or "") if row else ""


def tls_status():
    conn = _server_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SHOW SESSION STATUS WHERE Variable_name IN ('Ssl_version', 'Ssl_cipher')")
            found = {str(name): str(value or "") for name, value in cur.fetchall()}
            cur.execute("SHOW GLOBAL VARIABLES WHERE Variable_name IN ('require_secure_transport', 'tls_version')")
            found.update({str(name): str(value or "") for name, value in cur.fetchall()})
    finally:
        conn.close()
    return {"version": found.get("Ssl_version", ""), "cipher": found.get("Ssl_cipher", ""),
            "required": found.get("require_secure_transport", "").upper() in ("ON", "1"),
            "offered": found.get("tls_version", ""), "wanted": config.tls_wanted(),
            "verified": bool(config.settings().get("ssl_verify_cert")), "azure": config.on_azure()}
