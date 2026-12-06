from dataclasses import dataclass

from relowisa_shared.parameters import FIXED
from relowisa_shared.service.plant_links import PlantLinks

from .clients.production_imports import ProductionImports
from .clients.production_oee import ProductionOee
from .presenters.material_badges import MaterialBadges
from .repositories import plant_links_repository
from .services.bom_catalog import BomCatalog
from .services.bom_down import BomDown
from .services.bom_explorer import BomExplorer
from .services.bom_relations import BomRelations
from .services.box_notes import BoxNotes
from .services.box_receiving import BoxReceiving
from .services.calculation_bom import CalculationBom
from .services.capacity_parameters import CapacityParameters
from .services.cycle_times import CycleTimes
from .services.demand_sync import DemandSync
from .services.department_imports import DepartmentImports
from .services.device_catalog import DeviceCatalog
from .services.disc_classification import DiscClassification
from .services.family_maps import LocalFamilyMaps
from .services.field_options import FieldOptions
from .services.finished_materials import FinishedMaterials
from .services.import_hub import ImportHub
from .services.import_journal import ImportJournal
from .services.kanban_calculator import KanbanCalculator
from .services.leader_scope import LeaderScope
from .services.line_notes import LineNotes
from .services.lookups import PlanningLookups
from .services.loop_catalog import LoopCatalog
from .services.machine_catalog import MachineCatalog
from .services.machine_codes import LocalMachineCodes
from .services.machine_distribution import MachineDistribution
from .services.machine_sizes import MachineSizes
from .services.material_catalog import MaterialCatalog
from .services.material_import import MaterialImport
from .services.needs_families import NeedsFamilies
from .services.needs_page import NeedsPage
from .services.needs_report import NeedsReport
from .services.nominal_size_service import NominalSizeService
from .services.npk_rules import NpkRules
from .services.org_data import OrgData
from .services.planning_summary import PlanningSummary
from .services.production_boxes import ProductionBoxes
from .services.ramp_boards import RampBoards
from .services.reference_data import ReferenceData
from .services.requirements_calendar import RequirementsCalendar
from .services.routing_builder import RoutingBuilder
from .services.sap_extracts import SapExtracts
from .services.sap_import_jobs import SapImportJobs
from .services.sap_kanbans import SapKanbans
from .services.sap_listings import SapListings
from .services.sap_table_import import SapTableImport
from .services.schedule_service import ScheduleService
from .services.schedule_switches import ScheduleSwitches
from .services.sequencing_page import SequencingPage
from .services.stock_positions import StockPositions
from .services.supply_areas import SupplyAreas
from .services.warmup import Warmup


@dataclass(frozen=True)
class Core:
    database: object
    oee: object
    discs: object
    areas: object
    badges: object
    relations: object
    positions: object
    npk: object
    distribution: object
    calculator: object
    nominal: object
    demand: object
    needs_families: object
    needs: object
    warmup: object
    journal: object
    finished: object
    parameters: object


def core_services(database, production, parameters=FIXED):
    oee = ProductionOee(production)
    discs = DiscClassification(database, parameters)
    areas = SupplyAreas(database, parameters)
    relations = BomRelations(database)
    positions = StockPositions(database, relations, parameters)
    npk = NpkRules(database, discs, parameters)
    distribution = MachineDistribution(database, oee, positions, npk, parameters)
    calculator = KanbanCalculator(database, oee, positions, distribution, parameters)
    needs_families = NeedsFamilies(database)
    needs = NeedsReport(database, relations, discs, calculator, needs_families, oee, parameters)
    warmup = Warmup((discs.classification, areas.data, needs.prepare))
    return Core(database=database, oee=oee, discs=discs, areas=areas, badges=MaterialBadges(discs, areas),
                relations=relations, positions=positions, npk=npk, distribution=distribution, calculator=calculator,
                nominal=NominalSizeService(database, relations, parameters),
                demand=DemandSync(database, parameters), needs_families=needs_families, needs=needs, warmup=warmup,
                journal=ImportJournal(database, warmup), finished=FinishedMaterials(database), parameters=parameters)


@dataclass(frozen=True)
class Planning:
    boards: object
    sequencing: object
    schedule: object
    lookups: object


def planning_services(core):
    database, parameters = core.database, core.parameters
    boards = RampBoards(database, core.npk, parameters)
    bom_down = BomDown(database, core.relations, core.discs, core.positions, parameters)
    return Planning(boards=boards,
                    sequencing=SequencingPage(database, core.calculator, core.distribution, core.positions, boards,
                                              bom_down, core.badges, parameters),
                    schedule=ScheduleService(database, parameters), lookups=PlanningLookups(database))


@dataclass(frozen=True)
class ShopFloor:
    notes: object
    boxes: object
    receiving: object
    box_notes: object
    switches: object


def shop_floor_services(database, schedule, parameters=FIXED):
    return ShopFloor(notes=LineNotes(database, parameters), boxes=ProductionBoxes(database, schedule, parameters),
                     receiving=BoxReceiving(database, parameters), box_notes=BoxNotes(database),
                     switches=ScheduleSwitches(database, parameters))


@dataclass(frozen=True)
class MasterData:
    materials: object
    material_import: object
    cycle_times: object
    machines: object
    loops: object
    parameters: object
    devices: object
    sizes: object


def master_data_services(core):
    database, parameters = core.database, core.parameters
    return MasterData(materials=MaterialCatalog(database, core.discs, core.areas, core.demand, parameters),
                      material_import=MaterialImport(database, core.journal),
                      cycle_times=CycleTimes(database, core.journal, parameters), machines=MachineCatalog(database),
                      loops=LoopCatalog(database, core.oee),
                      parameters=CapacityParameters(database, core.oee, parameters),
                      devices=DeviceCatalog(database, parameters),
                      sizes=MachineSizes(database, core.distribution, parameters))


@dataclass(frozen=True)
class SapData:
    listings: object
    extracts: object
    calendar: object
    tables: object
    jobs: object
    builder: object
    catalog: object
    explorer: object
    kanbans: object
    hub: object
    calculation_bom: object


def sap_services(core, production):
    database, parameters = core.database, core.parameters
    tables = SapTableImport(database, core.nominal)
    builder = RoutingBuilder(database, core.nominal)
    catalog = BomCatalog(database, core.relations)
    kanbans = SapKanbans(database, core.calculator, core.relations, core.areas, parameters)
    return SapData(listings=SapListings(database, parameters),
                   extracts=SapExtracts(database, core.demand, core.nominal,
                                      DepartmentImports(LeaderScope(core.relations, parameters))),
                   calendar=RequirementsCalendar(database), tables=tables,
                   jobs=SapImportJobs(database, tables, builder, core.journal), builder=builder, catalog=catalog,
                   explorer=BomExplorer(database, core.relations, catalog, core.discs, core.nominal, parameters),
                   kanbans=kanbans, hub=ImportHub(database, core.journal, ProductionImports(production)),
                   calculation_bom=CalculationBom(database, kanbans))


@dataclass(frozen=True)
class Internal:
    reference: object
    families: object
    machine_codes: object
    summary: object
    links: object
    options: object
    needs_page: object
    org: object


def internal_services(core):
    database = core.database
    return Internal(reference=ReferenceData(database, core.discs), families=LocalFamilyMaps(database),
                    machine_codes=LocalMachineCodes(database), summary=PlanningSummary(database),
                    links=PlantLinks(database, plant_links_repository), options=FieldOptions(database, core.parameters),
                    needs_page=NeedsPage(core.needs, core.needs_families), org=OrgData(database))
