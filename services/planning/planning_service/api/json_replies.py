import functools

from relowisa_shared.web import context
from relowisa_shared.web.forms import json_body
from relowisa_shared.web.responses import as_json

from ..domain.errors import PlanningError


def refusing(handler):
    @functools.wraps(handler)
    def wrapper(*args, **kwargs):
        try:
            return handler(*args, **kwargs)
        except PlanningError as exc:
            return as_json({"error": context.actor().translate(str(exc))}, 400)
    return wrapper


def body():
    data = json_body()
    return data if isinstance(data, dict) else {}


def listed(value):
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []
