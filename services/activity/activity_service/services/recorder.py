import re
from datetime import datetime, timedelta

from relowisa_shared import privacy, retention
from relowisa_shared.events import LEVELS
from relowisa_shared.timekeeping import clock

from ..repositories import audit_repository, log_repository

DOWNLOADS = re.compile(r"/(database|export|.*\.xlsx$|.*/export.*)", re.I)
LOG_SKIP = ("/static/", "/favicon.ico", "/health", "/admin/terminal/feed", "/assistant/poll", "/bom/import/status",
            "/bom/api/status")
WRITES = ("POST", "PUT", "DELETE", "PATCH")
MAX_MESSAGE = 8000


def plant_time(epoch, zone_name, micro=False):
    moment = datetime.fromtimestamp(float(epoch), tz=clock.zone(zone_name)).replace(tzinfo=None)
    return moment.strftime("%Y-%m-%d %H:%M:%S.%f")[:23] if micro else moment.strftime("%Y-%m-%d %H:%M:%S")


def request_level(status):
    return "ERROR" if status >= 500 else ("WARNING" if status >= 400 else "INFO")


class ActivityRecorder:

    def __init__(self, database, policies):
        self.database = database
        self.policies = policies
        self.audit_gate = retention.DailyGate()
        self.log_gate = retention.DailyGate()

    def zone(self):
        return self.policies.current().plant_zone(None, clock.DEFAULT_ZONE)

    def record(self, events):
        zone = self.zone()
        lines = []
        with self.database.writing() as conn:
            for event in events:
                if event.get("kind") == "request":
                    self.audit(conn, event, zone)
                    line = self.request_line(event, zone)
                else:
                    line = self.log_line(event, zone)
                if line is not None:
                    lines.append(line)
            log_repository.add_lines(conn, lines)
            today = clock.now(zone).strftime("%Y-%m-%d")
            if self.audit_gate.open_for(today):
                self.purge_audit(conn, zone)
            if self.log_gate.open_for(today):
                self.purge_log(conn, zone)
        return len(events)

    @staticmethod
    def audit(conn, event, zone):
        stamp = plant_time(event.get("epoch") or 0, zone)
        method, status = event.get("method") or "GET", int(event.get("status") or 0)
        path = privacy.scrub(event.get("path") or "/")
        writing = method in WRITES
        denied = status in (401, 403)
        download = method == "GET" and status == 200 and bool(DOWNLOADS.search(path))
        if writing or denied or download:
            audit_repository.add_entry(conn, stamp, method, path, status)

    @staticmethod
    def request_line(event, zone):
        path = privacy.scrub(event.get("path") or "/")
        if path.startswith(LOG_SKIP):
            return None
        status, ms, method = int(event.get("status") or 0), int(event.get("ms") or 0), event.get("method") or "GET"
        return (plant_time(event.get("epoch") or 0, zone, micro=True), request_level(status), "request",
                event.get("computer") or "", method, path[:300], status, ms, f"{method} {path} {status} {ms} ms")

    @staticmethod
    def log_line(event, zone):
        level = event.get("level") if event.get("level") in LEVELS else "INFO"
        at = plant_time(event["epoch"], zone, micro=True) if event.get("epoch") else str(event.get("at") or "")[:23]
        path = privacy.scrub(event.get("path")) if event.get("path") else event.get("path")
        return (at, level, str(event.get("source") or "output"), event.get("computer") or "", event.get("method"),
                path, event.get("status"), event.get("ms"), privacy.scrub(str(event.get("message") or ""))[:MAX_MESSAGE])

    def purge_audit(self, conn, zone):
        policy = self.policies.current()
        limit = (clock.now(zone) - timedelta(days=30 * retention.audit_months(policy))).strftime("%Y-%m-%d %H:%M:%S")
        return audit_repository.purge_before(conn, limit)

    def purge_log(self, conn, zone):
        days = retention.log_days(self.policies.current())
        limit = (clock.now(zone) - timedelta(days=days)).strftime("%Y-%m-%d")
        return log_repository.purge_before(conn, limit)

    def purge_now(self):
        zone = self.zone()
        with self.database.writing() as conn:
            rows = self.purge_audit(conn, zone)
            self.purge_log(conn, zone)
        return rows
