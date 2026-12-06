import traceback

from relowisa_shared.caching import TtlCache
from relowisa_shared.http.client import ServiceUnavailable


class ProductionOee:

    def __init__(self, client, ttl=30):
        self.client = client
        self.cache = TtlCache(ttl, size=4)

    def fetch_stats(self):
        try:
            return self.client.get_json("/internal/oee/stats") or {}
        except (ServiceUnavailable, ValueError):
            traceback.print_exc()
            return {}

    def stats(self):
        return self.cache.get("stats", self.fetch_stats)

    def machine_stats(self, code):
        if not code:
            return None
        return self.stats().get(str(code))

    def daily_history(self, codes, until, limit=60):
        codes = [str(c) for c in codes if c]
        if not codes:
            return {}
        try:
            return self.client.get_json("/internal/oee/daily-history",
                                        params={"mae": codes, "until": until, "limit": limit}) or {}
        except (ServiceUnavailable, ValueError):
            traceback.print_exc()
            return {}

    def clear(self):
        self.cache.clear()
