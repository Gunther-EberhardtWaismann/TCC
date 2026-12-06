from relowisa_shared.spreadsheets import TemplateSpec, build_workbook

from ..domain import sap_tables
from ..domain.import_template_specs import (
    GENERIC_SAP_NOTE,
    HEADER_NOTE,
    KINDS,
    PRODUCTION_KINDS,
    SAP_EXAMPLES,
    SAP_KINDS,
    SAP_NOTES,
    SAP_REQUIRED,
    SPECS,
)

__all__ = ("SAP_KINDS", "build", "extension", "extensions", "filename", "spec_of")


def sap_headers(table):
    if table == "MAKT":
        return ("MATNR", "SPRAS", "MAKTX", "MAKTG")
    if table == "PVBE":
        return ("WERKS", "PRVBE", "LGORT", "RGVER", "Denominação SupM")
    headers = tuple(sap for _c, sap, _k in sap_tables.TABLES[table][1])
    if table == "PLMZ" and "ZUONR" not in headers:
        headers += ("ZUONR",)
    return headers


def spec_of(kind):
    if kind in SAP_KINDS:
        table = SAP_KINDS[kind]
        headers = sap_headers(table)
        return TemplateSpec(table, headers, tuple(SAP_EXAMPLES[table].get(h, "") for h in headers),
                            SAP_REQUIRED[table], (SAP_NOTES.get(table, GENERIC_SAP_NOTE), HEADER_NOTE))
    return SPECS.get(kind)


def extension(kind):
    return "db" if kind == "oee_history" else "xlsx"


def filename(kind):
    return f"template_{kind}.{extension(kind)}"


def build(kind):
    spec = spec_of(kind)
    return build_workbook(spec) if spec else None


def extensions():
    return {kind: extension(kind) for kind in KINDS + PRODUCTION_KINDS}
