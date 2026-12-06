from types import MappingProxyType

from ..domain.master_rules import legacy_family, number_of, whole_of

IMPORT_COLUMNS = ("material", "description", "mrp_controller", "family", "tn", "cycle_time", "machine_code",
                  "machined_stock", "treated_stock", "pieces_per_cart", "lot_size")
IMPORT_ALIASES = MappingProxyType({
    "descricao": "description", "planejador_mrp": "mrp_controller", "familia": "family",
    "tempo_ciclo_material": "cycle_time", "maquina_codigo": "machine_code", "estoque_usinado": "machined_stock",
    "estoque_tratado": "treated_stock", "pecas_carrinho": "pieces_per_cart", "lo": "lot_size",
})
EXTENSIONS = (".xlsx", ".xlsm")


def normalized(frame):
    frame = frame.fillna("")
    frame.columns = [IMPORT_ALIASES.get(str(c).strip().lower(), str(c).strip().lower()) for c in frame.columns]
    missing = [c for c in IMPORT_COLUMNS if c not in frame.columns]
    if missing:
        raise ValueError("Required columns not found: " + ", ".join(missing)
                         + ". Download the template to see the expected layout.")
    return frame


def read_rows(frame, existing, machines):
    frame = normalized(frame)
    rows = []
    for line_no, (_, row) in enumerate(frame.iterrows(), start=2):
        code = str(row["material"]).strip().upper()
        if not code or code == "0":
            continue
        pieces = whole_of(row["pieces_per_cart"], 1) or 1
        item = {
            "line": line_no, "material": code, "description": str(row["description"]).strip(),
            "mrp_controller": str(row["mrp_controller"]).strip(), "family": legacy_family(row["family"]),
            "tn": str(row["tn"]).strip(), "cycle_time": number_of(row["cycle_time"]),
            "machine_code": str(row["machine_code"]).strip(), "machined_stock": whole_of(row["machined_stock"]),
            "treated_stock": whole_of(row["treated_stock"]), "pieces_per_cart": pieces,
            "lot_size": whole_of(row["lot_size"], pieces) or pieces, "exists": code in existing,
        }
        item["machine_known"] = (not item["machine_code"]) or item["machine_code"] in machines
        rows.append(item)
    return rows
