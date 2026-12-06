import json
import re
from types import MappingProxyType

from .errors import PlanningError

BOXES = "boxes"
TYPE_COLUMN = "type"
SETTING_KEYS = MappingProxyType({BOXES: "schedule_boxes_controllers", TYPE_COLUMN: "schedule_type_controllers"})
SEPARATORS = re.compile(r"[\s,;]+")
LONGEST = 20
MOST = 1000


def name_of(value):
    return str(value or "").strip().upper()


def cleaned(values):
    names = {name_of(v) for v in values if name_of(v)}
    return sorted(n for n in names if len(n) <= LONGEST)[:MOST]


def typed(text):
    return [part for part in SEPARATORS.split(str(text or "")) if part]


def parse(text):
    if text in (None, ""):
        return None
    try:
        data = json.loads(text)
    except ValueError:
        return None
    return frozenset(cleaned(data)) if isinstance(data, list) else None


def dump(values):
    return json.dumps(cleaned(values))


def allows(chosen, controller):
    return chosen is None or name_of(controller) in chosen


def require(chosen, controller):
    if not allows(chosen, controller):
        raise PlanningError(f"The virtual boxes are not released for the MRP controller {name_of(controller)}.")


def among(chosen, controller):
    return None if controller or chosen is None else sorted(chosen)


def rows(chosen, with_demand, others=()):
    names = sorted(set(with_demand) | set(others) | set(chosen or ()))
    return [{"name": name, "on": allows(chosen, name), "demand": name in with_demand} for name in names]
