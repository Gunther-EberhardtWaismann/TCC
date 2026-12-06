import os

from relowisa_shared.http import REGISTRY, ServiceClient
from relowisa_shared.security import remote_policy_source
from relowisa_shared.security.access.remote_maps import RemoteFamilyMaps, RemoteMachineCodes
from relowisa_shared.service import ServiceRuntime, build_app
from relowisa_shared.web.views import Views

from .api.console_routes import ConsoleRoutes
from .api.portal_routes import PortalRoutes
from .services.console_service import SERVICE_LABELS, ConsoleService
from .services.home_service import HomeService

VIEWS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "views")
CALLER = "portal"


def create_app(registry=REGISTRY):
    clients = {name: ServiceClient(name, CALLER, registry) for name, _label in SERVICE_LABELS}
    policies = remote_policy_source(clients["identity"])
    views = Views([VIEWS_DIR])
    runtime = ServiceRuntime(CALLER, views, policies,
                             scope_loader=RemoteFamilyMaps(clients["planning"], clients["production"]),
                             machine_codes=RemoteMachineCodes(clients["planning"]))
    routes = (PortalRoutes(HomeService(clients["planning"]), views).register,
              ConsoleRoutes(ConsoleService(clients), views).register)
    return build_app(runtime, routes)
