from relowisa_shared.timekeeping import clock

from ..domain import process_links
from ..domain.errors import ProductionError
from ..repositories import (
    areas_repository,
    goals_repository,
    history_repository,
    machine_processes_repository,
    machines_repository,
)


class ProcessCatalog:

    def __init__(self, database):
        self.database = database

    def links(self):
        return self.database.memo("machine_process.links", ("machine_processes",),
                                  lambda: self.database.safe_read(machine_processes_repository.links, {}))

    def history_maps(self):
        def read():
            with self.database.reading() as conn:
                return process_links.history_maps(history_repository.counts_by_machine(conn))
        return self.database.memo("machine_process.history", ("oee_history",), read)

    def processes(self, conn, with_goals=True):
        _machines, per_process = self.history_maps()
        goal_names = goals_repository.stored_names(conn) if with_goals else ()
        return process_links.process_list(areas_repository.names_with_pdcl(conn), per_process, goal_names,
                                          self.links())

    def pdcls(self, conn, known=None):
        known = known if known is not None else self.processes(conn)
        return process_links.pdcl_list(known, areas_repository.pdcls(conn))

    def machines(self, conn):
        from_file, _processes = self.history_maps()
        return process_links.machine_rows(machines_repository.registered_with_areas(conn), from_file, self.links())

    def page(self):
        with self.database.reading() as conn:
            rows = self.machines(conn)
            known = self.processes(conn)
            lines = self.pdcls(conn, known)
        return {"machines": rows, "groups": process_links.grouped_by_line(known), "pdcl_of": dict(known),
                "lines": lines, "missing": [r["mae"] for r in rows if not r["process"]],
                "sources": dict(process_links.SOURCES)}

    def save(self, values, zone_name):
        with self.database.writing() as conn:
            known = dict(self.processes(conn))
            lines = set(self.pdcls(conn, list(known.items())))
            listed = {m["mae"] for m in self.machines(conn)}
            try:
                wanted = process_links.wanted_links(values, known, lines, listed)
            except ValueError as exc:
                raise ProductionError(str(exc)) from exc
            current = machine_processes_repository.links(conn)
            now = clock.stamp(zone_name)
            changed = 0
            for mae, link in wanted.items():
                if link == current.get(mae):
                    continue
                machine_processes_repository.replace(conn, mae, link, now)
                changed += 1
        return changed

    def apply(self, facts):
        return process_links.apply_links(facts, self.links())
