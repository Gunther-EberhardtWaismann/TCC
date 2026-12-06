from relowisa_shared.parameters import FIXED

from ..domain import sequencing_rules, stock_flow
from ..repositories import bom_repository, loops_repository, stock_repository


class StockPositions:

    def __init__(self, database, relations, parameters=FIXED):
        self.database = database
        self.relations = relations
        self.parameters = parameters

    def deepest(self):
        return int(self.parameters.get("sequencing.stock_levels"))

    def loop_levels(self):
        deepest = self.deepest()
        return self.database.safe_read(
            lambda conn: stock_flow.levels_of_loops(loops_repository.number_descriptions(conn), deepest), {})

    def positions(self, levels, storage_locations=None):
        values = self.parameters.current()
        deepest = int(values["sequencing.stock_levels"])
        levels = stock_flow.bounded(levels, deepest)
        if not levels:
            return {}
        with self.database.reading() as conn:
            def describe(codes):
                return bom_repository.master_descriptions(conn, codes)

            def children_of(codes):
                found = self.relations.children_of(conn, codes)
                return stock_flow.child_index(found) if found else {}

            paths, desc = stock_flow.descend(levels, describe, children_of, deepest,
                                             sequencing_rules.stages_of(values))
            everything = set(levels) | {m for chain in paths.values() for m, _l, _f in chain}
            desc.update(describe(everything - set(desc)))
            stock = stock_repository.free_stock(conn, everything, storage_locations)
        return stock_flow.positions(levels, paths, stock, desc)
