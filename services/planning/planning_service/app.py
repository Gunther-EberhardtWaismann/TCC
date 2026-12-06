import os

from relowisa_shared.http import REGISTRY, ServiceClient
from relowisa_shared.parameters import ParameterSource
from relowisa_shared.security import remote_policy_source
from relowisa_shared.security.access.remote_maps import PRODUCTION_MAPS, RemoteFamilyMaps
from relowisa_shared.security.access.scope import CombinedLoader
from relowisa_shared.service import ServiceRuntime, ServiceSettings, build_app
from relowisa_shared.timekeeping import clock
from relowisa_shared.web.views import Views

from . import schema
from .api.bom_routes import BomRoutes
from .api.box_note_routes import BoxNoteRoutes
from .api.box_routes import BoxRoutes
from .api.equipment_routes import EquipmentRoutes
from .api.finished_material_routes import FinishedMaterialRoutes
from .api.import_routes import ImportRoutes
from .api.internal_routes import InternalRoutes
from .api.line_note_routes import LineNoteRoutes
from .api.loop_routes import LoopRoutes
from .api.machine_routes import MachineRoutes
from .api.material_routes import MaterialRoutes
from .api.needs_family_routes import NeedsFamilyRoutes
from .api.needs_routes import NeedsRoutes
from .api.parameter_routes import ParameterRoutes
from .api.planning_routes import PlanningRoutes
from .api.receiving_routes import ReceivingRoutes
from .api.sap_kanban_routes import SapKanbanRoutes
from .api.sap_routes import SapRoutes
from .api.schedule_routes import ScheduleRoutes
from .api.schedule_switch_routes import ScheduleSwitchRoutes
from .container import (
    core_services,
    internal_services,
    master_data_services,
    planning_services,
    sap_services,
    shop_floor_services,
)
from .services.family_maps import MAPS

VIEWS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "views")
CALLER = "planning"


def routes_of(core, internal, views, production):
    planning = planning_services(core)
    floor = shop_floor_services(core.database, planning.schedule, core.parameters)
    master = master_data_services(core)
    sap = sap_services(core, production)
    return (
        PlanningRoutes(core.calculator, core.distribution, planning.sequencing, planning.boards, planning.lookups,
                       views, sap.calculation_bom).register,
        ScheduleRoutes(planning.schedule, floor.notes, views, floor.switches).register,
        ScheduleSwitchRoutes(floor.switches, views).register,
        FinishedMaterialRoutes(core.finished, views).register,
        LineNoteRoutes(floor.notes).register,
        BoxRoutes(floor.boxes, planning.schedule, views, floor.switches).register,
        ReceivingRoutes(floor.receiving, views, floor.switches).register,
        BoxNoteRoutes(floor.box_notes, "/schedule/boxes").register,
        BoxNoteRoutes(floor.box_notes, "/schedule/receiving").register,
        MaterialRoutes(master.materials, master.material_import, master.cycle_times, core.demand, views).register,
        MachineRoutes(master.machines, views).register,
        LoopRoutes(master.loops, master.parameters, views).register,
        ParameterRoutes(master.parameters, views).register,
        EquipmentRoutes(master.devices, master.sizes, core.npk, views).register,
        SapRoutes(sap.listings, sap.extracts, sap.calendar, core.journal, floor.notes, views).register,
        BomRoutes(sap.tables, sap.jobs, sap.builder, sap.catalog, sap.explorer, core.nominal, core.discs, core.areas,
                  core.warmup, views).register,
        SapKanbanRoutes(sap.kanbans, core.journal, views).register,
        ImportRoutes(sap.hub, core.journal, views).register,
        NeedsRoutes(internal.needs_page, views).register,
        NeedsFamilyRoutes(core.needs_families, views).register,
        InternalRoutes(internal.reference, internal.families, internal.machine_codes, internal.summary,
                       internal.links, internal.options, core.needs_families, internal.org).register,
    )


def create_app(settings=None, registry=REGISTRY):
    settings = settings or ServiceSettings.from_environment(CALLER)
    database = settings.database()
    with database.writing() as conn:
        schema.ensure(conn, clock.today().year)
    identity = ServiceClient("identity", CALLER, registry)
    production = ServiceClient("production", CALLER, registry)
    policies = remote_policy_source(identity)
    core = core_services(database, production, ParameterSource(policies))
    internal = internal_services(core)
    views = Views([VIEWS_DIR], extra=core.badges.template_values())
    scope_loader = CombinedLoader((MAPS, internal.families), (PRODUCTION_MAPS, RemoteFamilyMaps(None, production)))
    runtime = ServiceRuntime(CALLER, views, policies, scope_loader=scope_loader,
                             machine_codes=internal.machine_codes)
    app = build_app(runtime, routes_of(core, internal, views, production), database=database)
    if settings.warmup:
        core.warmup.start()
    return app
