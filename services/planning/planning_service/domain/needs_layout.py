from types import MappingProxyType

from .needs_settings import DEFAULT, MRP_PAGES

FIRST_PAGES = (("premises", "Premises and information"),)
LAST_PAGES = (("paint", "Painting"),) + tuple(zip(MRP_PAGES, ("A2F motors", "A10 pumps")))
FIXED_KEYS = frozenset(key for key, _name in FIRST_PAGES + LAST_PAGES)
DEMAND = (("Backlog", "backlog"), ("CW", "cw"), ("CW+1", "cw1"), ("CW+2", "cw2"))


def demand_columns():
    return tuple((header, "demand", key) for header, key in DEMAND)


def location_columns(locations=DEFAULT.locations, kind="loc"):
    return tuple((location, kind, location) for location in locations)


def family_columns(locations, middle):
    return (("DESCRIÇÃO", "desc", None),) + demand_columns() + location_columns(locations) + tuple(middle)


LIMITS = (("Visual", "visual", None), ("Mínimo", "min", None), ("Máximo", "max", None))
LAYOUTS = MappingProxyType({
    "housings": MappingProxyType({"family": "CARCAÇAS", "control": (0, "PSA_G2A"), "middle": (
        *LIMITS, ("Montagem", "pos", (0, "PSA_G6A")), ("Usinagem", "pos", (0, "PSA_G2A")), ("Matéria P", "osu", 1),
        ("QTD MP", "mp", (1, ("030", "G0A"))))}),
    "plates": MappingProxyType({"family": "PLACAS", "control": (0, "PSA_G4A"), "middle": (
        *LIMITS, ("Montagem", "pos", (0, "PSA_G6A")), ("Usinagem", "pos", (0, "PSA_G4A")), ("MATÉRIA P", "osu", 1),
        ("QTD MP", "mp", (1, ("030", "G0A"))))}),
    "cylinders": MappingProxyType({"family": "CILINDROS", "control": (1, "PSA_G5B"), "middle": (
        *LIMITS, ("ACA_ACA", "pos", (0, "PSA_G5B")), ("TOT_ACA", "pos", (1, "PSA_G5B")), ("Tratado", "osu", 1),
        ("TOT_TOT", "pos", (1, "PSA_K1A")), ("USI_TOT", "pos", (2, "PSA_K1A")), ("Usinado", "osu", 2),
        ("USI_USI", "pos", (2, "PSA_G5A")), ("SER_USI", "pos", (3, "PSA_G5A")), ("Serrado", "osu", 3),
        ("SER_SER", "pos", (3, "PSA_G9A")), ("Matéria P", "osu", 4), ("QTD_MP", "mp", (4, None)))}),
    "shafts": MappingProxyType({"family": "EIXOS", "control": (0, "PSA_G1B"), "middle": (
        *LIMITS, ("ACA_MON", "pos", (0, "PSA_G6A")), ("ACA_ACA", "pos", (0, "PSA_G1B")),
        ("TOT_ACA", "pos", (1, "PSA_G1B")), ("Tratado", "osu", 1), ("TOT_TOT", "pos", (1, "PSA_K1A")),
        ("USI_TOT", "pos", (2, "PSA_K1A")), ("Usinado", "osu", 2), ("USI_USI", "pos", (2, "PSA_G1A")),
        ("Matéria P", "osu", 3), ("QTD MP", "mp", (3, None)))}),
    "discs5": MappingProxyType({"family": "DISCOS", "disc": "5X", "control": (0, "PSA_G3B"), "middle": (
        *LIMITS, ("ACA_MON", "pos", (0, "PSA_G6A")), ("ACA_ACA", "pos", (0, "PSA_G3B")),
        ("TOT_ACA", "pos", (1, "PSA_G3B")), ("Tratado", "osu", 1), ("TOT_TOT", "pos", (1, "PSA_K1A")),
        ("USI_TOT", "pos", (2, "PSA_K1A")), ("Usinado", "osu", 2), ("USI_USI", "pos", (2, "PSA_G3A")),
        ("Matéria P", "osu", 3), ("QTD MP", "mp", (3, None)))}),
    "discs3": MappingProxyType({"family": "DISCOS", "disc": "3X", "control": None, "middle": (
        ("Mínimo", "min", None), ("Máximo", "max", None), ("Acabado", "osu", 1), ("ACA_ACA", "pos", (1, "PSA_G3B")),
        ("TOT_ACA", "pos", (2, "PSA_G3B")), ("Tratado", "osu", 2), ("TOT_TOT", "pos", (2, "PSA_K1A")),
        ("USI_TOT", "pos", (3, "PSA_K1A")), ("Usinado", "osu", 3), ("USI_USI", "pos", (3, "PSA_G3A")),
        ("Matéria P", "osu", 4), ("QTD_MP", "mp", (4, None)))}),
})
VALVE_COLUMNS = ((("DESCRIÇÃO", "desc", None),) + demand_columns()
                 + (("Mínimo", "min", None), ("Máximo", "max", None), ("Visual", "visual", None),
                    ("Comissionadas", "pos", (1, "PSA_G6A")), ("PSA_VA10", "pos", (1, "PSA_VA10"))))
VALVE_CONTROL = (1, "PSA_VA10")


def mrp_columns(locations=DEFAULT.locations):
    return ((("Descrição", "desc", None),) + demand_columns() + location_columns(locations, "loc_all")
            + (("Pintura", "paint", None), ("Montagem", "assembly", None)))


def paint_columns(paint_bins=DEFAULT.paint_bins):
    return ((("Texto breve de material", "desc", None),)
            + tuple((header, "paint_bin", position) for header, position in paint_bins)
            + (("Plan. MRP", "desc", None),))


def tabs(families):
    return FIRST_PAGES + tuple((f["page_key"], f["name"]) for f in families) + LAST_PAGES


def family_keys(pages):
    return [key for key, _name in pages if key not in FIXED_KEYS]


def spec_of(family, locations=DEFAULT.locations):
    layout = LAYOUTS.get(family["layout"]) or {}
    spec = {key: value for key, value in layout.items() if key != "middle"}
    if layout:
        spec["cols"] = family_columns(locations, layout["middle"])
    spec["family"] = (family.get("material_family") or spec.get("family") or "").upper()
    spec["disc"] = (family.get("disc_series") or "").upper()
    return spec


def column_index(columns, kind):
    return [k for _header, k, _arg in columns].index(kind)
