from bottle import request

from relowisa_shared.parameters import for_request
from relowisa_shared.web.forms import form, query, to_float, to_int

from ..domain import kanban_math

FILTER_KEYS = ("q", "size", "assign", "loop", "machine", "mrp", "disc", "aap")


def material_filters():
    values = {key: query(key) for key in FILTER_KEYS}
    values["demand"] = query("demand") or "with"
    return values


def material_values():
    return {"material": form("material").upper(), "description": form("description"),
            "mrp_controller": form("mrp_controller"), "family": form("family").upper(), "tn": form("tn"),
            "cycle_time": to_float(form("cycle_time")), "machined_stock": to_int(form("machined_stock")),
            "treated_stock": to_int(form("treated_stock")), "pieces_per_cart": to_int(form("pieces_per_cart"), 1) or 1,
            "lot_size": to_int(form("lot_size"), 1) or 1, "npk_manual": 1 if form("npk_manual") else 0}


def machine_cycle_values(editable):
    found = {}
    for key in request.forms.keys():
        if not key.startswith("mct_machine_"):
            continue
        index = key[len("mct_machine_"):]
        machine_id, value = to_int(form(key)), to_float(form(f"mct_time_{index}"))
        if machine_id in editable and value > 0 and not form(f"mct_drop_{index}"):
            found[machine_id] = value
    return found


def machine_values():
    values = for_request()
    minutes, oee = float(values["kanban.nominal_minutes"]), float(values["kanban.oee_percent"])
    return {"code": form("code").upper(), "description": form("description"), "loop_num": to_int(form("loop_num")),
            "nominal_capacity_minutes": to_float(form("nominal_capacity_minutes"), minutes) or minutes,
            "oee_base": (to_float(form("oee_base"), oee) or oee) / 100.0}


def parameter_values():
    data = {"machine_id": to_int(form("machine_id")), "loop_num": to_int(form("loop_num")),
            "evaluation_month": form("evaluation_month").zfill(2), "planned_stops": to_int(form("planned_stops")),
            "setup_duration": to_float(form("setup_duration")),
            "demand_fluctuation": to_float(form("demand_fluctuation"))}
    for key, default in kanban_math.proposed_times(for_request()).items():
        data[key] = to_float(form(key), default)
    return data


def loop_fields():
    return to_int(form("number")), form("description"), form("owner"), form("family"), form("mrp_controller")


def calendar_days():
    days = []
    for key in request.forms.keys():
        if not key.startswith("day_"):
            continue
        day = key[len("day_"):]
        produce = form(f"produce_{day}") == "on"
        days.append((day, form(f"weekday_{day}"), produce, to_float(form(f"pot_{day}")) if produce else 0))
    return days
