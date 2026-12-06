import os

from relowisa_shared.http import REGISTRY, ServiceClient
from relowisa_shared.security import remote_policy_source
from relowisa_shared.security.access.remote_maps import RemoteFamilyMaps, RemoteMachineCodes
from relowisa_shared.service import ServiceRuntime, build_app
from relowisa_shared.web.views import Views

from .api.assistant_routes import AssistantRoutes
from .services.assistant import Assistant
from .services.documentation_index import DocumentationIndex, locate_docs
from .services.rate_limiter import RateLimiter

CALLER = "assistant"


def create_app(registry=REGISTRY, docs_folder=None):
    identity = ServiceClient("identity", CALLER, registry)
    planning = ServiceClient("planning", CALLER, registry)
    production = ServiceClient("production", CALLER, registry)
    policies = remote_policy_source(identity)
    runtime = ServiceRuntime(CALLER, Views([]), policies, scope_loader=RemoteFamilyMaps(planning, production),
                             machine_codes=RemoteMachineCodes(planning))
    folder = docs_folder or locate_docs(os.path.dirname(os.path.abspath(__file__)))
    assistant = Assistant(DocumentationIndex(folder))
    routes = (AssistantRoutes(assistant, RateLimiter()).register,)
    return build_app(runtime, routes)
