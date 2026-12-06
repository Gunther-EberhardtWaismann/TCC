from types import MappingProxyType

SCHEMA = """
CREATE TABLE IF NOT EXISTS areas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    pdcl TEXT,
    family TEXT,
    plant_id INTEGER,
    department_id INTEGER
);
CREATE TABLE IF NOT EXISTS area_machines (
    machine_id INTEGER PRIMARY KEY,
    area_id INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS oee_slot_templates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    machine_id INTEGER NOT NULL DEFAULT 0,
    shift INTEGER NOT NULL,
    seq INTEGER NOT NULL,
    label TEXT NOT NULL,
    minutes REAL NOT NULL,
    UNIQUE(machine_id, shift, seq)
);
CREATE TABLE IF NOT EXISTS oee_reasons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL,
    name TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1,
    UNIQUE(category, name)
);
CREATE TABLE IF NOT EXISTS oee_sheets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    machine_id INTEGER NOT NULL,
    work_date TEXT NOT NULL,
    process TEXT,
    notes TEXT,
    staffing TEXT,
    updated_at TEXT,
    UNIQUE(machine_id, work_date)
);
CREATE TABLE IF NOT EXISTS oee_rows (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sheet_id INTEGER NOT NULL,
    shift INTEGER NOT NULL,
    seq INTEGER NOT NULL,
    label TEXT,
    slot_minutes REAL NOT NULL,
    stop_min REAL DEFAULT 0,
    setup_min REAL DEFAULT 0, tech_min REAL DEFAULT 0, org_min REAL DEFAULT 0,
    r_programmed TEXT, r_setup TEXT, r_technical TEXT, r_tool TEXT, r_organizational TEXT,
    note TEXT,
    UNIQUE(sheet_id, shift, seq)
);
CREATE TABLE IF NOT EXISTS oee_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    row_id INTEGER NOT NULL,
    pos INTEGER NOT NULL,
    material TEXT NOT NULL,
    good REAL DEFAULT 0,
    scrap REAL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_oee_rows_sheet ON oee_rows(sheet_id);
CREATE INDEX IF NOT EXISTS idx_oee_items_row ON oee_items(row_id);
CREATE INDEX IF NOT EXISTS idx_oee_sheets_machine ON oee_sheets(machine_id, work_date);
CREATE TABLE IF NOT EXISTS machine_processes (
    mae TEXT PRIMARY KEY,
    process TEXT NOT NULL,
    pdcl TEXT NOT NULL DEFAULT '',
    updated_at TEXT
);
CREATE TABLE IF NOT EXISTS production_import_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL,
    file_name TEXT,
    rows INTEGER DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'ok',
    message TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_production_import_log_kind ON production_import_log(kind, id);
CREATE TABLE IF NOT EXISTS oee_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mae TEXT NOT NULL,
    day TEXT NOT NULL,
    shift TEXT,
    slot TEXT,
    pn TEXT,
    good REAL DEFAULT 0,
    nc REAL DEFAULT 0,
    target REAL,
    oee REAL,
    stop_min REAL DEFAULT 0,
    setup_min REAL DEFAULT 0, tech_min REAL DEFAULT 0, org_min REAL DEFAULT 0,
    r_programmed TEXT, r_technical TEXT, r_tool TEXT, r_organizational TEXT,
    pdcl TEXT,
    process TEXT,
    source TEXT
);
CREATE INDEX IF NOT EXISTS idx_oee_history_day ON oee_history(day);
CREATE INDEX IF NOT EXISTS idx_oee_history_mae ON oee_history(mae, day);
CREATE TABLE IF NOT EXISTS oee_history_imports (
    month TEXT PRIMARY KEY,
    file_name TEXT,
    rows INTEGER DEFAULT 0,
    machines INTEGER DEFAULT 0,
    imported_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sap_confirmations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mae TEXT NOT NULL,
    day TEXT NOT NULL,
    pn TEXT NOT NULL,
    qty REAL DEFAULT 0,
    pdcl TEXT,
    process TEXT
);
CREATE INDEX IF NOT EXISTS idx_sap_conf_day ON sap_confirmations(day, mae);
CREATE TABLE IF NOT EXISTS process_goals (
    process TEXT NOT NULL,
    day TEXT NOT NULL,
    pieces REAL NOT NULL,
    PRIMARY KEY (process, day)
);
CREATE TABLE IF NOT EXISTS indicator_carousels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    slide_seconds INTEGER NOT NULL DEFAULT 0,
    active INTEGER NOT NULL DEFAULT 1,
    updated_at TEXT
);
CREATE TABLE IF NOT EXISTS indicator_carousel_slides (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    carousel_id INTEGER NOT NULL,
    seq INTEGER NOT NULL,
    kind TEXT NOT NULL,
    title TEXT,
    area TEXT,
    period TEXT,
    pdcl TEXT,
    process TEXT,
    mae TEXT,
    seconds INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_carousel_slides ON indicator_carousel_slides(carousel_id, seq);
CREATE TABLE IF NOT EXISTS ref_machines (
    id INTEGER PRIMARY KEY,
    code TEXT,
    description TEXT,
    loop_num INTEGER,
    active INTEGER,
    plant_id INTEGER,
    oee_base REAL
);
CREATE TABLE IF NOT EXISTS ref_materials (
    material TEXT PRIMARY KEY,
    description TEXT,
    cycle_time REAL,
    family TEXT,
    machine_id INTEGER,
    disc_label TEXT
);
CREATE INDEX IF NOT EXISTS idx_ref_materials_machine ON ref_materials(machine_id);
CREATE TABLE IF NOT EXISTS ref_state (
    name TEXT PRIMARY KEY,
    version TEXT,
    synced_at TEXT
);
CREATE TABLE IF NOT EXISTS ref_demand (
    month TEXT NOT NULL,
    material TEXT NOT NULL,
    qty REAL NOT NULL,
    PRIMARY KEY (month, material)
);
CREATE TABLE IF NOT EXISTS ref_cycle_times (
    material TEXT NOT NULL,
    machine_id INTEGER NOT NULL,
    cycle_time REAL NOT NULL,
    PRIMARY KEY (material, machine_id)
);
"""

OWNED_TABLES = ("areas", "area_machines", "oee_slot_templates", "oee_reasons", "oee_sheets", "oee_rows",
                "oee_items", "machine_processes", "production_import_log", "oee_history", "oee_history_imports",
                "sap_confirmations", "process_goals", "indicator_carousels", "indicator_carousel_slides")
REPLICA_TABLES = ("ref_machines", "ref_materials", "ref_state", "ref_demand", "ref_cycle_times")
PERSONAL_COLUMNS = (
    ("oee_sheets", "leader", "UPDATE oee_sheets SET leader = NULL WHERE leader IS NOT NULL"),
    ("oee_sheets", "process_engineer", "UPDATE oee_sheets SET process_engineer = NULL WHERE process_engineer IS NOT NULL"),
    ("oee_sheets", "chief", "UPDATE oee_sheets SET chief = NULL WHERE chief IS NOT NULL"),
    ("oee_rows", "edv", "UPDATE oee_rows SET edv = NULL WHERE edv IS NOT NULL"),
    ("machine_processes", "updated_by", "UPDATE machine_processes SET updated_by = NULL WHERE updated_by IS NOT NULL"),
    ("oee_history_imports", "imported_by",
     "UPDATE oee_history_imports SET imported_by = NULL WHERE imported_by IS NOT NULL"),
)

DEFAULT_SLOTS = MappingProxyType({
    3: (("22:10 - 23:00", 50), ("23:00 - 00:00", 60), ("00:00 - 01:00", 60), ("01:00 - 02:00", 60),
        ("02:00 - 03:00", 60), ("03:00 - 04:00", 60), ("04:00 - 05:00", 60), ("05:00 - 05:05", 5)),
    1: (("05:00 - 06:00", 60), ("06:00 - 07:00", 60), ("07:00 - 08:00", 60), ("08:00 - 09:00", 60),
        ("09:00 - 10:00", 60), ("10:00 - 11:00", 60), ("11:00 - 12:00", 60), ("12:00 - 13:00", 60),
        ("13:00 - 14:00", 60), ("14:00 - 14:48", 48)),
    2: (("14:40 - 15:00", 20), ("15:00 - 16:00", 60), ("16:00 - 17:00", 60), ("17:00 - 18:00", 60),
        ("18:00 - 19:00", 60), ("19:00 - 20:00", 60), ("20:00 - 21:00", 60), ("21:00 - 22:00", 60),
        ("22:00 - 23:00", 60), ("23:00 - 00:09", 69)),
})

DEFAULT_REASONS = MappingProxyType({
    "programmed": ("Meal break", "Meeting with the leader", "TPM (preventive maintenance)", "Area evacuation training",
                   "SIPAT", "Periodic medical exams", "Shift overlap", "Tryout"),
    "setup": ("Product change", "Adjustment after setup"),
    "technical": ("Machine breakdown", "Tool breakage", "Broken fixture", "Maintenance working on the machine",
                  "Malfunction", "Tool change", "Fixture change", "Tool adjustment", "Fixture adjustment"),
    "organizational": ("Missing component", "Missing tooling", "Waiting for dimensional check (metrology)",
                       "Power failure", "Waiting for the washing machine", "Missing cart (cradle)",
                       "Missing packaging", "Operator working on another machine", "Parts containment (quality)",
                       "Engineering working on the machine", "Measuring parts", "Filling in sheets"),
    "tool": (),
})


def seed_defaults(conn):
    if not conn.execute("SELECT 1 FROM oee_slot_templates LIMIT 1").fetchone():
        conn.executemany("INSERT INTO oee_slot_templates (machine_id, shift, seq, label, minutes) VALUES (0, ?, ?, ?, ?)",
                         [(shift, i + 1, label, minutes) for shift, slots in DEFAULT_SLOTS.items()
                          for i, (label, minutes) in enumerate(slots)])
    if not conn.execute("SELECT 1 FROM oee_reasons LIMIT 1").fetchone():
        conn.executemany("INSERT OR IGNORE INTO oee_reasons (category, name) VALUES (?, ?)",
                         [(cat, name) for cat, names in DEFAULT_REASONS.items() for name in names])


def columns(conn, table):
    return {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}


def forget_people(conn):
    conn.execute("DROP TABLE IF EXISTS people")
    present = {table: columns(conn, table) for table in {table for table, _column, _sql in PERSONAL_COLUMNS}}
    for table, column, statement in PERSONAL_COLUMNS:
        if column in present[table]:
            conn.execute(statement)


def ensure(conn):
    conn.executescript(SCHEMA)
    if "oee_base" not in columns(conn, "ref_machines"):
        conn.execute("ALTER TABLE ref_machines ADD COLUMN oee_base REAL")
    if "department_id" not in columns(conn, "areas"):
        conn.execute("ALTER TABLE areas ADD COLUMN department_id INTEGER")
    forget_people(conn)
    seed_defaults(conn)
