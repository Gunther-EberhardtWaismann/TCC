import traceback

from relowisa_shared.parameters import FIXED

from ..domain import setup_matrix
from ..domain.nominal_sizes import sizes_of
from ..domain.npk import ALL_SUBCATEGORIES, SUBCATEGORIES
from ..repositories import machine_sizes_repository, machines_repository, npk_repository


class MachineSizes:

    def __init__(self, database, distribution, parameters=FIXED):
        self.database = database
        self.distribution = distribution
        self.parameters = parameters

    def sizes(self):
        return sizes_of(self.parameters.current())

    def page(self, scope, view=None):
        with self.database.reading() as conn:
            machines = machines_repository.with_state(conn)
            data = {"allowed": machine_sizes_repository.allowed(conn),
                    "counts": machine_sizes_repository.setup_counts(conn),
                    "in_use": self.database.safe_read(machine_sizes_repository.material_sizes, {}),
                    "tags": npk_repository.machine_tags(conn)}
        if view is not None and view.limited:
            machine_ids = view.machine_ids()
            machines = [m for m in machines if m["id"] in machine_ids]
        subcats = {m["id"]: SUBCATEGORIES.get(scope.machine_family(m["id"]), ()) for m in machines}
        return dict(data, machines=machines, sizes=list(self.sizes()), subcats=subcats, all_subcats=ALL_SUBCATEGORIES)

    def save(self, size_values, tag_values, view, now):
        wanted = setup_matrix.chosen_pairs(size_values, self.sizes())
        wanted_tags = setup_matrix.chosen_tags(tag_values)
        with self.database.writing() as conn:
            machine_ids = {i for i in machines_repository.ids(conn) if view.can_edit_machine(i)}
            machine_sizes_repository.replace_sizes(conn, machine_ids, sorted(w for w in wanted if w[0] in machine_ids),
                                                   view.user.admin)
            machine_sizes_repository.replace_tags(conn, machine_ids,
                                                  sorted(w for w in wanted_tags if w[0] in machine_ids))
        return self.redistribute(now)

    def redistribute(self, now):
        month = f"{now.month:02d}"
        try:
            self.distribution.run(month, now, force=True)
        except Exception:
            traceback.print_exc()
            return False
        print(f"Machine distribution of month {month} recalculated after a change of the nominal sizes per machine")
        return True

    def setup(self, machine_id):
        with self.database.reading() as conn:
            machine = machines_repository.by_id(conn, machine_id)
            if not machine:
                return None
            allowed = machine_sizes_repository.allowed(conn)
            times = machine_sizes_repository.setup_times(conn, machine_id)
            others = [m for m in machine_sizes_repository.other_machines(conn, machine_id) if allowed.get(m["id"])]
            in_use = self.database.safe_read(machine_sizes_repository.material_sizes, {}).get(machine_id, {})
        return {"machine": machine, "sizes": allowed.get(machine_id, []), "times": times, "others": others,
                "in_use": in_use}

    def save_setup(self, machine_id, copy_from, typed, symmetric, fill):
        with self.database.writing() as conn:
            if not machines_repository.by_id(conn, machine_id):
                return False
            sizes = machine_sizes_repository.allowed(conn).get(machine_id, [])
            if copy_from:
                values = machine_sizes_repository.setup_times(conn, copy_from)
            else:
                values = setup_matrix.typed_times(sizes, typed, symmetric, fill)
            machine_sizes_repository.replace_setup(conn, machine_id, setup_matrix.setup_rows(machine_id, values, sizes))
        return True
