from types import MappingProxyType

FAMILY_IMPORTS = frozenset({"requirements", "stock", "cycle_times", "material_attributes", "pkhd", "pkps",
                            "confirmations", "process_goals"})
TABLE_ALIASES = MappingProxyType({"MARA": "MAKT"})

KINDS = (
    ("requirements", "Requirements (MD04)", "SAP MRP elements, demand and supply. Replaces the previous requirements and refreshes the demand of the materials. A family leader replaces only the materials of his family and what they are made of.", "/requirements", "form"),
    ("stock", "Warehouse stock (LQUA)", "SAP warehouse quants. Replaces the previous stock. A family leader replaces only the materials of his family and what they are made of.", "/stock", "form"),
    ("sap_stpo", "SAP STPO (BoM items)", "Components of the bill of materials. Replaces the previous STPO and rebuilds the BoM when every required table is loaded.", "/bom", "sap"),
    ("sap_mast", "SAP MAST (material to BoM)", "BoM number of each material, for the materials that have no routing (the 'R' disc, treated and pre-machined parts). The items come from the STPO, which has to be the complete one. Replaces the previous MAST and rebuilds the BoM.", "/bom", "sap"),
    ("sap_mapl", "SAP MAPL (material to routing)", "Link between each material and its routing. Replaces the previous MAPL.", "/bom", "sap"),
    ("sap_plko", "SAP PLKO (routing headers)", "Routing headers: text, status and lot size range. Replaces the previous PLKO.", "/bom", "sap"),
    ("sap_plas", "SAP PLAS (routing nodes)", "Operations nodes of the routings. Replaces the previous PLAS.", "/bom", "sap"),
    ("sap_plmz", "SAP PLMZ (component allocation)", "Allocation of the BoM items to the operations. Replaces the previous PLMZ.", "/bom", "sap"),
    ("sap_plpo", "SAP PLPO (operations)", "Operations with work center and standard values. Replaces the previous PLPO.", "/bom", "sap"),
    ("sap_crhd", "SAP CRHD (work centers)", "Work centers. Replaces the previous CRHD.", "/work-centers", "sap"),
    ("sap_makt", "SAP MAKT (descriptions)", "Material short texts in every language of SAP; the Portuguese text is the description of the material. Merged: new materials are added and existing texts are updated.", "/materials/missing-descriptions", "sap"),
    ("sap_t001l", "SAP T001L (storage locations)", "Storage locations of the plant: code and name. Replaces the previous T001L.", "/stock", "sap"),
    ("sap_pvbe", "SAP PVBE (production supply areas, AAP)", "The AAP of the plant: code, name, storage location and MRP controller. Replaces the previous PVBE. The AAP of each material comes from the PKHD.", "/materials", "sap"),
    ("material_attributes", "Material attributes", "Cycle time, pieces per cart, lot size, machine and loop of the materials, reviewed before saving.", "/materials", "review"),
    ("cycle_times", "Cycle times", "Sheet with the columns Material and TC (minutes per piece) and, optionally, MAE for the cycle time on a machine.", "/materials", "form"),
    ("stock_limits", "Minimum and maximum stock", "Minimum and maximum (and safety stock) of each material, used by the requirements indicators. Each load replaces the previous limits.", "/indicators/requirements", "form"),
    ("confirmations", "SAP confirmations (MSEG)", "Extract of the SAP table MSEG (MATNR, MENGE, BUDAT_MKPF ...): pieces confirmed in SAP per day and material; the machine comes from the OEE. The older workbook with MAE, data, partnumber and qtd_mseg is accepted too. Rows of the days loaded again are replaced. A family leader replaces only the machines of his family.", "/indicators/confirmations", "form"),
    ("pkhd", "SAP PKHD (kanban control cycles)", "Control cycles of SAP: number of kanbans (BEHAZ) and pieces per kanban (BEHMG) of each material, and the AAP (PRVBE) of every material. A family leader replaces only the materials of his family.", "/sap-kanbans", "form"),
    ("pkps", "SAP PKPS (kanban containers)", "The individual kanban containers and their status. Load PKHD first. A family leader replaces only the containers of his family.", "/sap-kanbans", "form"),
    ("oee_history", "OEE history (consolidated .db)", "Hourly OEE of the plant: one SQLite file (.db) per month, with the table oee_consolidado_unificado and the tables oee_consolidado_<machine> of the test benches and the assembly. Loading a month again deletes the previous load of that month and keeps the new one.", "/indicators", "form"),
    ("process_goals", "Daily goals per process", "Daily goal of pieces of each area (process), as the workbook Metas MAP - Power BI: Data and one column per area, each column matched to its area by its words (the workbook METAS, with Data, Processo and Meta diária, is accepted too). The same import as on Piece goals, where the goals of a month are also typed day by day. A family leader loads only the processes of his family.", "/oee/goals", "form"),
)
GROUPS = (
    ("SAP extracts", ("requirements", "stock")),
    ("SAP tables: bill of materials, routings and work centers", ("sap_stpo", "sap_mast", "sap_mapl", "sap_plko", "sap_plas", "sap_plmz", "sap_plpo", "sap_crhd")),
    ("SAP tables: descriptions, storage locations and supply areas (AAP)", ("sap_makt", "sap_t001l", "sap_pvbe")),
    ("Materials", ("material_attributes", "cycle_times")),
    ("Kanbans in SAP", ("pkhd", "pkps")),
    ("Indicators", ("confirmations", "oee_history", "process_goals")),
)
KIND_TITLES = MappingProxyType({**{k: t for k, t, *_ in KINDS}, "sap_tables": "SAP tables (earlier loads)",
                                 "sap_mara": "SAP MARA (earlier loads)"})


KIND_KEYS = tuple(k for k, *_ in KINDS)
SAP_KINDS = tuple(k for k in KIND_KEYS if k.startswith("sap_"))

IMPORT_PATHS = MappingProxyType({
    "/requirements/import": "requirements", "/stock/import": "stock",
    "/imports/cycle-times": "cycle_times", "/materials/cycle-times": "cycle_times",
    "/materials/import": "material_attributes", "/materials/import/preview": "material_attributes",
    "/imports/stock-limits": "stock_limits", "/imports/confirmations": "confirmations",
    "/imports/pkhd": "pkhd", "/imports/pkps": "pkps", "/imports/oee-history": "oee_history",
    "/imports/process-goals": "process_goals", "/oee/goals/import": "process_goals",
})


def sap_kind(table):
    table = str(table or "").strip().upper()
    return "sap_" + TABLE_ALIASES.get(table, table).lower()
