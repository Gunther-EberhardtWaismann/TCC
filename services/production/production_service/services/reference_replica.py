import sys
import threading
import time

from relowisa_shared.http.client import ServiceUnavailable
from relowisa_shared.timekeeping import clock

from ..repositories import reference_repository

SOURCE = "planning"
SKIPPED = ("/health", "/static/", "/favicon.ico")


class ReferenceReplica:

    def __init__(self, database, source, ttl=5.0):
        self.database = database
        self.source = source
        self.ttl = ttl
        self._lock = threading.Lock()
        self._checked = None

    def refresh(self, force=False):
        if not self._lock.acquire(blocking=False):
            return False
        try:
            now = time.monotonic()
            if not force and self._checked is not None and now - self._checked < self.ttl:
                return False
            self._checked = now
            return self.pull()
        finally:
            self._lock.release()

    def pull(self):
        try:
            remote = self.source.version()
            with self.database.reading() as conn:
                local = reference_repository.version(conn, SOURCE)
            if remote and remote == local:
                return False
            data = self.source.data()
        except (ServiceUnavailable, OSError, ValueError) as exc:
            print(f"Reference data of planning not refreshed: {exc}", file=sys.stderr)
            return False
        year = reference_repository.demand_year(data.get("demand"), clock.today().year)
        demand = (year, reference_repository.demand_rows(data.get("demand"), year))
        with self.database.writing() as conn:
            reference_repository.replace(conn, SOURCE, str(data.get("version") or remote), data.get("machines") or [],
                                         data.get("materials") or [], clock.stamp(), demand, data.get("cycle_times"))
        return True

    def before_request(self, path):
        if path.startswith(SKIPPED):
            return
        self.refresh()
