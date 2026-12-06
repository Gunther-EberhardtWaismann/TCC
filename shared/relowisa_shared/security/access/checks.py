from ... import families
from ..departments import DepartmentView
from ..imports_catalog import IMPORT_PATHS, KIND_KEYS, SAP_KINDS, sap_kind
from .body import UNKNOWN, as_int


def view_of(ctx):
    return ctx.departments if ctx.departments is not None else DepartmentView(ctx.policy, ctx.user, ctx.scope)


def record_ok(ctx, family, department):
    return view_of(ctx).can_edit(family, department)


def known(value):
    return None if value is UNKNOWN else value


def body_department(ctx, body):
    return ctx.policy.department_of(None, known(body.get("mrp_controller")), known(body.get("department_id")))


def department_in_body(ctx, body):
    value = body.get("department_id")
    if value is UNKNOWN or not str(value or "").strip():
        return False
    return ctx.user.can_department(as_int(value))


def family_in_body(ctx, body, name="family"):
    value = body.get(name)
    if value is UNKNOWN:
        return ctx.user.manager
    family = families.normalize(value)
    if family:
        return ctx.user.can_family(family) or ctx.user.can_department(ctx.policy.family_department(family))
    return ctx.user.can_department(body_department(ctx, body))


def loop_ok(ctx, number):
    return record_ok(ctx, ctx.scope.loop_family(number), view_of(ctx).loop_department(number))


def machine_ok(ctx, machine_id):
    return record_ok(ctx, ctx.scope.machine_family(machine_id), view_of(ctx).machine_department(machine_id))


def material_ok(ctx, material_id):
    return record_ok(ctx, ctx.scope.material_family(material_id), view_of(ctx).material_department_by_id(material_id))


def loop_id_ok(ctx, loop_id):
    return record_ok(ctx, ctx.scope.loop_family_by_id(loop_id), view_of(ctx).loop_department_by_id(loop_id))


def area_ok(ctx, area_id):
    return record_ok(ctx, ctx.scope.area_family(area_id), view_of(ctx).area_department(area_id))


def sees(ctx, department):
    return view_of(ctx).sees(department)


def loop_visible(ctx, match, body):
    return sees(ctx, view_of(ctx).loop_department_by_id(as_int(match.group("id"))))


def machine_visible(ctx, match, body):
    return sees(ctx, view_of(ctx).machine_department(as_int(match.group("id"))))


def loop_in_body(ctx, body, name="loop_num"):
    value = body.get(name)
    if value is UNKNOWN:
        return ctx.user.manager
    return loop_ok(ctx, as_int(value))


def machine_in_body(ctx, body, name="machine_id"):
    value = body.get(name)
    if value is UNKNOWN:
        return ctx.user.manager
    return machine_ok(ctx, as_int(value))


def admin(ctx, match, body):
    return ctx.user.admin


def anyone(ctx, match, body):
    return ctx.user.any


def manager(ctx, match, body):
    return ctx.user.manager


def department_manager(ctx, match, body):
    return ctx.user.admin or bool(ctx.user.managed_departments)


def family_new(ctx, match, body):
    return family_in_body(ctx, body) if body.posting else ctx.user.manager


def machine_new(ctx, match, body):
    if not body.posting:
        return ctx.user.manager
    return loop_in_body(ctx, body) or department_in_body(ctx, body)


def parameter_new(ctx, match, body):
    return machine_in_body(ctx, body) if body.posting else ctx.user.manager


def material_edit(ctx, match, body):
    return material_ok(ctx, match.group("id")) and (not body.posting or family_in_body(ctx, body))


def material_delete(ctx, match, body):
    return material_ok(ctx, match.group("id"))


def machine_edit(ctx, match, body):
    return machine_ok(ctx, match.group("id")) and (
        not body.posting or loop_in_body(ctx, body) or department_in_body(ctx, body))


def machine_own(ctx, match, body):
    return machine_ok(ctx, match.group("id"))


def loop_edit(ctx, match, body):
    return loop_id_ok(ctx, match.group("id")) and (not body.posting or family_in_body(ctx, body))


def loop_own(ctx, match, body):
    return loop_id_ok(ctx, match.group("id"))


def parameter_edit(ctx, match, body):
    machine = ctx.scope.parameter_machine(match.group("id"))
    return machine_ok(ctx, machine) and (not body.posting or machine_in_body(ctx, body))


def parameter_own(ctx, match, body):
    return machine_ok(ctx, ctx.scope.parameter_machine(match.group("id")))


def calculation(ctx, match, body):
    value = body.get("loop")
    if value is UNKNOWN:
        return ctx.user.manager
    return loop_ok(ctx, as_int(value))


def family_board(ctx, match, body):
    return family_in_body(ctx, body)


def areas_write(ctx, match, body):
    action, area_id = body.get("action"), body.get("area_id")
    if action == "add_area":
        return family_in_body(ctx, body) or department_in_body(ctx, body)
    if area_id in (None, UNKNOWN):
        return ctx.user.manager
    ok = area_ok(ctx, as_int(area_id))
    family = body.get("family")
    if ok and action == "save_area" and body.posting and family not in (None, UNKNOWN) and str(family).strip():
        ok = family_in_body(ctx, body)
    return ok


def import_kind(path, body):
    if path == "/bom/import":
        table = body.get("table")
        if table is UNKNOWN or not table:
            return UNKNOWN
        return sap_kind(table)
    return IMPORT_PATHS.get(path)


def import_rule(ctx, match, body):
    kind = import_kind(match.string, body)
    if kind is UNKNOWN:
        return any(ctx.policy.can_import(ctx.user, k) for k in SAP_KINDS)
    return ctx.policy.can_import(ctx.user, kind) if kind else ctx.user.admin


def imports_page(ctx, match, body):
    return ctx.user.manager or any(ctx.policy.can_import(ctx.user, k) for k in KIND_KEYS)


def oee_sheet(ctx, match, body):
    user = ctx.user
    return user.admin or user.operator or machine_ok(ctx, match.group("id"))


ROLE_CHECKS = frozenset({admin, manager, anyone})
