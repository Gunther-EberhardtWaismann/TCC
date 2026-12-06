from relowisa_shared.web import context

from ..domain.errors import PlanningError


def allowed_controllers():
    return context.require().departments.controllers()


def mine(controller, allowed):
    return allowed is None or str(controller or "").strip().upper() in allowed


def only_mine(controllers):
    allowed = allowed_controllers()
    return [c for c in controllers if mine(c, allowed)]


def require_controller(controller):
    if not mine(controller, allowed_controllers()):
        raise PlanningError(f"The MRP controller {str(controller or '').strip().upper()} belongs to another "
                            "department.")
