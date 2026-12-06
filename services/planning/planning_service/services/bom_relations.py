import sqlite3

from ..domain import bom_relations
from ..repositories import bom_repository
from ..repositories.batches import chunks


class BomRelations:

    def __init__(self, database):
        self.database = database

    def dependent_links(self, conn):
        return self.database.memo("bom.dependent_links", ("requirements",),
                                  lambda: bom_relations.dependent_links(bom_repository.dependent_rows(conn)))

    def md04_materials(self, conn):
        return self.database.memo("bom.md04_materials", ("requirements",),
                                  lambda: bom_relations.md04_materials(self.dependent_links(conn)))

    def relations(self, conn, components=None, parents=None, md04=False):
        found = bom_repository.relations(conn, components, parents)
        if md04:
            found = bom_relations.with_md04(found, self.dependent_links(conn), components, parents)
        return found

    def children_of(self, conn, codes):
        found = []
        try:
            for block in chunks(sorted(codes)):
                found += self.relations(conn, parents=block, md04=True)
        except sqlite3.Error:
            return []
        return found

    def in_bom(self, conn, codes, md04=False):
        found = bom_repository.in_bom(conn, codes)
        if md04:
            found.update(set(codes) & self.md04_materials(conn))
        return found

    def search(self, conn, term, md04=False):
        term = (term or "").strip().upper()
        if not term:
            return []
        like = f"%{term}%"
        found = bom_repository.codes_like(conn, like)
        if md04:
            found.update(c for c in self.md04_materials(conn) if term in c.upper())
        described = bom_repository.described_like(conn, like)
        found |= self.in_bom(conn, described - found, md04)
        return sorted(c for c in found if c)
