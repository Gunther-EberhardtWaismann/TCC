from relowisa_shared.platform import ADMIN_GROUP, GROUP_FAMILY_MAP, OPERATOR_GROUP, SEED_DEPARTMENT, SEED_FAMILIES

SCHEMA = """
CREATE TABLE IF NOT EXISTS plants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT,
    active INTEGER NOT NULL DEFAULT 1,
    timezone TEXT
);
CREATE TABLE IF NOT EXISTS app_groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    entra_id TEXT,
    superadmin INTEGER NOT NULL DEFAULT 0,
    operator INTEGER NOT NULL DEFAULT 0,
    families TEXT NOT NULL DEFAULT '',
    builtin INTEGER NOT NULL DEFAULT 0,
    active INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS plant_links (
    plant_id INTEGER NOT NULL,
    subject TEXT NOT NULL,
    PRIMARY KEY (plant_id, subject)
);
CREATE TABLE IF NOT EXISTS screen_grants (
    screen TEXT NOT NULL,
    subject TEXT NOT NULL,
    level TEXT NOT NULL,
    PRIMARY KEY (screen, subject)
);
CREATE TABLE IF NOT EXISTS filter_grants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    field TEXT NOT NULL,
    screen TEXT NOT NULL DEFAULT '',
    subject TEXT NOT NULL,
    allowed TEXT NOT NULL DEFAULT '[]',
    visible INTEGER NOT NULL DEFAULT 1,
    UNIQUE (field, screen, subject)
);
CREATE TABLE IF NOT EXISTS import_grants (
    kind TEXT PRIMARY KEY,
    group_ids TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS app_settings (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS directory_codes_seen (
    code TEXT PRIMARY KEY,
    seen_on TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plant_id INTEGER NOT NULL,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1,
    is_default INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS families (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    department_id INTEGER NOT NULL,
    sort_order INTEGER NOT NULL DEFAULT 0,
    active INTEGER NOT NULL DEFAULT 1
);
"""
CONTROLLERS = """CREATE TABLE IF NOT EXISTS mrp_controllers (
    code TEXT PRIMARY KEY,
    department_id INTEGER NOT NULL
)"""

DEFAULT_PLANT = ("SAMPLE-01", "")
TABLES = ("plants", "app_groups", "plant_links", "screen_grants", "filter_grants", "import_grants", "app_settings",
          "directory_codes_seen", "departments", "families", "mrp_controllers")
GROUP_COLUMNS = (("departments", "ALTER TABLE app_groups ADD COLUMN departments TEXT NOT NULL DEFAULT ''"),
                 ("all_families", "ALTER TABLE app_groups ADD COLUMN all_families INTEGER NOT NULL DEFAULT 0"))
PERSONAL_TABLES = ("app_users", "group_members", "directory_groups_seen", "chat_messages", "chat_members",
                   "chat_conversations")
PERSONAL_SETTINGS = ("admin.chat_months", "admin.chat_same_plant", "admin.chat_enabled", "admin.people_months",
                     "admin.oee_personal_months")


def builtin_groups():
    groups = [(ADMIN_GROUP, "Administrators: everything, including the administration.", 1, 0, "")]
    groups += [(name, "Manages the product family " + fam.title() + ".", 0, 0, fam)
               for name, fam in GROUP_FAMILY_MAP.items()]
    groups.append((OPERATOR_GROUP, "Operators: fill the OEE sheets.", 0, 1, ""))
    return groups


def columns(conn, table):
    return {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}


def existing_tables(conn):
    return {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}


def forget_people(conn):
    present = existing_tables(conn)
    if "directory_groups_seen" in present:
        conn.execute("INSERT OR IGNORE INTO directory_codes_seen (code, seen_on) "
                     "SELECT code, MAX(seen_on) FROM directory_groups_seen GROUP BY code")
    for table in PERSONAL_TABLES:
        if table in present:
            conn.execute(f"DROP TABLE {table}")
    conn.execute("DELETE FROM plant_links WHERE subject LIKE 'u:%'")
    conn.execute("DELETE FROM screen_grants WHERE subject LIKE 'u:%'")
    conn.execute("DELETE FROM filter_grants WHERE subject LIKE 'u:%'")
    conn.executemany("DELETE FROM app_settings WHERE key = ?", [(name,) for name in PERSONAL_SETTINGS])


def seed_departments(conn):
    if conn.execute("SELECT 1 FROM departments LIMIT 1").fetchone():
        return
    plant = conn.execute("SELECT value FROM app_settings WHERE key = 'admin.default_plant'").fetchone()
    plant_id = int(plant[0]) if plant and str(plant[0]).isdigit() else 0
    if not conn.execute("SELECT 1 FROM plants WHERE id = ?", (plant_id,)).fetchone():
        row = conn.execute("SELECT MIN(id) FROM plants").fetchone()
        plant_id = row[0] if row and row[0] else 0
    code, name = SEED_DEPARTMENT
    department_id = conn.execute("INSERT INTO departments (plant_id, code, name, is_default) VALUES (?, ?, ?, 1)",
                                 (plant_id, code, name)).lastrowid
    if not conn.execute("SELECT 1 FROM families LIMIT 1").fetchone():
        conn.executemany("INSERT INTO families (code, name, department_id, sort_order) VALUES (?, ?, ?, ?)",
                         [(fam, label, department_id, (n + 1) * 10) for n, (fam, label) in enumerate(SEED_FAMILIES)])
    conn.execute("UPDATE app_groups SET departments = ? WHERE superadmin = 0 AND departments = ''", (str(department_id),))


def ensure(conn):
    conn.executescript(SCHEMA)
    conn.execute(CONTROLLERS)
    if "department_id" not in columns(conn, "mrp_controllers"):
        conn.execute("DROP TABLE mrp_controllers")
        conn.execute(CONTROLLERS)
    forget_people(conn)
    if "timezone" not in columns(conn, "plants"):
        conn.execute("ALTER TABLE plants ADD COLUMN timezone TEXT")
    present = columns(conn, "app_groups")
    for column, statement in GROUP_COLUMNS:
        if column not in present:
            conn.execute(statement)
    if not conn.execute("SELECT 1 FROM plants LIMIT 1").fetchone():
        conn.execute("INSERT INTO plants (code, name) VALUES (?, ?)", DEFAULT_PLANT)
    for name, text, superadmin, operator, fams in builtin_groups():
        conn.execute("INSERT OR IGNORE INTO app_groups (name, description, superadmin, operator, families, builtin) "
                     "VALUES (?, ?, ?, ?, ?, 1)", (name, text, superadmin, operator, fams))
    conn.execute("UPDATE app_groups SET superadmin = 1, active = 1 WHERE name = ?", (ADMIN_GROUP,))
    seed_departments(conn)
    conn.execute("DELETE FROM app_settings WHERE key LIKE 'admin.bom_api%'")
    conn.commit()
