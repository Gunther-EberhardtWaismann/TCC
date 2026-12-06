from relowisa_shared import families
from relowisa_shared.parameters import FIXED

from ..domain.errors import PlanningError
from ..domain.nominal_sizes import sizes_of
from ..repositories import devices_repository, machines_repository


class DeviceCatalog:

    def __init__(self, database, parameters=FIXED):
        self.database = database
        self.parameters = parameters

    def sizes(self):
        return sizes_of(self.parameters.current())

    def machines(self, scope):
        with self.database.reading() as conn:
            rows = machines_repository.active_summaries(conn)
        for r in rows:
            r["family"] = scope.machine_family(r["id"])
        return rows

    def page(self, family, edit_id, scope, view=None):
        with self.database.reading() as conn:
            items = devices_repository.load(conn, active_only=False)
            allowed = devices_repository.machines_by_size(conn)
        machines = self.machines(scope)
        codes = {m["id"]: m["code"] for m in machines}
        for d in items:
            d["machine_codes"] = sorted(codes.get(m, str(m)) for m in d["machines"])
            d["runs_size"] = sorted(m["code"] for m in machines
                                    if m["family"] == d["family"] and m["id"] in allowed.get(d["nominal_size"], ()))
        if view is not None and view.limited:
            visible, machine_ids = view.families(), view.machine_ids()
            items = [d for d in items if d["family"] in visible]
            machines = [m for m in machines if m["id"] in machine_ids]
        edit = next((d for d in items if d["id"] == edit_id), None)
        shown = [d for d in items if not family or d["family"] == family]
        return {"items": shown, "machines": machines, "edit": edit, "sizes": list(self.sizes())}

    def save(self, family, values, user, scope):
        if not family or not user.can_family(family):
            raise PlanningError("You cannot change the devices of this family")
        with self.database.writing() as conn:
            device_id = values["id"]
            if device_id and not user.can_family(families.normalize(devices_repository.family_of(conn, device_id))):
                raise PlanningError("You cannot change the devices of this family")
            if values["action"] == "delete":
                devices_repository.delete(conn, device_id)
                return True
            if not values["code"] or values["nominal_size"] not in self.sizes() or values["quantity"] < 0:
                return False
            row = (values["code"], values["description"], family, values["nominal_size"], values["quantity"],
                   values["active"], values["stamp"])
            device_id = devices_repository.save(conn, device_id, row)
            fits = sorted({m for m in values["machines"] if m and scope.machine_family(m) == family})
            devices_repository.set_machines(conn, device_id, fits)
        return True
