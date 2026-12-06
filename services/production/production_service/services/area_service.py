from types import MappingProxyType

from relowisa_shared import families
from relowisa_shared.web.forms import to_int

from ..domain.errors import ProductionError
from ..repositories import areas_repository, machines_repository

AREA_SCOPE = MappingProxyType({"plant": "plant_id", "process": "name", "family": "family", "pdcl": "pdcl",
                               "area_id": "id"})


def machine_editable(actor, scope, machine_id):
    view = actor.departments
    return view.can_edit(scope.machine_family(machine_id), view.machine_department(machine_id))


def chosen_department(actor, value):
    department_id = to_int(value)
    if department_id not in actor.policy.departments or not actor.user.can_department(department_id):
        return None
    return department_id


class AreaService:

    def __init__(self, database):
        self.database = database

    def page(self, actor, scope):
        where, args = actor.scope_sql(AREA_SCOPE)
        view = actor.departments
        with self.database.reading() as conn:
            rows = []
            for area in areas_repository.in_scope(conn, where, args):
                area["machines"] = machines_repository.of_area(conn, area["id"])
                area["department"] = view.area_department(area["id"])
                rows.append(area)
            machines = machines_repository.with_areas(conn)
        if view.limited:
            machine_ids = view.machine_ids()
            machines = [m for m in machines if m["id"] in machine_ids]
        for m in machines:
            m["editable"] = machine_editable(actor, scope, m["id"])
        return {"areas": rows, "machines": machines}

    def act(self, action, area_id, get, get_list, actor, scope):
        with self.database.writing() as conn:
            if action == "add_area":
                self.add_area(conn, get, actor)
            elif action == "save_area":
                self.save_area(conn, area_id, get, get_list, actor, scope)
            elif action == "delete_area":
                areas_repository.delete(conn, area_id)

    @staticmethod
    def add_area(conn, get, actor):
        name = get("name")
        if not name:
            raise ProductionError("Enter a name for the area")
        family = families.normalize(get("family"))
        department_id = chosen_department(actor, get("department_id"))
        if not family and department_id is None and not actor.user.admin:
            raise ProductionError("Choose the family or the department of the area")
        areas_repository.add(conn, name, get("description"), get("pdcl"), family, actor.new_row_plant(), department_id)

    @staticmethod
    def save_area(conn, area_id, get, get_list, actor, scope):
        name = get("name")
        if name:
            areas_repository.update(conn, area_id, name, get("description"), get("pdcl"))
            if get("family"):
                areas_repository.set_family(conn, area_id, families.normalize(get("family")))
            if get("department_id", None) is not None and (actor.user.admin or actor.user.managed_departments):
                areas_repository.set_department(conn, area_id, chosen_department(actor, get("department_id")))
        machine_ids = [i for i in (to_int(v) for v in get_list("machine")) if machine_editable(actor, scope, i)]
        if actor.user.admin:
            areas_repository.unassign_all(conn, area_id)
        else:
            for machine_id in areas_repository.machine_ids(conn, area_id):
                if machine_editable(actor, scope, machine_id):
                    areas_repository.unassign_machine(conn, machine_id)
        for machine_id in machine_ids:
            areas_repository.assign(conn, machine_id, area_id)
