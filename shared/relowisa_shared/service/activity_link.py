from .. import db
from ..events import ActivityReporter, OutputCapture
from ..http import ServiceClient


def remote_reporter(registry, caller):
    client = ServiceClient("activity", caller, registry)
    return ActivityReporter(lambda events: client.post_json("/internal/events", {"events": events}))


def start_capture(service, reporter):
    capture = OutputCapture(reporter, service)
    reporter.start()
    capture.install(db.describe)
    return capture
