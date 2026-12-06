from relowisa_shared.parameters import FIXED

from ..domain.sequencing_rules import PROCESSES
from ..repositories import field_options_repository


class FieldOptions:

    def __init__(self, database, parameters=FIXED):
        self.database = database
        self.parameters = parameters

    def options(self):
        customers = int(self.parameters.current()["lists.customers"])
        with self.database.reading(rows=False) as conn:
            found = field_options_repository.options(conn, customers)
        return dict(found, process=sorted(PROCESSES))
