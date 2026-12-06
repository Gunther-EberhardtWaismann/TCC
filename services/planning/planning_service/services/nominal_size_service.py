from relowisa_shared.parameters import FIXED

from ..domain import nominal_sizes
from ..repositories import bom_repository, routing_repository


class NominalSizeService:

    def __init__(self, database, relations, parameters=FIXED):
        self.database = database
        self.relations = relations
        self.parameters = parameters

    def update(self):
        with self.database.reading() as conn:
            routed = routing_repository.routed(conn)
            parents = routing_repository.link_parents(conn)
            for parent, components in self.relations.dependent_links(conn).items():
                for component in components:
                    parents.setdefault(component, set()).add(parent)
            descriptions = bom_repository.descriptions(conn)
        sizes = nominal_sizes.assign_nominal_sizes(routed, descriptions, parents,
                                                   nominal_sizes.rules_of(self.parameters.current()))
        with self.database.writing() as conn:
            routing_repository.replace_nominal_sizes(conn, sizes)
        return len(sizes)

    def summary(self):
        return self.database.memo("routing.nominal_summary", ("material_routings", "material_nominal_size"),
                                  lambda: self.database.safe_read(routing_repository.nominal_summary, {}))

    def sizes(self, codes=None):
        with self.database.reading() as conn:
            return routing_repository.nominal_sizes(conn, codes)
