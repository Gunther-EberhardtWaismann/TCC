import os
from urllib.parse import quote

CONTENT_SECURITY_POLICY = ("default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
                           "script-src 'self' 'unsafe-inline'; connect-src 'self'; frame-ancestors 'self'; "
                           "base-uri 'self'; form-action 'self'; object-src 'none'")

HEADERS = (
    ("X-Content-Type-Options", "nosniff"),
    ("X-Frame-Options", "SAMEORIGIN"),
    ("Referrer-Policy", "same-origin"),
    ("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()"),
    ("Cross-Origin-Opener-Policy", "same-origin"),
    ("Content-Security-Policy", CONTENT_SECURITY_POLICY),
)
HSTS = ("Strict-Transport-Security", "max-age=31536000; includeSubDomains")


def secure(headers, environ):
    names = {name.lower() for name, _ in HEADERS}
    out = [(k, v) for k, v in headers if k.lower() not in names]
    out.extend(HEADERS)
    if environ.get("HTTP_X_FORWARDED_PROTO", environ.get("wsgi.url_scheme", "http")) == "https":
        out.append(HSTS)
    return out


def on_azure():
    return bool(os.environ.get("WEBSITE_SITE_NAME") or os.environ.get("CONTAINER_APP_NAME"))


def forwarded_scheme(environ):
    return str(environ.get("HTTP_X_FORWARDED_PROTO") or "").split(",")[0].strip().lower()


def plain_http(environ):
    return on_azure() and forwarded_scheme(environ) == "http"


def https_location(environ):
    host = str(environ.get("HTTP_X_FORWARDED_HOST") or environ.get("HTTP_HOST") or environ.get("SERVER_NAME") or "")
    query = environ.get("QUERY_STRING", "")
    return ("https://" + host.split(",")[0].strip() + quote(environ.get("PATH_INFO", "") or "/")
            + ("?" + query if query else ""))
