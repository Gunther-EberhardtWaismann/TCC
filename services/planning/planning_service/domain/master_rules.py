import re
from types import MappingProxyType

from relowisa_shared import families

LEGACY_FAMILIES = MappingProxyType({"CILINDROS": "CYLINDERS", "CARCAÇAS": "HOUSINGS", "CARCACAS": "HOUSINGS",
                                    "DISCOS": "DISCS", "PLACAS": "PLATES", "EIXOS": "SHAFTS", "ENGRENAGENS": "GEARS",
                                    "VALVULAS": "VALVES", "VÁLVULAS": "VALVES"})
DISC_FILTERS = ("5X", "3X", "any")


def terms(text):
    out = []
    for term in re.split(r"[\s,;]+", text or ""):
        term = term.strip().upper()
        if term and term not in out:
            out.append(term)
    return out[:200]


def legacy_family(value):
    family = str(value or "").strip().upper()
    return LEGACY_FAMILIES.get(family, family)


def page_count(total, per_page):
    return max(1, (total + per_page - 1) // per_page)


def valid_family(value, registry):
    text = str(value or "").strip()
    if not text:
        return None
    family = legacy_family(text)
    return family if family in registry else families.resolve(text, registry)


def import_values(item, line, registry):
    warnings = []
    given = str(item.get("family") or "").strip()
    family = valid_family(given, registry)
    if not given:
        warnings.append(f"Line {line}: family not given, the material follows the department of its MRP controller")
    elif family is None:
        warnings.append(f"Line {line}: family '{given}' does not exist, the material follows the department of its "
                        "MRP controller")
    cycle_time = number_of(item.get("cycle_time"))
    if cycle_time < 0:
        warnings.append(f"Line {line}: negative cycle time, using 0")
        cycle_time = 0
    pieces = whole_of(item.get("pieces_per_cart"), 1)
    if pieces < 1:
        warnings.append(f"Line {line}: pieces per cart must be at least 1, using 1")
        pieces = 1
    lot_size = whole_of(item.get("lot_size"), pieces)
    if lot_size < 1:
        warnings.append(f"Line {line}: lot size must be at least 1, using {pieces}")
        lot_size = pieces
    elif lot_size % pieces:
        warnings.append(f"Line {line}: lot size {lot_size} is not a multiple of pieces per cart {pieces}")
    data = {"description": str(item.get("description") or "")[:200],
            "mrp_controller": str(item.get("mrp_controller") or "")[:20], "family": family,
            "tn": str(item.get("tn") or "")[:20], "cycle_time": cycle_time,
            "machined_stock": whole_of(item.get("machined_stock")),
            "treated_stock": whole_of(item.get("treated_stock")), "pieces_per_cart": pieces, "lot_size": lot_size}
    return data, warnings


def number_of(value, default=0.0):
    try:
        return float(str(value).replace(",", ".")) if value not in (None, "") else default
    except (TypeError, ValueError):
        return default


def whole_of(value, default=0):
    try:
        return int(float(str(value).replace(",", "."))) if value not in (None, "") else default
    except (TypeError, ValueError):
        return default


def import_message(imported, errors, warnings):
    if imported:
        message = f"{imported} materials imported successfully"
        if warnings:
            message += f" ({len(warnings)} notices)"
        if errors:
            message += f" and {len(errors)} errors"
        return message
    message = f"No material imported. {len(errors)} errors."
    if errors:
        message += f" First error: {errors[0][:100]}"
    return message


def cycle_time_of(text):
    try:
        return float(text)
    except ValueError:
        return -1
