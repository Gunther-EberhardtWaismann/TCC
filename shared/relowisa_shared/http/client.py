import json
from urllib.parse import urlencode

from ..security import signing
from .registry import REGISTRY


class ServiceUnavailable(RuntimeError):
    pass


class ServiceClient:

    def __init__(self, name, caller, registry=REGISTRY, timeout=30):
        self.name = name
        self.caller = caller
        self.registry = registry
        self.timeout = timeout

    def send(self, method, path, body=b"", headers=None, session=None, params=None):
        path_qs = path + ("?" + urlencode(params, doseq=True) if params else "")
        payload = signing.encode_payload(session.to_dict()) if session is not None else ""
        signed = signing.sign_headers(method, path_qs, payload, self.caller)
        all_headers = dict(headers or {})
        all_headers.update(signed)
        try:
            return self.registry.transport(self.name).send(method, path_qs, all_headers, body, self.timeout)
        except OSError as exc:
            raise ServiceUnavailable("%s: %s" % (self.name, exc)) from exc

    def json(self, method, path, data=None, session=None, params=None):
        body = b"" if data is None else json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
        headers = {"Accept": "application/json"}
        if data is not None:
            headers["Content-Type"] = "application/json; charset=utf-8"
        reply = self.send(method, path, body, headers, session, params)
        raw = reply.read()
        if reply.status >= 400:
            raise ServiceUnavailable("%s %s answered %d" % (self.name, path, reply.status))
        return json.loads(raw.decode("utf-8")) if raw else None

    def get_json(self, path, session=None, params=None):
        return self.json("GET", path, None, session, params)

    def post_json(self, path, data, session=None):
        return self.json("POST", path, data, session)
