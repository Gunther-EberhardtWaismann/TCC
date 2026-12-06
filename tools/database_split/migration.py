from . import layout, plan, schemas


class MigrationRefused(Exception):
    pass


class Migration:

    def __init__(self, server, declared_tables=schemas.declared_tables, ensure_function=schemas.ensure_function):
        self.server = server
        self.declared_tables = declared_tables
        self.ensure_function = ensure_function

    def plan(self, mode, source, prefix=""):
        source_tables = self.server.tables(source)
        declared = {service: self.declared_tables(service) for service in layout.SERVICES}
        return plan.build(mode, source, prefix or source, declared, source_tables,
                          lambda origin: self.server.count(source, origin), self.server.exists)

    def prepare(self, chosen):
        for service, database in chosen.targets:
            if not self.server.exists(database):
                self.server.create(database)
            self.server.ensure(database, self.ensure_function(service))

    def common_columns(self, chosen, copy):
        present = set(self.server.columns(chosen.source, copy.origin.table))
        return tuple(c for c in self.server.columns(copy.target, copy.table) if c in present)

    def copy(self, chosen, copy):
        columns = self.common_columns(chosen, copy)
        if chosen.mode == "shared":
            return self.server.add_missing_rows(chosen.source, copy.target, copy.table, copy.origin, columns)
        return self.server.replace_rows(chosen.source, copy.target, copy.table, copy.origin, columns)

    def apply(self, chosen, replace=False):
        if chosen.existing and not replace:
            raise MigrationRefused("These databases already exist: %s. Run again with --replace to copy the data "
                                   "of %s over them." % (", ".join(chosen.existing), chosen.source))
        self.prepare(chosen)
        return tuple((copy, self.copy(chosen, copy)) for copy in chosen.copies)
