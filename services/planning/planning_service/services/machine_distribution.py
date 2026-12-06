import hashlib
import traceback

from relowisa_shared.parameters import FIXED

from ..domain import distribution
from ..repositories import (
    allocation_repository,
    cycle_times_repository,
    devices_repository,
    finished_repository,
    machines_repository,
    materials_repository,
    npk_repository,
)
from .net_demand import NetDemand
from .planning_reader import PlanningReader


class MachineDistribution:

    def __init__(self, database, oee, positions, npk_rules, parameters=FIXED):
        self.database = database
        self.oee = oee
        self.positions = positions
        self.npk = npk_rules
        self.parameters = parameters

    @staticmethod
    def pool_machines(reader, month, values):
        conn = reader.conn
        sizes = allocation_repository.machine_sizes(conn)
        tags = npk_repository.machine_tags(conn)
        found = []
        for machine in machines_repository.pooled(conn):
            params = reader.parameters(machine["id"], machine["loop_num"], month) or {}
            pot = reader.monthly_pot(machine["id"], machine["loop_num"], month)
            item = distribution.pool_machine(machine, params, pot, sizes, tags, values)
            if item:
                found.append(item)
        return found

    def compute(self, month, today):
        month = distribution.month_key(month)
        values = self.parameters.current()
        deepest = int(values["sequencing.stock_levels"])
        with self.database.reading() as conn:
            reader = PlanningReader(conn, self.oee)
            pools = distribution.pools_of(self.pool_machines(reader, month, values))
            sizes = allocation_repository.material_sizes(conn)
            in_pool, wip = distribution.split_candidates(materials_repository.candidates(conn, month), pools,
                                                         reader.finished_rule())
            device_list = devices_repository.load(conn)
            cycles = cycle_times_repository.by_material(conn)
            levels = {key: distribution.pool_levels(found, deepest) for key, found in pools.items()}
            netting = NetDemand(reader, self.positions, month, today, values)
            needs = netting.needs(in_pool, {r["material"]: levels.get(r["pool"], 1) for r in in_pool})
        subcategories = self.npk.subcategories_of(in_pool)
        return distribution.distribute(month, pools, in_pool, wip, (needs, sizes, subcategories, device_list, cycles))

    def fingerprint(self, month, now):
        digest = hashlib.sha1(usedforsecurity=False)
        with self.database.reading(rows=False) as conn:
            for chunk in allocation_repository.fingerprint_rows(conn, distribution.month_key(month)):
                digest.update(chunk)
        digest.update(now.strftime("%Y-%W").encode())
        digest.update(self.parameters.current().stamp("kanban.", "sequencing.").encode())
        return digest.hexdigest()

    def run(self, month, now, force=False):
        month = distribution.month_key(month)
        print_ = self.fingerprint(month, now)
        with self.database.reading() as conn:
            last_print, _at, last = allocation_repository.last_run(conn, month)
            current = materials_repository.links(conn) if last else {}
        if last and last_print == print_ and not force and distribution.unchanged(last, current):
            last["changed"] = False
            return last
        result = self.compute(month, now.date())
        with self.database.writing() as conn:
            allocation_repository.write(conn, month, result, print_, now.strftime("%Y-%m-%d %H:%M:%S"),
                                        distribution.summary_json(result))
        result["changed"] = True
        return result

    def ensure(self, month, now):
        try:
            self.npk.apply()
        except Exception:
            traceback.print_exc()
        try:
            return self.run(month, now)
        except Exception:
            traceback.print_exc()
            return None

    def finished_rule(self):
        with self.database.reading() as conn:
            return finished_repository.rule(conn)

    def last_run(self, month):
        with self.database.reading() as conn:
            _print, at, summary = allocation_repository.last_run(conn, distribution.month_key(month))
        return at, summary

    @staticmethod
    def splits(conn, month):
        return distribution.split_rows(allocation_repository.split_rows(conn, distribution.month_key(month)))

    def materials_of(self, reader, month, loop_num=None, machine_id=None):
        base = reader.materials_by_machine(machine_id) if machine_id is not None else reader.materials_by_loop(loop_num)
        parts = self.splits(reader.conn, month) if month else {}
        target = (machine_id, loop_num)
        extra = reader.materials_by_codes(distribution.missing_split_codes(base, parts, target)) if parts else []
        return distribution.with_splits(base, parts, extra, reader.machine_codes() if parts else {}, target)
