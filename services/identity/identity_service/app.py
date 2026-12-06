import os

from relowisa_shared.http import REGISTRY
from relowisa_shared.security.access.remote_maps import RemoteFamilyMaps, RemoteMachineCodes
from relowisa_shared.service import ServiceRuntime, ServiceSettings, build_app
from relowisa_shared.web.views import Views

from . import schema
from .api.admin_routes import AdminRoutes
from .api.department_routes import DepartmentRoutes
from .api.internal_routes import InternalRoutes
from .api.parameter_routes import ParameterRoutes
from .clients.directory_clients import ServiceDirectory
from .services.admin_service import AdminService
from .services.department_service import DepartmentService
from .services.parameter_settings import ParameterSettings
from .services.policy_service import PolicyService
from .services.principal_service import PrincipalService

VIEWS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "views")


def create_app(settings=None, registry=REGISTRY):
    settings = settings or ServiceSettings.from_environment("identity")
    database = settings.database()
    with database.writing() as conn:
        schema.ensure(conn)
    policies = PolicyService(database)
    principals = PrincipalService(database, policies)
    directory = ServiceDirectory(registry)
    views = Views([VIEWS_DIR])
    runtime = ServiceRuntime("identity", views, policies.source,
                             scope_loader=RemoteFamilyMaps(directory.planning, directory.production),
                             machine_codes=RemoteMachineCodes(directory.planning))
    admin = AdminService(database, policies, directory)
    departments = DepartmentService(database, policies, directory)
    routes = (AdminRoutes(admin, views, policies).register, DepartmentRoutes(departments, views).register,
              ParameterRoutes(ParameterSettings(database, policies), views).register,
              InternalRoutes(principals, policies).register)
    app = build_app(runtime, routes, database=database)
    app.config["relowisa.policies"] = policies
    return app
