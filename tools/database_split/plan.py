from dataclasses import dataclass

from . import layout


@dataclass(frozen=True)
class Copy:
    service: str
    target: str
    table: str
    origin: layout.Origin
    rows: int


@dataclass(frozen=True)
class Plan:
    mode: str
    source: str
    targets: tuple
    copies: tuple
    created_empty: tuple
    left_out: tuple
    existing: tuple

    def database_of(self, service):
        return dict(self.targets)[service]


def targets_of(mode, source, prefix):
    if mode == "shared":
        return tuple((service, source) for service in layout.SERVICES)
    return tuple((service, layout.database_of(prefix, service)) for service in layout.SERVICES)


def split_copies(targets, declared, source_tables, count):
    copies, empty = [], []
    for service, target in targets:
        for table in declared[service]:
            origin = layout.origin_of(service, table)
            if origin.table in source_tables:
                copies.append(Copy(service, target, table, origin, count(origin)))
            else:
                empty.append((service, table))
    return tuple(copies), tuple(empty)


def shared_copies(source, declared, source_tables, count):
    copies = tuple(Copy(service, source, table, layout.origin_of(service, table),
                        count(layout.origin_of(service, table)))
                   for service, table in layout.SHARED_COPIES
                   if layout.origin_of(service, table).table in source_tables)
    empty = tuple((service, table) for service in layout.SERVICES for table in declared[service]
                  if table not in source_tables)
    return copies, empty


def build(mode, source, prefix, declared, source_tables, count, exists):
    targets = targets_of(mode, source, prefix)
    if mode == "shared":
        copies, empty = shared_copies(source, declared, source_tables, count)
        existing = ()
    else:
        copies, empty = split_copies(targets, declared, source_tables, count)
        existing = tuple(name for _service, name in targets if exists(name))
    owned = {table for service in layout.SERVICES for table in declared[service]}
    taken = owned | {c.origin.table for c in copies}
    left_out = tuple(t for t in source_tables if t not in taken)
    return Plan(mode, source, targets, copies, empty, left_out, existing)
