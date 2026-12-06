import os
import tempfile
from types import MappingProxyType

from relowisa_shared import db
from relowisa_shared.spreadsheets import TemplateSpec, build_workbook

GOAL_AREAS = ("Acabamento Discos A10", "Usinagem Discos A10", "Sequencial Discos A10", "Usinagem Carcaças",
              "Lapidadora Cilindros", "Usinagem Cilindros", "Serra Cilindros", "Retifica Eixos", "Usinagem Eixos",
              "Usinagem Placas", "Montagem A10", "Teste A10", "Montagem A2F", "Teste A2F")
HISTORY_DB_COLUMNS = (("id", "INTEGER PRIMARY KEY AUTOINCREMENT"), ("MAE", "TEXT"), ("Mes", "TEXT"), ("Dia", "INTEGER"),
                      ("Data", "TEXT"), ("Turno", "TEXT"), ("Hora", "TEXT"), ("Paradas_Programadas_min", "REAL"),
                      ("Tipo_PN", "TEXT"), ("Qtd_Peca_Boa", "REAL"), ("Qtd_Peca_Nao_Conforme", "REAL"),
                      ("TC_Ponderado_min", "REAL"), ("Obj_Pcs_Oee", "REAL"), ("Oee_Percentual", "REAL"),
                      ("Pcs_NC", "INTEGER"), ("Setup", "REAL"), ("Tecnicas", "REAL"), ("Organiz", "REAL"),
                      ("Performance", "TEXT"), ("Paradas_Programadas_Justificativa", "TEXT"),
                      ("Desvios_Tecnicos_Justificativa", "TEXT"), ("Ferramenta_Quebrada_Justificativa", "TEXT"),
                      ("Desvios_Organizacionais_Justificativa", "TEXT"), ("Obs", "TEXT"))
HISTORY_DB_EXAMPLE = (1, "1234", "ABR", 1, "2026-04-01", "Turno1", "06:00 - 07:00", 0, "R000000001", 50, 0, 1.0, 55,
                      0.91, 0, 0, 0, 0, "-9,1%", None, None, None, None, None)
HISTORY_DB_NOTES = (
    "Consolidated OEE of ONE month: one row per machine (MAE), day (Data, YYYY-MM-DD), hour slot (Hora, e.g. 06:00 - "
    "07:00) and part number (Tipo_PN). Required columns: MAE, Data, Hora, Tipo_PN, Qtd_Peca_Boa; the others are optional.",
    "The table oee_consolidado_unificado holds the machining. The test benches and the assembly come in tables "
    "oee_consolidado_<machine> (e.g. oee_consolidado_8060) with the same columns. A machine is read from one table only.",
    "Loading a month again deletes the previous load of that month and keeps the new one. A file with rows of two months "
    "is refused.",
    "Rows repeated exactly count once. Wide tables (Tipo_PN_1, Tipo_PN_2 …) and other tables are ignored. Process and "
    "PDCL come from the areas of the platform.",
)
SPECS = MappingProxyType({
    "confirmations": TemplateSpec(
        "SAP confirmations (MSEG)",
        ("MBLNR", "MJAHR", "MATNR", "WERKS", "LGORT", "MENGE", "MEINS", "AUFNR", "LGNUM", "LGTYP", "LGPLA",
         "BUDAT_MKPF"),
        ("5004847618", "2026", "R000000001", "SAMPLE-01", "2050", 24, "PC", "200137570", "BR2", "G0A", "PSA_G2A",
         "2026-10-01"),
        "MATNR, MENGE, BUDAT_MKPF",
        ("Extract of the SAP table MSEG (goods receipts of the production orders). Only MATNR, MENGE and the posting "
         "date BUDAT_MKPF are used.",
         "The extract has no machine: the platform finds it from the OEE (the machine that recorded the material that "
         "day, otherwise the one that recorded it most, otherwise the machine registered for the material). Load the "
         "OEE history first. Materials that no machine produces are left out.",
         "The older layout (MAE, data, partnumber, qtd_mseg) is still accepted. Rows of the days loaded again are "
         "replaced.")),
    "process_goals": TemplateSpec(
        "Daily goals per process", ("Data",) + GOAL_AREAS,
        ("2026-11-02", 1100, 1100, 1100, 190, 345, 270, 345, 284, 257, 190, 190, 190, 32, 32),
        "Data and one column per area",
        ("Daily goal of good pieces of each area (process of the indicators): the column Data and one column per "
         "area, like the workbook Metas MAP - Power BI.",
         "Each column is matched to its area by its words: Usinagem Discos A10 is Usinagem de Discos, Teste A10 is "
         "Bancada de Testes A10, Serra Cilindros is Serra. A column that is no area is saved as written and the "
         "import says so.",
         "Each cell replaces the goal of that area and day on Piece goals; an empty cell changes nothing, 0 is a goal "
         "of zero pieces.",
         "The layout of before is accepted too: Data, Processo and Meta diária, one row per day and area (like "
         "METAS.xlsx).")),
})
KINDS = ("confirmations", "process_goals", "oee_history")


def extension(kind):
    return "db" if kind == "oee_history" else "xlsx"


def filename(kind):
    return f"template_{kind}.{extension(kind)}"


def history_db():
    handle, path = tempfile.mkstemp(suffix=".sqlite", prefix="relowisa-template-")
    os.close(handle)
    try:
        month = db.history_file_connect(path)
        month.execute("CREATE TABLE oee_consolidado_unificado ("
                      + ", ".join(f"{n} {t}" for n, t in HISTORY_DB_COLUMNS) + ")")
        month.execute(f"INSERT INTO oee_consolidado_unificado VALUES ({', '.join('?' * len(HISTORY_DB_COLUMNS))})",
                      HISTORY_DB_EXAMPLE)
        month.execute("CREATE TABLE instructions (note TEXT)")
        month.executemany("INSERT INTO instructions (note) VALUES (?)", [(n,) for n in HISTORY_DB_NOTES])
        month.commit()
        month.close()
        with open(path, "rb") as fh:
            return fh.read()
    finally:
        os.unlink(path)


def build(kind):
    if kind == "oee_history":
        return history_db()
    spec = SPECS.get(kind)
    return build_workbook(spec) if spec else None
