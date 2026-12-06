import json
import re
from types import MappingProxyType

SAP_TABLES = ("CRHD", "MAPL", "PLKO", "PLAS", "PLPO", "PLMZ", "STPO", "MAST", "MAKT", "T001L", "PVBE")
TABLE_ALIASES = MappingProxyType({"MARA": "MAKT"})

USER_FIELD = re.compile(r"^(?:AENAM|ERNAM|ANNAM|USNAM|UNAME|VERAN)", re.I)

MARA_TEXT_ALIASES = ("MAKTX", "TEXTO BREVE DE MATERIAL", "TEXTO BREVE", "MATERIAL DESCRIPTION", "MATERIAL SHORT TEXT",
                     "SHORT TEXT", "DESCRIPTION", "DESCRIÇÃO", "DESCRICAO")

STANDARD_VALUES = tuple((f"std_value_{i}", f"VGW0{i}", "n") for i in range(1, 7))
STANDARD_UNITS = tuple((f"std_unit_{i}", f"VGE0{i}", "s") for i in range(1, 7))
ACTIVITY_TYPES = tuple((f"activity_type_{i}", f"LAR0{i}", "s") for i in range(1, 7))

TABLES = MappingProxyType({
    "CRHD": ("work_centers", (
        ("object_type", "OBJTY", "s"), ("id", "OBJID", "s"), ("valid_from", "BEGDA", "d"), ("valid_to", "ENDDA", "d"),
        ("code", "ARBPL", "s"), ("plant", "WERKS", "s"), ("usage", "VERWE", "s"), ("deletion_flag", "LVORM", "s"),
        ("capacity_id", "KAPID", "s"), ("std_value_key", "VGWTS", "s"),
        ("location_group", "ORTGR", "s"), ("usage_profile", "PLANV", "s"), ("sort_field", "SORTB", "s"),
    )),
    "MAPL": ("material_task_lists", (
        ("material", "MATNR", "s"), ("plant", "WERKS", "s"), ("task_type", "PLNTY", "s"), ("group_no", "PLNNR", "s"),
        ("group_counter", "PLNAL", "s"), ("counter", "ZAEHL", "n"), ("valid_from", "DATUV", "d"),
        ("deletion_flag", "LOEKZ", "s"),
    )),
    "PLKO": ("task_list_headers", (
        ("task_type", "PLNTY", "s"), ("group_no", "PLNNR", "s"), ("group_counter", "PLNAL", "s"),
        ("counter", "ZAEHL", "n"), ("valid_from", "DATUV", "d"), ("deletion_flag", "LOEKZ", "s"),
        ("description", "KTEXT", "s"), ("plant", "WERKS", "s"), ("usage", "VERWE", "s"), ("status", "STATU", "s"),
        ("lot_size_from", "LOSVN", "n"), ("lot_size_to", "LOSBS", "n"), ("unit", "PLNME", "s"),
    )),
    "PLAS": ("task_list_nodes", (
        ("task_type", "PLNTY", "s"), ("group_no", "PLNNR", "s"), ("group_counter", "PLNAL", "s"),
        ("sequence", "PLNFL", "s"), ("node", "PLNKN", "s"), ("counter", "ZAEHL", "n"), ("valid_from", "DATUV", "d"),
        ("deletion_flag", "LOEKZ", "s"),
    )),
    "PLPO": ("operations", (
        ("task_type", "PLNTY", "s"), ("group_no", "PLNNR", "s"), ("node", "PLNKN", "s"), ("counter", "ZAEHL", "n"),
        ("valid_from", "DATUV", "d"), ("deletion_flag", "LOEKZ", "s"), ("op_no", "VORNR", "s"),
        ("control_key", "STEUS", "s"), ("work_center_id", "ARBID", "s"), ("plant", "WERKS", "s"),
        ("description", "LTXA1", "s"), ("description2", "LTXA2", "s"), ("unit", "MEINH", "s"),
        ("base_qty", "BMSCH", "n"),
    ) + STANDARD_VALUES + STANDARD_UNITS + ACTIVITY_TYPES),
    "PLMZ": ("operation_components", (
        ("task_type", "PLNTY", "s"), ("group_no", "PLNNR", "s"), ("node", "PLNKN", "s"), ("counter", "ZAEHL", "n"),
        ("valid_from", "DATUV", "d"), ("deletion_flag", "LOEKZ", "s"), ("group_counter", "PLNAL", "s"),
        ("bom_type", "STLTY", "s"), ("bom_no", "STLNR", "s"), ("bom_alt", "STLAL", "s"),
        ("bom_item_node", "STLKN", "s"), ("bom_plant", "WERK_STL", "s"),
    )),
    "MAKT": ("material_descriptions", (("material", "MATNR", "s"), ("description", "MAKTX", "s"))),
    "T001L": ("sap_t001l", (("plant", "WERKS", "s"), ("storage_location", "LGORT", "s"), ("name", "LGOBE", "s"),
                            ("exclude_flag", "DISKZ", "s"))),
    "PVBE": ("sap_pvbe", (("plant", "WERKS", "s"), ("supply_area", "PRVBE", "s"), ("storage_location", "LGORT", "s"),
                          ("mrp_controller", "RGVER", "s"), ("description", "PVBET", "s"))),
    "MAST": ("sap_mast", (("material", "MATNR", "s"), ("plant", "WERKS", "s"), ("usage", "STLAN", "s"),
                          ("bom_no", "STLNR", "s"), ("alt", "STLAL", "s"))),
    "STPO": ("bom_items", (
        ("bom_type", "STLTY", "s"), ("bom_no", "STLNR", "s"), ("item_node", "STLKN", "s"), ("counter", "STPOZ", "n"),
        ("valid_from", "DATUV", "d"), ("change_no", "AENNR", "s"), ("component", "IDNRK", "s"),
        ("item_category", "POSTP", "s"), ("item_no", "POSNR", "s"), ("unit", "MEINS", "s"),
        ("quantity", "MENGE", "n"), ("text", "POTX1", "s"), ("text2", "POTX2", "s"),
    )),
})

DETECT = (
    ("CRHD", frozenset({"ARBPL", "OBJID"})), ("PLPO", frozenset({"VORNR", "ARBID"})),
    ("PLKO", frozenset({"KTEXT", "STATU"})), ("MAPL", frozenset({"MATNR", "PLNNR", "PLNAL"})),
    ("PLMZ", frozenset({"STLNR", "PLNKN", "ZUONR"})), ("STPO", frozenset({"STLNR", "STLKN", "IDNRK"})),
    ("MAST", frozenset({"MATNR", "STLNR", "STLAL"})), ("PLAS", frozenset({"PLNNR", "PLNAL", "PLNKN", "PLNFL"})),
    ("T001L", frozenset({"LGORT", "LGOBE"})), ("PVBE", frozenset({"PRVBE", "LGORT", "RGVER"})),
    ("MAKT", frozenset({"MATNR", "SPRAS", "MAKTX"})),
)
PVBE_TEXT_ALIASES = ("PVBET", "DENOMINACAO SUPM", "DENOMINACAO", "DESCRICAO", "DESCRIPTION", "BEZEICHNUNG", "TEXT",
                     "NAME")
MAKT_LANGUAGES = (("PT", "P", "POR", "PT-BR", "PTBR"), ("EN", "E", "ENG"), ("ES", "S", "SPA"), ("DE", "D", "GER", "DEU"))
LABELS = MappingProxyType({
    "CRHD": "Work centers", "MAPL": "Material → routing", "PLKO": "Routing headers", "PLAS": "Routing operations (nodes)",
    "PLPO": "Operations", "PLMZ": "Component allocation", "STPO": "BoM items", "MAKT": "Material descriptions",
    "MAST": "Material → BoM", "T001L": "Storage locations", "PVBE": "Production supply areas (AAP)",
})
REQUIRED_FOR_BOM = ("MAPL", "PLKO", "PLAS", "PLMZ", "STPO")
REBUILD_TRIGGERS = REQUIRED_FOR_BOM + ("CRHD", "PLPO", "MAST")
KEY_COLUMNS = frozenset({"MATNR", "PLNNR", "STLNR", "IDNRK", "ARBPL", "OBJID", "PLNKN", "VORNR", "MAKTX", "LGORT",
                         "PRVBE"})
STATUS_LABELS = MappingProxyType({"1": "Created", "2": "Released for order", "3": "Released (general)",
                                  "4": "Released", "5": "Blocked", "6": "Released (restricted)"})
LINK_COLUMNS = ("parent_material", "plant", "group_no", "group_counter", "operation_no", "work_center_id",
                "work_center", "component", "quantity", "unit", "bom_no", "item_no", "source")
OPERATION_COLUMNS = ("material", "plant", "group_no", "group_counter", "sequence", "node", "op_no", "control_key",
                     "work_center_id", "work_center", "description", "description2", "unit", "base_qty",
                     "std_value_1", "std_unit_1", "std_value_2", "std_unit_2", "std_value_3", "std_unit_3")
ROUTING_COLUMNS = ("material", "plant", "group_no", "group_counter", "description", "status", "usage",
                   "lot_size_from", "lot_size_to", "unit", "valid_from")


def canonical(table):
    table = str(table or "").strip().upper()
    return TABLE_ALIASES.get(table, table)


def database_table(table):
    return TABLES[canonical(table)][0]


def column_names(table):
    return tuple(column for column, _sap, _kind in TABLES[canonical(table)][1])


def table_ddl():
    blocks = []
    for name, columns in TABLES.values():
        body = ",\n    ".join(f"{column} {'REAL' if kind == 'n' else 'TEXT'}" for column, _sap, kind in columns)
        blocks.append(f"CREATE TABLE IF NOT EXISTS {name} (\n    {body}\n);")
    return "\n".join(blocks)


def without_user_fields(record):
    return {key: value for key, value in record.items() if not USER_FIELD.match(str(key).strip())}


def details_without_users(rows):
    changed = []
    for center_id, text in rows:
        try:
            record = json.loads(text or "{}")
        except ValueError:
            continue
        if not isinstance(record, dict):
            continue
        kept = without_user_fields(record)
        if len(kept) != len(record):
            changed.append((json.dumps(kept, ensure_ascii=False), center_id))
    return changed
