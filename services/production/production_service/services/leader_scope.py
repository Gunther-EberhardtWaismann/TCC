from itertools import chain

from relowisa_shared import families

from ..domain import goal_names
from ..repositories import areas_repository, machines_repository


def machine_codes(conn, view):
    if view.user.admin:
        return None
    return {str(code) for machine_id, code in machines_repository.codes_by_id(conn).items()
            if view.can_edit_machine(machine_id)}


class ProcessScope:

    def __init__(self, conn, view, machine_processes=()):
        self.view = view
        self.areas = {goal_names.key(name): (families.normalize(family),
                                             view.policy.department_of(family, None, department_id))
                      for name, family, department_id in areas_repository.department_rows(conn)}
        ids = {str(code or "").strip().upper(): machine_id
               for machine_id, code in machines_repository.codes_by_id(conn).items()}
        self.machines = {}
        for mae, process in machine_processes:
            machine_id = ids.get(str(mae or "").strip().upper())
            if process and machine_id:
                self.machines.setdefault(goal_names.key(process), set()).add(machine_id)

    @classmethod
    def of(cls, conn, view, catalog):
        per_machine, _per_process = catalog.history_maps()
        pairs = chain(((mae, link[0]) for mae, link in per_machine.items()),
                      ((mae, link[0]) for mae, link in catalog.links().items()))
        return cls(conn, view, list(pairs))

    def departments(self, name):
        key = goal_names.key(name)
        if key in self.areas:
            return {self.areas[key][1]}
        if key in self.machines:
            return {self.view.machine_department(m) for m in self.machines[key]}
        return {self.view.policy.default_department()}

    def visible(self, name):
        return not self.view.limited or bool(self.departments(name) & self.view.ids)

    def editable(self, name):
        family = self.areas.get(goal_names.key(name), (None, None))[0]
        return any(self.view.can_edit(family, d) for d in self.departments(name))
