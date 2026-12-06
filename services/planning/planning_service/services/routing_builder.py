from ..domain import routing_build
from ..repositories import routing_repository


class RoutingBuilder:

    def __init__(self, database, nominal):
        self.database = database
        self.nominal = nominal

    def rebuild(self, as_of, stamp):
        with self.database.reading() as conn:
            frames = routing_repository.build_frames(conn)
        tables, counters = routing_build.build(frames, as_of)
        with self.database.writing() as conn:
            routing_repository.write_build(conn, tables, counters, as_of, stamp)
        counters["nominal_sizes"] = self.nominal.update()
        return dict(counters, as_of=as_of)
