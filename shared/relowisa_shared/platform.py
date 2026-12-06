from types import MappingProxyType

APP_NAME = "Flowboard"
APP_SUBTITLE = "Workflow Management"
FOOTER_TEXT = "© Example Organization {year}, all rights reserved"
FOOTER_LINKS = ()

SEED_DEPARTMENT = ("SAMPLE", "Sample Department")
SEED_FAMILIES = (("CYLINDERS", "Cilindros"), ("HOUSINGS", "Carcaças"), ("DISCS", "Discos"), ("PLATES", "Placas"),
                 ("SHAFTS", "Eixos"), ("GEARS", "Engrenagens"), ("VALVES", "Válvulas"))

GROUP_FAMILY_MAP = MappingProxyType({
    "DEMO_FAMILY_ALPHA": "CYLINDERS",
    "DEMO_FAMILY_BETA": "HOUSINGS",
    "DEMO_FAMILY_GAMMA": "DISCS",
    "DEMO_FAMILY_DELTA": "PLATES",
    "DEMO_FAMILY_EPSILON": "SHAFTS",
})
ADMIN_GROUP = "DEMO_PLATFORM_ADMIN"
OPERATOR_GROUP = "DEMO_OPERATORS"

MONTH_NAMES = ("January", "February", "March", "April", "May", "June",
               "July", "August", "September", "October", "November", "December")
MONTH_ABBR = tuple(m[:3] for m in MONTH_NAMES)
WEEKDAY_NAMES = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


CLASS_RUNNER = "Runner"
CLASS_DEFINE = "Define"
CLASS_EXOTIC = "Exotic"
CLASS_NO_DEMAND = "No Demand"

NAVIGATION = (
    ("Master data", (
        ("Departments", "/departments", "factory"),
        ("Materials", "/materials", "box"),
        ("Machines", "/machines", "cpu"),
        ("Machine sizes", "/machine-sizes", "sliders"),
        ("NPK and lot size", "/npk-rules", "layers"),
        ("Devices", "/devices", "grid"),
        ("Loops", "/loops", "repeat"),
        ("Parameters", "/parameters", "sliders"),
    )),
    ("Shop floor", (
        ("OEE sheets", "/oee", "clipboard"),
        ("Piece goals", "/oee/goals", "bars"),
        ("Areas", "/areas", "layers"),
        ("OEE settings", "/oee/settings", "sliders"),
    )),
    ("Indicators", (
        ("Production", "/indicators", "bars"),
        ("Setup", "/indicators/setup", "tool"),
        ("Monthly", "/indicators/monthly", "calendar"),
        ("Requirements", "/indicators/requirements", "list"),
        ("Confirmations", "/indicators/confirmations", "clipboard"),
        ("Shift simulator", "/indicators/shifts", "sliders"),
    )),
    ("Planning", (
        ("Calculations", "/calculations", "calculator"),
        ("Sequencing", "/sequencing", "bars"),
        ("Machine distribution", "/allocation", "cpu"),
        ("Timeline", "/timeline", "grid"),
        ("Schedule", "/schedule", "clipboard"),
        ("Bill of materials", "/bom", "layers"),
        ("Work centers", "/work-centers", "tool"),
    )),
    ("SAP data", (
        ("Warehouse stock", "/stock", "database"),
        ("Requirements", "/requirements", "list"),
        ("Requirements calendar", "/requirements-calendar", "calendar"),
        ("Kanbans in SAP", "/sap-kanbans", "repeat"),
    )),
    ("Tools", (
        ("Imports", "/imports", "upload"),
        ("SQL query", "/query", "terminal"),
        ("Audit and retention", "/audit", "list"),
        ("Database", "/database", "database"),
        ("About", "/about", "info"),
    )),
)

NOTICES = MappingProxyType({
    "material_created": ("success", "Material created."),
    "material_updated": ("success", "Material updated."),
    "material_deleted": ("success", "Material deleted."),
    "machine_created": ("success", "Machine created."),
    "machine_updated": ("success", "Machine updated."),
    "machine_deleted": ("success", "Machine deleted."),
    "demand_synced": ("success", "Demand refreshed from the requirements."),
    "sizes_redistributed": ("success", "Nominal sizes per machine saved and the materials redistributed over the "
                                       "machines."),
    "sizes_not_redistributed": ("error", "Nominal sizes per machine saved, but the machine distribution could not be "
                                         "recalculated. See the Terminal."),
    "setup_saved": ("success", "Setup times saved."),
    "boxes_created": ("success", "Virtual boxes created."),
    "box_cancelled": ("success", "Box cancelled."),
    "boxes_received": ("success", "Receipt confirmed."),
    "receipt_undone": ("success", "Receipt undone."),
    "devices_saved": ("success", "Devices saved."),
    "npk_saved": ("success", "NPK rules saved and applied to the materials."),
    "parameter_created": ("success", "Parameters created."),
    "parameter_updated": ("success", "Parameters updated."),
    "parameter_deleted": ("success", "Parameters deleted."),
    "loop_created": ("success", "Loop created."),
    "loop_updated": ("success", "Loop updated."),
    "loop_deleted": ("success", "Loop deleted."),
    "calendar_saved": ("success", "Production calendar saved."),
    "import_done": ("success", "Import completed."),
    "goals_saved": ("success", "Goals saved."),
    "goals_imported": ("success", "Goals imported."),
    "areas_saved": ("success", "Areas saved."),
    "oee_saved": ("success", "OEE sheet saved."),
    "oee_deleted": ("success", "OEE sheet deleted."),
    "oee_settings_saved": ("success", "OEE settings saved."),
    "bom_rebuilt": ("success", "Bill of materials rebuilt."),
    "admin_saved": ("success", "Saved."),
    "admin_deleted": ("success", "Deleted."),
    "admin_linked": ("success", "Plant links saved."),
    "department_saved": ("success", "Department saved."),
    "department_deleted": ("success", "Department deleted."),
    "family_saved": ("success", "Family saved."),
    "family_deleted": ("success", "Family deleted."),
    "controllers_saved": ("success", "MRP controllers saved."),
    "finished_saved": ("success", "Rule of the finished material saved."),
    "parameters_saved": ("success", "Parameters saved."),
    "parameters_reset": ("success", "Standard values restored."),
    "carousel_created": ("success", "Carousel created: add its slides."),
    "carousel_saved": ("success", "Carousel saved."),
    "carousel_deleted": ("success", "Carousel deleted."),
    "slide_saved": ("success", "Slide saved."),
    "slide_deleted": ("success", "Slide removed."),
})

INDICATOR_VIEWS = (("production", "Production (Machining)"), ("assembly", "Production (Assembly and test)"),
                   ("monthly", "Monthly production"), ("setup", "Setup (Assembly)"), ("requirements", "Requirements"),
                   ("confirmations", "Confirmations"), ("shifts", "Shift simulator"), ("tv", "TV panel"),
                   ("carousels", "Carousels"))

ADMIN_TABS = (
    ("overview", "Overview", "/admin"), ("groups", "Groups", "/admin/groups"),
    ("departments", "Departments and families", "/admin/departments"),
    ("screens", "Screen access", "/admin/screens"), ("imports", "Import permissions", "/admin/imports"),
    ("filters", "Filters per field", "/admin/filters"),
    ("needs", "Families (requirements)", "/admin/needs-families"),
    ("processes", "Machines and processes", "/admin/machine-processes"),
    ("finished", "Finished material", "/admin/finished-materials"),
    ("schedule_boxes", "Boxes by MRP", "/admin/schedule-boxes"),
    ("schedule_type", "Type column by MRP", "/admin/schedule-type"),
    ("plants", "Plants", "/admin/plants"), ("links", "Plant links", "/admin/links"),
    ("parameters", "System parameters", "/admin/parameters"), ("carousels", "Indicator carousels", "/admin/carousels"),
    ("terminal", "Terminal", "/admin/terminal"), ("settings", "Settings", "/admin/settings"),
    ("simulate", "Simulate a group", "/admin/simulate"),
)

LEGACY_CREATE = MappingProxyType({"/materiais/novo": "/materials/new", "/maquinas/novo": "/machines/new",
                                  "/parametros/novo": "/parameters/new", "/loops/novo": "/loops/new"})

LEGACY_URLS = MappingProxyType({
    "/materiais": "/materials",
    "/maquinas": "/machines",
    "/parametros": "/parameters",
    "/calculos": "/calculations",
    "/consulta": "/query",
    "/lqua": "/stock",
    "/necessidades": "/requirements",
    "/calendario": "/requirements-calendar",
    "/cronograma": "/timeline",
    "/sequenciamento": "/sequencing",
    "/programacao": "/schedule",
    "/sobre": "/about",
    "/erro": "/error",
})
