import traceback
from types import MappingProxyType

from relowisa_shared.http.client import ServiceUnavailable

EMPTY = MappingProxyType({"last": {}, "last_ok": {}, "counts": {}, "recent": [], "months": []})


class ProductionImports:

    def __init__(self, client):
        self.client = client

    def summary(self):
        try:
            return dict(EMPTY, **(self.client.get_json("/internal/imports/summary") or {}))
        except (ServiceUnavailable, ValueError):
            traceback.print_exc()
            return dict(EMPTY)
