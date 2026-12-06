from types import MappingProxyType

from relowisa_shared.spreadsheets.spec import TemplateSpec

SAP_KINDS = MappingProxyType(
    {f"sap_{t.lower()}": t for t in ("STPO", "MAST", "MAPL", "PLKO", "PLAS", "PLMZ", "PLPO", "CRHD", "MAKT", "T001L", "PVBE")}
)
PRODUCTION_KINDS = ("confirmations", "process_goals", "oee_history")
SAP_EXAMPLES = MappingProxyType(
    {
        "CRHD": MappingProxyType(
            {
                "OBJTY": "A",
                "OBJID": "10000001",
                "BEGDA": "2000-01-01",
                "ENDDA": "9999-12-31",
                "ARBPL": "MAE-0001",
                "WERKS": "1000",
                "VERWE": "0007",
            }
        ),
        "MAPL": MappingProxyType(
            {
                "MATNR": "R000000001",
                "WERKS": "1000",
                "PLNTY": "N",
                "PLNNR": "50000001",
                "PLNAL": "01",
                "ZAEHL": "1",
                "DATUV": "2020-01-01",
            }
        ),
        "PLKO": MappingProxyType(
            {
                "PLNTY": "N",
                "PLNNR": "50000001",
                "PLNAL": "01",
                "ZAEHL": "1",
                "DATUV": "2020-01-01",
                "KTEXT": "EXAMPLE ROUTING",
                "WERKS": "1000",
                "VERWE": "1",
                "STATU": "4",
                "LOSVN": "1",
                "LOSBS": "99999",
                "PLNME": "ST",
            }
        ),
        "PLAS": MappingProxyType(
            {
                "PLNTY": "N",
                "PLNNR": "50000001",
                "PLNAL": "01",
                "PLNFL": "000000",
                "PLNKN": "00000001",
                "ZAEHL": "1",
                "DATUV": "2020-01-01",
            }
        ),
        "PLPO": MappingProxyType(
            {
                "PLNTY": "N",
                "PLNNR": "50000001",
                "PLNKN": "00000001",
                "ZAEHL": "1",
                "DATUV": "2020-01-01",
                "VORNR": "0010",
                "STEUS": "PP01",
                "ARBID": "10000001",
                "WERKS": "1000",
                "LTXA1": "TURNING",
                "MEINH": "MIN",
                "BMSCH": "1",
                "VGW01": "1.5",
                "VGE01": "MIN",
            }
        ),
        "PLMZ": MappingProxyType(
            {
                "PLNTY": "N",
                "PLNNR": "50000001",
                "PLNKN": "00000001",
                "ZAEHL": "1",
                "DATUV": "2020-01-01",
                "PLNAL": "01",
                "ZUONR": "1",
                "STLTY": "M",
                "STLNR": "00000100",
                "STLAL": "01",
                "STLKN": "00000010",
                "WERK_STL": "1000",
            }
        ),
        "STPO": MappingProxyType(
            {
                "STLTY": "M",
                "STLNR": "00000100",
                "STLKN": "00000010",
                "STPOZ": "1",
                "DATUV": "2020-01-01",
                "IDNRK": "R000000002",
                "POSTP": "L",
                "POSNR": "0010",
                "MEINS": "ST",
                "MENGE": "1",
            }
        ),
        "MAST": MappingProxyType({"MATNR": "R000000001", "WERKS": "1000", "STLAN": "1", "STLNR": "00000100", "STLAL": "01"}),
        "MAKT": MappingProxyType(
            {"MATNR": "R000000001", "SPRAS": "PT", "MAKTX": "EXAMPLE CYLINDER", "MAKTG": "EXAMPLE CYLINDER"}
        ),
        "T001L": MappingProxyType({"WERKS": "1000", "LGORT": "2050", "LGOBE": "Gen Processes", "DISKZ": ""}),
        "PVBE": MappingProxyType(
            {
                "WERKS": "1000",
                "PRVBE": "PSA_G3A",
                "LGORT": "2050",
                "RGVER": "L15",
                "Denominação SupM": "MAP - Usi. Mole Discos A10",
            }
        ),
    }
)
SAP_REQUIRED = MappingProxyType(
    {
        "CRHD": "OBJID, ARBPL",
        "MAPL": "MATNR, PLNNR, PLNAL",
        "PLKO": "KTEXT, STATU",
        "PLAS": "PLNNR, PLNAL, PLNKN, PLNFL",
        "PLPO": "VORNR, ARBID",
        "PLMZ": "STLNR, PLNKN, ZUONR",
        "STPO": "STLNR, STLKN, IDNRK",
        "MAST": "MATNR, STLNR, STLAL",
        "MAKT": "MATNR, SPRAS, MAKTX",
        "T001L": "WERKS, LGORT, LGOBE",
        "PVBE": "WERKS, PRVBE, LGORT, RGVER, Denominação SupM",
    }
)
SAP_NOTES = MappingProxyType(
    {
        "MAST": "Material to BoM number (STLNR), for the materials that have NO routing (the 'R' disc, a treated or pre-machined part): the BoM of a material with routing already comes from the routings. The BoM items come from the STPO, so load the COMPLETE STPO (all the BoMs, not only the ones of the routings). Replaces the previous MAST; the BoM is rebuilt when the other tables are loaded.",
        "MAKT": "One row per material and language (SPRAS). The Portuguese text (PT) becomes the description of the material; English, Spanish and German are only used when a material has no Portuguese text. This sheet is merged: new materials are added and existing texts are updated.",
        "T001L": "Storage locations of the plants. The name (LGOBE) is shown wherever a storage location is shown.",
        "PVBE": "Production supply areas, the AAP. The text of the area is the first column named Denominação SupM; the AAP of each material comes from the PKHD.",
        "CRHD": "Work centers. OBJID links the work center to the operations (PLPO.ARBID).",
    }
)
GENERIC_SAP_NOTE = "Full extract of the SAP table, one row per record. Each load replaces the previous load of this table."
HEADER_NOTE = (
    "The file is recognised by its column headers, so keep the SAP field names (MATNR, PLNNR, …). "
    "A file of another table is refused."
)
SPECS = MappingProxyType(
    {
        "requirements": TemplateSpec(
            "Requirements (MD04)",
            (
                "Material",
                "Texto breve de material",
                "Data rem./fim base",
                "Criado em",
                "ReqDlvDate(Item)",
                "Data",
                "Ctg.conf.pedido",
                "Elemento MRP",
                "Dados para elemento MRP",
                "Entrada/Necess.",
                "Data início/liberação",
                "Mensagem de exceção",
                "Depósito",
                "Purchasing group",
                "Nome do cliente",
                "MRP controller",
            ),
            (
                "R000000001",
                "EXAMPLE CYLINDER",
                "2026-11-05",
                "",
                "",
                "2026-11-05",
                "",
                "NecDep",
                "Customer order 0000000001",
                -100,
                "",
                "",
                "2050",
                "I24",
                "Customer A",
                "L01",
            ),
            "Material, Elemento MRP, Entrada/Necess., Data rem./fim base, MRP controller",
            (
                "The layout of the export of the SAP MD04 list. A load by an administrator replaces ALL the requirements; a load by a department replaces only the lines of its MRP controllers. Signs are removed: every quantity is stored as a positive number.",
                "The demand uses the MRP elements ResOrd, NecDep, SolCnt, OrdCli, SolOpl and PrgRem. The date of a line is the column Data rem./fim base.",
                "Used: Material, Texto breve de material, Data rem./fim base, ReqDlvDate(Item), Elemento MRP, Dados para elemento MRP, Entrada/Necess., Nome do cliente and MRP controller. The other columns of the export can stay in the file: they are ignored.",
                "Dates can be real Excel dates, 2026-11-05 (year first), 05/11/2026 or 05.11.2026 (day first). The total line without a material at the top of the export is skipped. The English headers (Receipt/Requirement, MRP element, MRP date…) are accepted too.",
            ),
        ),
        "stock": TemplateSpec(
            "Warehouse stock",
            ("LGNUM", "LQNUM", "MATNR", "WERKS", "LGORT", "CHARG", "BESTQ", "GESME", "VERME", "MEINS", "LGTYP", "LGPLA"),
            ("001", "0000000001", "R000000001", "1000", "0001", "", "", 120, 120, "ST", "001", "A-01-01"),
            "MATNR, LGORT, VERME",
            (
                "A load by an administrator replaces ALL the stock; a load by a department replaces only the stock of its materials (by family, or by MRP controller). LQNUM is the key of the row; when the whole column is empty the rows are numbered.",
                "The English names (Material, Storage location, Available qty…) are accepted too.",
            ),
        ),
        "material_attributes": TemplateSpec(
            "Material attributes",
            (
                "material",
                "description",
                "mrp_controller",
                "family",
                "tn",
                "cycle_time",
                "machine_code",
                "machined_stock",
                "treated_stock",
                "pieces_per_cart",
                "lot_size",
            ),
            ("R000000001", "EXAMPLE CYLINDER", "L01", "CYLINDERS", "TN1", 1.5, "MAE-0001", 0, 0, 10, 20),
            "all columns",
            (
                "For what the requirements do not contain: cycle time, pieces per cart, lot size, family, TN and machine.",
                "Demand is never imported here. Existing materials (same code) are updated, new ones are created; you review the rows before anything is saved.",
                "family: the code or the name of a family registered in Departments (empty: the department of the MRP controller). machine_code must be a registered machine.",
            ),
        ),
        "cycle_times": TemplateSpec(
            "Cycle times",
            ("Material", "TC", "MAE"),
            ("R000000001", 1.5, ""),
            "Material, TC and, optionally, MAE",
            (
                "TC is the cycle time in minutes per piece (a decimal comma is accepted).",
                "Without MAE the row sets the cycle time of the material; with MAE it sets the cycle time of the material on that machine, and a material with cycle times per MAE runs only on those machines.",
                "Existing materials are updated; codes that are not registered yet are created.",
            ),
        ),
        "stock_limits": TemplateSpec(
            "Minimum and maximum stock",
            ("Material Number", "Mínimo", "Máximo", "Estoque de Segurança"),
            ("R000000001", 50, 200, 20),
            "Material Number and Mínimo/Máximo (or the safety stock)",
            (
                "Each load replaces the previous limits.",
                "The minimum and maximum are those of the control point of each family on the Requirements pages.",
            ),
        ),
        "pkhd": TemplateSpec(
            "SAP PKHD",
            ("PKNUM", "MATNR", "WERKS", "PRVBE", "BEHAZ", "BEHMG", "RGVER", "PKSTE", "RKSTA"),
            ("0000000001", "R000000001", "1000", "CIL01", 4, 50, "001", "0001", "K"),
            "PKNUM, MATNR, BEHAZ, BEHMG",
            (
                "Extract of the SAP table PKHD (control cycles). The kanban cycles (RKSTA K or I) feed the comparison of the kanbans; every cycle gives the AAP (PRVBE) of its material.",
                "BEHAZ is the number of kanbans and BEHMG the pieces per kanban. Each load replaces the cycles of the materials of your family (the administrator replaces all).",
            ),
        ),
        "pkps": TemplateSpec(
            "SAP PKPS",
            ("PKKEY", "PKNUM", "PKPOS", "PKBST", "PKIMG", "SAEDT", "AUFNR", "SPKKZ"),
            ("0000000001-0001", "0000000001", "0001", "5", 50, "2026-10-01", "", ""),
            "PKNUM, PKPOS, PKBST",
            (
                "Extract of the SAP table PKPS (kanban containers). PKBST is the status: 1 waiting, 2 empty, 3 in process, 4 in transit, 5 full, 6 in use, 9 incorrect.",
                "Load PKHD first: only the containers of loaded cycles of your family are kept.",
            ),
        ),
    }
)
KINDS = tuple(SAP_KINDS) + tuple(SPECS)
