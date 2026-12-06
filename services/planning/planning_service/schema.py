from .domain import needs_family_rules, sap_tables
from .domain.calendar_rules import DEFAULT_HOLIDAYS

LEGACY_TABLES = ("DROP TABLE IF EXISTS api_bom_cache", "DROP TABLE IF EXISTS api_bom_items",
                 "DROP TABLE IF EXISTS api_bom_materials", "DROP TABLE IF EXISTS api_bom_runs")
PERSONAL_COLUMNS = (
    ("devices", "updated_by", "UPDATE devices SET updated_by = NULL WHERE updated_by IS NOT NULL"),
    ("npk_rules", "updated_by", "UPDATE npk_rules SET updated_by = NULL WHERE updated_by IS NOT NULL"),
    ("family_board", "updated_by", "UPDATE family_board SET updated_by = NULL WHERE updated_by IS NOT NULL"),
    ("schedule_done", "done_by", "UPDATE schedule_done SET done_by = NULL WHERE done_by IS NOT NULL"),
    ("work_centers", "responsible", "UPDATE work_centers SET responsible = NULL WHERE responsible IS NOT NULL"),
    ("production_boxes", "received_by", "UPDATE production_boxes SET received_by = NULL WHERE received_by IS NOT NULL"),
    ("production_boxes", "received_login",
     "UPDATE production_boxes SET received_login = NULL WHERE received_login IS NOT NULL"),
    ("production_boxes", "cancelled_by", "UPDATE production_boxes SET cancelled_by = NULL WHERE cancelled_by IS NOT NULL"),
    ("production_boxes", "cancelled_login",
     "UPDATE production_boxes SET cancelled_login = NULL WHERE cancelled_login IS NOT NULL"),
    ("production_boxes", "created_by", "UPDATE production_boxes SET created_by = '' WHERE created_by != ''"),
    ("production_boxes", "created_login", "UPDATE production_boxes SET created_login = '' WHERE created_login != ''"),
    ("schedule_notes", "author", "UPDATE schedule_notes SET author = '' WHERE author != ''"),
    ("schedule_notes", "author_login", "UPDATE schedule_notes SET author_login = '' WHERE author_login != ''"),
    ("production_box_notes", "author", "UPDATE production_box_notes SET author = '' WHERE author != ''"),
    ("production_box_notes", "author_login", "UPDATE production_box_notes SET author_login = '' WHERE author_login != ''"),
)
ADDED_COLUMNS = (("machines", "department_id", "ALTER TABLE machines ADD COLUMN department_id INTEGER"),)
RETIRED_FAMILIES = ("UPDATE materials SET family = '' WHERE UPPER(TRIM(family)) IN ('OTHER', 'OUTROS')",
                    "UPDATE loops SET family = '' WHERE UPPER(TRIM(family)) IN ('OTHER', 'OUTROS')")

CORE = """
CREATE TABLE IF NOT EXISTS loops (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number INTEGER UNIQUE,
    description TEXT,
    owner TEXT,
    family TEXT,
    mrp_controller TEXT,
    plant_id INTEGER,
    created_at TEXT DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS machines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE,
    description TEXT,
    loop_num INTEGER,
    nominal_capacity_minutes REAL DEFAULT 1290,
    oee_base REAL DEFAULT 0.85,
    active BOOLEAN DEFAULT 1,
    plant_id INTEGER,
    department_id INTEGER,
    created_at TEXT DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS materials (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    material TEXT UNIQUE,
    description TEXT,
    mrp_controller TEXT,
    family TEXT,
    tn TEXT,
    cycle_time REAL DEFAULT 0,
    machine_id INTEGER,
    loop_num INTEGER DEFAULT 0,
    machined_stock INTEGER DEFAULT 0,
    treated_stock INTEGER DEFAULT 0,
    pieces_per_cart INTEGER DEFAULT 1,
    demand_01 REAL DEFAULT 0, demand_02 REAL DEFAULT 0, demand_03 REAL DEFAULT 0,
    demand_04 REAL DEFAULT 0, demand_05 REAL DEFAULT 0, demand_06 REAL DEFAULT 0,
    demand_07 REAL DEFAULT 0, demand_08 REAL DEFAULT 0, demand_09 REAL DEFAULT 0,
    demand_10 REAL DEFAULT 0, demand_11 REAL DEFAULT 0, demand_12 REAL DEFAULT 0,
    lot_size INTEGER,
    npk_manual INTEGER DEFAULT 0,
    plant_id INTEGER,
    created_at TEXT DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS capacity_parameters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    machine_id INTEGER,
    loop_num INTEGER,
    evaluation_month TEXT,
    pot_days INTEGER DEFAULT 0,
    pot_total INTEGER DEFAULT 0,
    planned_stops INTEGER DEFAULT 0,
    default_daily_pot REAL DEFAULT 1290,
    setup_duration REAL DEFAULT 0,
    oee_without_setup REAL DEFAULT 0,
    max_pull REAL DEFAULT 0,
    demand_fluctuation REAL DEFAULT 0,
    rt1 REAL DEFAULT 0, rt2 REAL DEFAULT 1290, rt3 REAL DEFAULT 0,
    rt4 REAL DEFAULT 180, rt5 REAL DEFAULT 2160, rt6 REAL DEFAULT 240,
    sa1 REAL DEFAULT 0, sa2 REAL DEFAULT 0, sa3_manual REAL DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    updated_at TEXT,
    UNIQUE(machine_id, loop_num, evaluation_month)
);
CREATE TABLE IF NOT EXISTS holidays (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT UNIQUE,
    description TEXT,
    type TEXT,
    created_at TEXT DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS pot_days (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    machine_id INTEGER,
    loop_num INTEGER,
    evaluation_month TEXT,
    date TEXT,
    weekday TEXT,
    produce BOOLEAN DEFAULT 1,
    pot_minutes REAL DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    UNIQUE(machine_id, loop_num, evaluation_month, date)
);
CREATE TABLE IF NOT EXISTS warehouse_stock (
    warehouse_no TEXT,
    quant_no TEXT PRIMARY KEY,
    material TEXT,
    plant TEXT,
    storage_location TEXT,
    batch TEXT,
    stock_category TEXT,
    total_qty REAL,
    available_qty REAL,
    unit TEXT,
    storage_type TEXT,
    storage_bin TEXT
);
CREATE TABLE IF NOT EXISTS requirements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT,
    material TEXT,
    short_text TEXT,
    mrp_element_data TEXT,
    mrp_element TEXT,
    net_value REAL,
    quantity REAL,
    stock REAL,
    mrp_date TEXT,
    req_av_date TEXT,
    req_delivery_date TEXT,
    mrp_controller TEXT
);
CREATE INDEX IF NOT EXISTS idx_requirements_controller ON requirements(mrp_controller);
CREATE INDEX IF NOT EXISTS idx_requirements_material ON requirements(material);
CREATE INDEX IF NOT EXISTS idx_warehouse_stock_material ON warehouse_stock(material);
CREATE INDEX IF NOT EXISTS idx_materials_loop ON materials(loop_num);
CREATE TABLE IF NOT EXISTS planning_settings (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS material_allocation (
    month TEXT NOT NULL,
    material TEXT NOT NULL,
    family TEXT,
    mrp_controller TEXT,
    machine_id INTEGER,
    loop_num INTEGER,
    nominal_size INTEGER,
    need REAL,
    load_minutes REAL,
    reason TEXT,
    PRIMARY KEY (month, material)
);
CREATE TABLE IF NOT EXISTS material_machines (
    month TEXT NOT NULL,
    material TEXT NOT NULL,
    machine_id INTEGER NOT NULL,
    loop_num INTEGER,
    share REAL,
    need REAL,
    load_minutes REAL,
    PRIMARY KEY (month, material, machine_id)
);
CREATE TABLE IF NOT EXISTS material_cycle_times (
    material TEXT NOT NULL,
    machine_id INTEGER NOT NULL,
    cycle_time REAL NOT NULL,
    PRIMARY KEY (material, machine_id)
);
CREATE TABLE IF NOT EXISTS allocation_runs (
    month TEXT PRIMARY KEY,
    fingerprint TEXT,
    at TEXT,
    summary TEXT
);
CREATE TABLE IF NOT EXISTS devices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    description TEXT,
    family TEXT NOT NULL,
    nominal_size INTEGER NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    active INTEGER NOT NULL DEFAULT 1,
    updated_at TEXT
);
CREATE TABLE IF NOT EXISTS device_machines (
    device_id INTEGER NOT NULL,
    machine_id INTEGER NOT NULL,
    PRIMARY KEY (device_id, machine_id)
);
CREATE TABLE IF NOT EXISTS npk_rules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    family TEXT NOT NULL,
    nominal_size INTEGER NOT NULL DEFAULT 0,
    subcategory TEXT NOT NULL DEFAULT '',
    npk INTEGER NOT NULL,
    lot_size INTEGER NOT NULL,
    updated_at TEXT,
    UNIQUE (family, nominal_size, subcategory)
);
CREATE TABLE IF NOT EXISTS machine_subcategories (
    machine_id INTEGER NOT NULL,
    subcategory TEXT NOT NULL,
    PRIMARY KEY (machine_id, subcategory)
);
CREATE TABLE IF NOT EXISTS machine_nominal_sizes (
    machine_id INTEGER NOT NULL, nominal_size INTEGER NOT NULL, PRIMARY KEY (machine_id, nominal_size));
CREATE TABLE IF NOT EXISTS machine_setup_times (
    machine_id INTEGER NOT NULL, from_size INTEGER NOT NULL, to_size INTEGER NOT NULL, minutes REAL NOT NULL,
    PRIMARY KEY (machine_id, from_size, to_size));
CREATE TABLE IF NOT EXISTS needs_families (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    page_key TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    layout TEXT NOT NULL,
    material_family TEXT NOT NULL DEFAULT '',
    disc_series TEXT NOT NULL DEFAULT '',
    supply_area TEXT NOT NULL DEFAULT '',
    area_scope TEXT NOT NULL DEFAULT 'row',
    sort_order INTEGER NOT NULL DEFAULT 0,
    builtin INTEGER NOT NULL DEFAULT 0,
    active INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS needs_family_groups (
    family_id INTEGER NOT NULL,
    group_id INTEGER NOT NULL,
    PRIMARY KEY (family_id, group_id)
);
CREATE TABLE IF NOT EXISTS family_board (
    family TEXT NOT NULL, month TEXT NOT NULL, layout TEXT NOT NULL,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (family, month)
);
CREATE TABLE IF NOT EXISTS schedule_done (
    controller TEXT NOT NULL, material TEXT NOT NULL, need_date TEXT NOT NULL, type TEXT NOT NULL,
    quantity INTEGER, done_at TEXT,
    PRIMARY KEY (controller, material, need_date, type)
);
CREATE TABLE IF NOT EXISTS schedule_notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    material TEXT NOT NULL, need_date TEXT NOT NULL, line_type TEXT NOT NULL DEFAULT '',
    controller TEXT NOT NULL DEFAULT '', reason TEXT NOT NULL DEFAULT '', body TEXT NOT NULL,
    created_at TEXT NOT NULL, updated_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_schedule_notes_line ON schedule_notes(material, need_date);
CREATE TABLE IF NOT EXISTS production_boxes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    serial TEXT NOT NULL UNIQUE,
    controller TEXT NOT NULL, material TEXT NOT NULL, description TEXT NOT NULL DEFAULT '',
    quantity INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'open',
    created_at TEXT NOT NULL, received_at TEXT, cancelled_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_production_boxes_controller ON production_boxes(controller, status);
CREATE INDEX IF NOT EXISTS idx_production_boxes_status ON production_boxes(status);
CREATE TABLE IF NOT EXISTS production_box_lines (
    box_id INTEGER NOT NULL, need_date TEXT NOT NULL, line_type TEXT NOT NULL, quantity INTEGER NOT NULL,
    PRIMARY KEY (box_id, need_date, line_type)
);
CREATE TABLE IF NOT EXISTS production_box_items (
    box_id INTEGER NOT NULL, material TEXT NOT NULL, description TEXT NOT NULL DEFAULT '',
    need_date TEXT NOT NULL, line_type TEXT NOT NULL, quantity INTEGER NOT NULL,
    PRIMARY KEY (box_id, material, need_date, line_type)
);
CREATE TABLE IF NOT EXISTS production_box_notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    box_id INTEGER NOT NULL, body TEXT NOT NULL,
    created_at TEXT NOT NULL, updated_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_production_box_notes_box ON production_box_notes(box_id);
CREATE TABLE IF NOT EXISTS production_box_serials (
    name TEXT PRIMARY KEY,
    last_number INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS stock_limits (
    material TEXT PRIMARY KEY,
    min_qty REAL,
    max_qty REAL,
    safety_qty REAL
);
CREATE TABLE IF NOT EXISTS import_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL,
    file_name TEXT,
    rows INTEGER DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'ok',
    message TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_import_log_kind ON import_log(kind, id);
CREATE TABLE IF NOT EXISTS import_jobs (
    id TEXT PRIMARY KEY,
    state TEXT NOT NULL,
    payload TEXT,
    updated_at TEXT
);
CREATE TABLE IF NOT EXISTS sap_pkhd (
    pknum TEXT PRIMARY KEY,
    matnr TEXT, werks TEXT, prvbe TEXT, behaz REAL DEFAULT 0, behmg REAL DEFAULT 0, rgver TEXT, pkste TEXT, rksta TEXT,
    lgnum TEXT, lgtyp TEXT, lgpla TEXT, meins TEXT, kwbzd REAL, anzlt REAL, kcsaf REAL, kccon REAL, pkrmg REAL,
    pkfmg REAL, alsmg REAL, pintvd REAL, knfzd REAL, kwtzd REAL, kitzd REAL, kdmbuf REAL, kspbuf REAL
);
CREATE INDEX IF NOT EXISTS idx_sap_pkhd_matnr ON sap_pkhd(matnr);
CREATE TABLE IF NOT EXISTS sap_pkps (
    pkkey TEXT PRIMARY KEY,
    pknum TEXT NOT NULL, pkpos TEXT, pkbst TEXT, pkimg REAL, saedt TEXT, saeuz TEXT, aufnr TEXT, spkkz TEXT,
    pkbmg REAL, pkbsa TEXT
);
CREATE INDEX IF NOT EXISTS idx_sap_pkps_pknum ON sap_pkps(pknum);
"""

ROUTING = """
CREATE TABLE IF NOT EXISTS work_center_details (id TEXT PRIMARY KEY, raw_json TEXT);
CREATE TABLE IF NOT EXISTS sap_import_log (
    sap_table TEXT PRIMARY KEY, file_name TEXT, rows INTEGER, imported_at TEXT);
CREATE TABLE IF NOT EXISTS bom_links (
    parent_material TEXT, plant TEXT, group_no TEXT, group_counter TEXT, operation_no TEXT,
    work_center_id TEXT, work_center TEXT, component TEXT, quantity REAL, unit TEXT, bom_no TEXT, item_no TEXT,
    source TEXT);
CREATE TABLE IF NOT EXISTS material_operations (
    material TEXT, plant TEXT, group_no TEXT, group_counter TEXT, sequence TEXT, node TEXT, op_no TEXT,
    control_key TEXT, work_center_id TEXT, work_center TEXT, description TEXT, description2 TEXT, unit TEXT,
    base_qty REAL, std_value_1 REAL, std_unit_1 TEXT, std_value_2 REAL, std_unit_2 TEXT,
    std_value_3 REAL, std_unit_3 TEXT);
CREATE TABLE IF NOT EXISTS material_routings (
    material TEXT, plant TEXT, group_no TEXT, group_counter TEXT, description TEXT, status TEXT, usage TEXT,
    lot_size_from REAL, lot_size_to REAL, unit TEXT, valid_from TEXT);
CREATE TABLE IF NOT EXISTS bom_build (id INTEGER PRIMARY KEY CHECK (id = 1), as_of TEXT, built_at TEXT,
    links INTEGER, operations INTEGER, materials INTEGER);
CREATE INDEX IF NOT EXISTS idx_bom_links_parent ON bom_links(parent_material);
CREATE INDEX IF NOT EXISTS idx_bom_links_component ON bom_links(component);
CREATE INDEX IF NOT EXISTS idx_bom_links_wc ON bom_links(work_center_id);
CREATE INDEX IF NOT EXISTS idx_mat_ops_material ON material_operations(material);
CREATE INDEX IF NOT EXISTS idx_mat_ops_wc ON material_operations(work_center_id);
CREATE INDEX IF NOT EXISTS idx_mat_routings_material ON material_routings(material);
CREATE INDEX IF NOT EXISTS idx_work_centers_id ON work_centers(id);
CREATE TABLE IF NOT EXISTS material_nominal_size (
    material TEXT PRIMARY KEY, nominal_size INTEGER, source TEXT, from_material TEXT);
CREATE UNIQUE INDEX IF NOT EXISTS idx_material_descriptions ON material_descriptions(material);
CREATE INDEX IF NOT EXISTS idx_sap_t001l ON sap_t001l(plant, storage_location);
CREATE INDEX IF NOT EXISTS idx_sap_pvbe ON sap_pvbe(plant, supply_area);
CREATE INDEX IF NOT EXISTS idx_sap_mast ON sap_mast(material);
CREATE TABLE IF NOT EXISTS material_supply_area (
    material TEXT NOT NULL, supply_area TEXT NOT NULL, category TEXT NOT NULL DEFAULT '', cycles INTEGER DEFAULT 0,
    PRIMARY KEY (material, supply_area, category));
CREATE INDEX IF NOT EXISTS idx_material_supply_area_area ON material_supply_area(supply_area);
"""


def seed_holidays(conn, year):
    if conn.execute("SELECT 1 FROM holidays WHERE date LIKE ? LIMIT 1", (f"{year}-%",)).fetchone():
        return
    conn.executemany("INSERT OR IGNORE INTO holidays (date, description, type) VALUES (?, ?, 'National')",
                     [(f"{year}-{day}", name) for day, name in DEFAULT_HOLIDAYS])


def seed_needs_families(conn):
    for n, (key, name, layout, family, series, area) in enumerate(needs_family_rules.BUILTIN):
        conn.execute("INSERT OR IGNORE INTO needs_families (page_key, name, layout, material_family, disc_series, "
                     "supply_area, area_scope, sort_order, builtin, active) VALUES (?, ?, ?, ?, ?, ?, 'row', ?, 1, 1)",
                     (key, name, layout, family, series, area, (n + 1) * 10))


def copy_box_lines(conn):
    conn.execute("INSERT OR IGNORE INTO production_box_items (box_id, material, description, need_date, line_type, "
                 "quantity) SELECT l.box_id, b.material, b.description, l.need_date, l.line_type, l.quantity "
                 "FROM production_box_lines l JOIN production_boxes b ON b.id = l.box_id WHERE NOT EXISTS "
                 "(SELECT 1 FROM production_box_items i WHERE i.box_id = l.box_id)")


def columns(conn, table):
    return {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}


def add_columns(conn):
    for table, column, statement in ADDED_COLUMNS:
        if column not in columns(conn, table):
            conn.execute(statement)
    for statement in RETIRED_FAMILIES:
        conn.execute(statement)


def forget_people(conn):
    for statement in LEGACY_TABLES:
        conn.execute(statement)
    present = {table: columns(conn, table) for table in {table for table, _column, _sql in PERSONAL_COLUMNS}}
    for table, column, statement in PERSONAL_COLUMNS:
        if column in present[table]:
            conn.execute(statement)
    found = sap_tables.details_without_users(conn.execute("SELECT id, raw_json FROM work_center_details").fetchall())
    if found:
        conn.executemany("UPDATE work_center_details SET raw_json = ? WHERE id = ?", found)


def ensure(conn, year):
    conn.executescript(CORE)
    conn.executescript(sap_tables.table_ddl())
    conn.executescript(ROUTING)
    add_columns(conn)
    seed_holidays(conn, year)
    seed_needs_families(conn)
    copy_box_lines(conn)
    forget_people(conn)
