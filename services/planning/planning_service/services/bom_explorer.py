from relowisa_shared.parameters import FIXED

from ..domain import bom_tree
from ..domain.disc_series import SERIES
from ..repositories.batches import sorted_blocks


class BomExplorer:

    def __init__(self, database, relations, catalog, discs, nominal, parameters=FIXED):
        self.database = database
        self.relations = relations
        self.catalog = catalog
        self.discs = discs
        self.nominal = nominal
        self.parameters = parameters

    def limits(self):
        values = self.parameters.current()
        return int(values["lists.bom_rows"]), int(values["lists.bom_nodes"]), int(values["lists.bom_depth"])

    def edges(self, conn, roots, down):
        _rows, nodes, deepest = self.limits()
        edges, frontier, seen, cut = {}, set(roots), set(roots), False
        for _depth in range(deepest):
            wanted = sorted(frontier - set(edges))
            if not wanted:
                break
            for code in wanted:
                edges[code] = []
            for block in sorted_blocks(wanted):
                found = (self.relations.relations(conn, parents=block, md04=True) if down
                         else self.relations.relations(conn, components=block, md04=True))
                for r in found:
                    edges[r["parent_material"] if down else r["component"]].append(r)
            nxt = {(r["component"] if down else r["parent_material"]) for code in wanted for r in edges[code]} - seen
            if len(seen) + len(nxt) > nodes:
                cut = True
                nxt = set(sorted(nxt)[:max(0, nodes - len(seen))])
            seen |= nxt
            frontier = nxt
        return edges, cut

    def find(self, conn, terms):
        found, not_found = [], []
        exact = self.relations.in_bom(conn, terms, md04=True)
        for term in terms:
            hits = [term] if term in exact else self.relations.search(conn, term, md04=True)
            if not hits:
                not_found.append(term)
            found += [c for c in hits if c not in found]
        return found, not_found

    def disc_flow(self, disc):
        if not disc:
            return None
        return {m for m, v in self.discs.classification().items() if disc == "any" or disc in v["types"]}

    def flow_heads(self, conn, flow, down):
        linked = set()
        for block in sorted_blocks(flow):
            if down:
                linked.update(r["component"] for r in self.relations.relations(conn, components=block, md04=True)
                              if r["parent_material"] in flow)
            else:
                linked.update(r["parent_material"] for r in self.relations.relations(conn, parents=block, md04=True)
                              if r["component"] in flow)
        return sorted(flow - linked)

    def trees(self, conn, terms, matched, flow, down, page):
        roots = [r for r in matched if flow is None or r in flow] if terms else self.flow_heads(conn, flow, down)
        shown_roots, page, pages, total = bom_tree.paged(roots, page, 10)
        edges, cut = self.edges(conn, shown_roots, down)
        trees = []
        for root in shown_roots:
            rows, paths, truncated = bom_tree.hierarchy(root, edges, down, *self.limits()[::2])
            trees.append({"root": root, "rows": rows, "paths": paths, "truncated": truncated or cut})
        return trees, page, pages, total

    def relation_rows(self, conn, terms, matched, flow, page):
        codes = set(matched) if terms else set(flow)
        if terms and flow is not None:
            codes &= flow
        found = {}
        for block in sorted_blocks(codes):
            for r in (self.relations.relations(conn, parents=block, md04=True)
                      + self.relations.relations(conn, components=block, md04=True)):
                if flow is None or r["parent_material"] in flow or r["component"] in flow:
                    found[(r["parent_material"], r["component"])] = r
        return bom_tree.paged([found[k] for k in sorted(found)], page, 50)

    def search(self, view, direction, disc, terms, page):
        flow = self.disc_flow(disc)
        trees, relation_rows = [], []
        with self.database.reading() as conn:
            matched, not_found = self.find(conn, terms) if terms else ([], [])
            if view == "tree":
                trees, page, pages, total = self.trees(conn, terms, matched, flow, direction == "down", page)
            else:
                relation_rows, page, pages, total = self.relation_rows(conn, terms, matched, flow, page)
        shown = set()
        for tree in trees:
            shown |= {row["code"] for row in tree["rows"]}
        for r in relation_rows:
            shown |= {r["parent_material"], r["component"]}
        summary = bom_tree.disc_summary(self.discs.classification(), SERIES) if flow is not None else None
        return {"trees": trees, "relation_rows": relation_rows, "info": self.catalog.material_info(shown),
                "descriptions": self.catalog.descriptions(shown), "processes": self.catalog.processes(shown),
                "page": page, "pages": pages, "total_items": total, "not_found": not_found,
                "nominal_sizes": self.nominal.sizes(shown), "disc_summary": summary, "searched": True}
