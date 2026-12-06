import sqlite3

from relowisa_shared.parameters import FIXED

from ..domain import sequencing_board, sequencing_rules
from ..repositories import (
    bom_repository,
    finished_repository,
    requirements_repository,
    sequencing_repository,
    stock_repository,
)
from ..repositories.batches import chunks


class BomDown:

    def __init__(self, database, relations, discs, positions, parameters=FIXED):
        self.database = database
        self.relations = relations
        self.discs = discs
        self.positions = positions
        self.parameters = parameters

    def walk(self, roots, locations):
        with self.database.reading() as conn:
            def children_of(wanted):
                kids = {}
                for block in chunks(wanted):
                    for rel in self.relations.relations(conn, parents=block, md04=True):
                        kids.setdefault(rel["parent_material"], []).append(rel)
                return kids

            try:
                found = sequencing_board.walk_down(roots, children_of,
                                                   int(self.parameters.get("sequencing.down_levels")))
            except sqlite3.Error:
                return None
            everything = {c for items in found.values() for c, _l, _p in items} | set(roots)
            desc = {code: " ".join(text.split())
                    for code, text in bom_repository.master_descriptions(conn, everything).items()}
            stock = stock_repository.free_stock(conn, everything, locations)
            links = sequencing_repository.loop_links(conn, sorted(everything - set(roots)))
        return found, desc, stock, links

    def cards_of(self, results, locations, elements, base_date, sizes):
        if not results:
            return []
        codes = [r["material"] for r in results]
        values = self.parameters.current()
        per_loop = self.positions.loop_levels()
        deepest = int(values["sequencing.stock_levels"])
        positions = self.positions.positions({r["material"]: per_loop.get(r["loop_num"], deepest) for r in results},
                                             locations)
        stocks = {m: p["total"] for m, p in positions.items()}
        with self.database.reading() as conn:
            demands = requirements_repository.dated_demands(conn, codes, elements)
            extra_sizes = sequencing_repository.nominal_sizes(conn, codes)
            rule = finished_repository.rule(conn)
        cards = sequencing_rules.sort_ramp(sequencing_rules.build_cards(results, demands, stocks, base_date, positions,
                                                                        rule, sequencing_rules.deadlines_of(values)))
        for c in cards:
            c["nominal"] = extra_sizes.get(c["material"]) or sizes.get(c["material"])
            c["position"] = 0
        return cards

    def build(self, materials, by_loop_results, request, calculate_missing):
        locations, elements, base_date, sizes = request
        roots = sorted({m for m in (materials or []) if m})
        if not roots:
            return {}, [], {}
        walked = self.walk(roots, locations)
        if walked is None:
            return {}, [], {}
        found, desc, stock, links = walked
        values = self.parameters.current()
        out, more, shown = sequencing_board.down_rows(
            found, desc, stock, links, self.discs.label_of,
            (int(values["sequencing.down_items"]), sequencing_rules.stages_of(values)))
        loop_of = {m: loop for m, loop in links[0].items() if m in shown}
        missing = sorted({loop for loop in loop_of.values() if loop not in by_loop_results})
        if missing:
            by_loop_results.update(calculate_missing(missing))
        results = [r for loop in sorted(set(loop_of.values())) for r in by_loop_results.get(loop, [])
                   if r.get("material") in loop_of]
        return out, self.cards_of(results, locations, elements, base_date, sizes), more
