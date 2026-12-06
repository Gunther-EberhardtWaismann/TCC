import os

from relowisa_shared import db
from relowisa_shared.events import ActivityReporter, OutputCapture
from relowisa_shared.http import REGISTRY, ServiceClient
from relowisa_shared.security import remote_policy_source
from relowisa_shared.security.access.remote_maps import RemoteFamilyMaps, RemoteMachineCodes
from relowisa_shared.service import ServiceRuntime, ServiceSettings, build_app
from relowisa_shared.web.views import Views

from . import schema
from .api.audit_routes import AuditRoutes
from .api.internal_routes import InternalRoutes
from .api.terminal_routes import TerminalRoutes
from .services.audit_service import AuditService
from .services.recorder import ActivityRecorder
from .services.terminal_service import TerminalService

VIEWS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "views")
CALLER = "activity"


def local_capture(recorder):
    reporter = ActivityReporter(recorder.record)
    return reporter, OutputCapture(reporter, CALLER)


def create_app(settings=None, registry=REGISTRY, with_capture=False):
    settings = settings or ServiceSettings.from_environment(CALLER)
    database = settings.database()
    with database.writing() as conn:
        schema.ensure(conn)
    identity = ServiceClient("identity", CALLER, registry)
    planning = ServiceClient("planning", CALLER, registry)
    production = ServiceClient("production", CALLER, registry)
    policies = remote_policy_source(identity)
    views = Views([VIEWS_DIR])
    runtime = ServiceRuntime(CALLER, views, policies, scope_loader=RemoteFamilyMaps(planning, production),
                             machine_codes=RemoteMachineCodes(planning))
    recorder = ActivityRecorder(database, policies)
    audit = AuditService(database, policies, recorder)
    terminal = TerminalService(database, policies)
    if with_capture:
        reporter, capture = local_capture(recorder)
        reporter.start()
        capture.install(db.describe)
    routes = (AuditRoutes(audit, views).register, TerminalRoutes(terminal, views).register,
              InternalRoutes(recorder, audit).register)
    return build_app(runtime, routes, database=database)
