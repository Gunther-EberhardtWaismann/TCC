import hashlib
import os

try:
    import certifi
except ImportError:
    certifi = None

COLLATION = "utf8mb4_0900_as_cs"
NOCASE = "utf8mb4_0900_ai_ci"
SQL_MODE = "ANSI_QUOTES,PIPES_AS_CONCAT,NO_BACKSLASH_ESCAPES,NO_ENGINE_SUBSTITUTION"
KEY_BYTES = 3072
MISSING = ("RELOWISA keeps its data only in the MySQL server: set MYSQL_HOST, MYSQL_DATABASE, MYSQL_USER and "
           "MYSQL_PASSWORD (on cloud provider: the application settings of the service).")
CA_BUNDLES = ("/etc/ssl/certs/ca-certificates.crt", "/etc/pki/tls/certs/ca-bundle.crt", "/etc/ssl/cert.pem")
TLS_OFF = ("The connection to the MySQL server is not encrypted (TLS), so RELOWISA did not use it. Keep MYSQL_SSL "
           "unset (or 1) and keep require_secure_transport ON on the MySQL server.")


def enabled():
    return bool(os.environ.get("MYSQL_HOST", "").strip())


def on_azure():
    return bool(os.environ.get("WEBSITE_SITE_NAME") or os.environ.get("CONTAINER_APP_NAME"))


def tls_wanted():
    return on_azure() or os.environ.get("MYSQL_SSL", "1") != "0"


def per_file_databases():
    return os.environ.get("MYSQL_DATABASE_PER_FILE") == "1"


def require_mysql():
    if not enabled():
        raise RuntimeError(MISSING)
    if on_azure():
        missing = [n for n in ("MYSQL_DATABASE", "MYSQL_USER", "MYSQL_PASSWORD") if not os.environ.get(n, "").strip()]
        if missing:
            raise RuntimeError("RELOWISA keeps its data only in the MySQL server: missing " + ", ".join(missing)
                               + " (the application settings of the service).")


def system_ca():
    for path in CA_BUNDLES:
        if os.path.exists(path):
            return path
    return certifi.where() if certifi is not None else None


def settings(database=None):
    ssl = tls_wanted()
    out = {
        "host": os.environ.get("MYSQL_HOST", "").strip(),
        "port": int(os.environ.get("MYSQL_PORT", "3306") or 3306),
        "user": os.environ.get("MYSQL_USER", "").strip(),
        "password": os.environ.get("MYSQL_PASSWORD", ""),
        "database": database or os.environ.get("MYSQL_DATABASE", "relowisa").strip(),
        "charset": "utf8mb4",
        "connect_timeout": 15,
        "autocommit": False,
        "client_flag": 2,
    }
    if ssl:
        ca = os.environ.get("MYSQL_SSL_CA", "").strip() or system_ca()
        if ca:
            out["ssl_ca"] = ca
        out["ssl_verify_cert"] = True
        out["ssl_verify_identity"] = True
    return out


def server_settings():
    out = settings()
    out.pop("database")
    return out


def strip_uri(path):
    if path.startswith("file:"):
        path = path[5:].split("?", 1)[0]
    return path


def database_for(path):
    base = os.environ.get("MYSQL_DATABASE", "relowisa").strip()
    if not path or not per_file_databases():
        return base
    path = strip_uri(str(path))
    return base + "_" + hashlib.sha1(os.path.abspath(path).encode(), usedforsecurity=False).hexdigest()[:10]


def describe():
    s = settings()
    return "MySQL %s/%s" % (s["host"], s["database"])
