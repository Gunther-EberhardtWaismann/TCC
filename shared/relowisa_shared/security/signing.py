import base64
import hashlib
import hmac
import json
import os
import secrets
import time

PRINCIPAL_HEADER = "X-Relowisa-Principal"
SIGNATURE_HEADER = "X-Relowisa-Signature"
CALLER_HEADER = "X-Relowisa-Caller"
TIMESTAMP_HEADER = "X-Relowisa-Timestamp"
REQUEST_ID_HEADER = "X-Relowisa-Request"
INTERNAL_PREFIX = "X-Relowisa-"
MAX_SKEW = 300


class SecretSource:

    def __init__(self, variable="RELOWISA_INTERNAL_SECRET"):
        self.variable = variable
        self._fallback = secrets.token_hex(32)

    def value(self):
        configured = os.environ.get(self.variable, "").strip()
        return (configured or self._fallback).encode("utf-8")


SECRET = SecretSource()


def require_internal_secret(variable="RELOWISA_INTERNAL_SECRET"):
    if not os.environ.get(variable, "").strip():
        raise RuntimeError("%s is missing: the services cannot trust each other without it (the same value in every "
                           "service)." % variable)


def encode_payload(data):
    raw = json.dumps(data, separators=(",", ":"), sort_keys=True, ensure_ascii=False).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii")


def decode_payload(text):
    padded = text + "=" * (-len(text) % 4)
    return json.loads(base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8"))


def signature(parts, secret=None):
    key = secret if secret is not None else SECRET.value()
    message = "\n".join(str(p) for p in parts).encode("utf-8")
    return hmac.new(key, message, hashlib.sha256).hexdigest()


def sign_headers(method, path, payload_text, caller, now=None):
    stamp = str(int(now if now is not None else time.time()))
    return {
        PRINCIPAL_HEADER: payload_text,
        CALLER_HEADER: caller,
        TIMESTAMP_HEADER: stamp,
        SIGNATURE_HEADER: signature((method.upper(), path, payload_text, caller, stamp)),
    }


def verify_headers(method, path, headers, now=None):
    payload_text = headers.get(PRINCIPAL_HEADER) or ""
    caller = headers.get(CALLER_HEADER) or ""
    stamp = headers.get(TIMESTAMP_HEADER) or ""
    given = headers.get(SIGNATURE_HEADER) or ""
    if not (caller and stamp and given):
        return None
    try:
        age = abs((now if now is not None else time.time()) - int(stamp))
    except ValueError:
        return None
    if age > MAX_SKEW:
        return None
    expected = signature((method.upper(), path, payload_text, caller, stamp))
    if not hmac.compare_digest(expected, given):
        return None
    return caller, payload_text
