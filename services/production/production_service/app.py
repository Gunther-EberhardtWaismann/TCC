import os

from relowisa_shared.http import REGISTRY, ServiceClient
from relowisa_shared.parameters import ParameterSource
from relowisa_shared.security import remote_policy_source
from relowisa_shared.security.access.remote_maps import PLANNING_MAPS, RemoteFamilyMaps, RemoteMachineCodes
from relowisa_shared.security.access.scope import CombinedLoader
from relowisa_shared.service import ServiceRuntime, ServiceSettings, build_app
from relowisa_shared.service.plant_links import PlantLinks
from relowisa_shared.web.views import Views

from . import schema
from .api.areas_routes import AreasRoutes
from .api.carousel_routes import CarouselRoutes
from .api.goals_routes import GoalsRoutes
from .api.hooks import ReferenceHook
from .api.import_routes import ImportRoutes
from .api.indicator_routes import IndicatorRoutes
from .api.internal_routes import InternalRoutes
from .api.machine_process_routes import MachineProcessRoutes
from .api.oee_routes import OeeRoutes
from .api.settings_routes import SettingsRoutes
from .api.shift_routes import ShiftRoutes
from .clients.planning_reference import PlanningReference
from .repositories import plant_links_repository
from .services.area_service import AreaService
from .services.carousel_admin import CarouselAdmin
from .services.carousel_board import CarouselBoard
from .services.confirmation_import import ConfirmationImport
from .services.fact_collector import FactCollector
from .services.family_maps import MAPS, LocalFamilyMaps
from .services.field_options import FieldOptions
from .services.history_import import HistoryImport
from .services.import_journal import ImportJournal
from .services.indicator_pages import IndicatorPages
from .services.oee_settings_service import OeeSettings
from .services.oee_sheets import OeeSheets
from .services.oee_statistics import OeeStatistics
from .services.piece_goals import PieceGoals
from .services.process_catalog import ProcessCatalog
from .services.reference_replica import ReferenceReplica
from .services.sheet_export import SheetExport
from .services.shift_simulator import ShiftSimulator

VIEWS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "views")
CALLER = "production"


def reference_ttl():
    try:
        return max(0.0, float(os.environ.get("RELOWISA_REFERENCE_TTL", "5")))
    except ValueError:
        return 5.0


def create_app(settings=None, registry=REGISTRY):
    settings = settings or ServiceSettings.from_environment(CALLER)
    database = settings.database()
    with database.writing() as conn:
        schema.ensure(conn)
    identity = ServiceClient("identity", CALLER, registry)
    planning = ServiceClient("planning", CALLER, registry)
    policies = remote_policy_source(identity)
    parameters = ParameterSource(policies)
    views = Views([VIEWS_DIR])
    families = LocalFamilyMaps(database)
    scope_loader = CombinedLoader((PLANNING_MAPS, RemoteFamilyMaps(planning, None)), (MAPS, families))
    runtime = ServiceRuntime(CALLER, views, policies, scope_loader=scope_loader,
                             machine_codes=RemoteMachineCodes(planning))
    replica = ReferenceReplica(database, PlanningReference(planning), reference_ttl())
    catalog = ProcessCatalog(database)
    collector = FactCollector(database, catalog, parameters)
    sheets = OeeSheets(database, replica, parameters)
    journal = ImportJournal(database)
    goals = PieceGoals(database, catalog)
    pages = IndicatorPages(database, collector, catalog, parameters)
    routes = (
        OeeRoutes(sheets, SheetExport(sheets), views).register,
        SettingsRoutes(OeeSettings(database), views).register,
        GoalsRoutes(goals, journal, views).register,
        AreasRoutes(AreaService(database), views).register,
        IndicatorRoutes(pages, views).register,
        ShiftRoutes(ShiftSimulator(database, collector, parameters), views).register,
        CarouselRoutes(CarouselAdmin(database, catalog, parameters), CarouselBoard(database, pages, parameters),
                       views).register,
        ImportRoutes(journal, HistoryImport(database, catalog, parameters), goals,
                     ConfirmationImport(database, collector)).register,
        MachineProcessRoutes(catalog, views).register,
        InternalRoutes(OeeStatistics(database, collector, parameters), journal, families,
                       PlantLinks(database, plant_links_repository), FieldOptions(database), policies).register,
    )
    return build_app(runtime, routes, database=database, before_hooks=(ReferenceHook(replica),))
