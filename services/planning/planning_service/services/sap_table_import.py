from ..domain import sap_tables
from ..readers import sap_table_file
from ..repositories import routing_repository


class SapTableImport:

    def __init__(self, database, nominal):
        self.database = database
        self.nominal = nominal

    def import_table(self, table, frame, file_name, stamp):
        table = sap_tables.canonical(table)
        name = sap_tables.database_table(table)
        names = list(sap_tables.column_names(table))
        data = sap_table_file.prepare(table, frame).drop_duplicates()
        with self.database.writing() as conn:
            if table == "MAKT":
                portuguese = list(data[data["portuguese"]][names].itertuples(index=False, name=None))
                fallback = list(data[~data["portuguese"]][names].itertuples(index=False, name=None))
                routing_repository.merge_descriptions(conn, name, names, portuguese, fallback)
            else:
                routing_repository.replace_table(conn, name, names,
                                                 list(data[names].itertuples(index=False, name=None)))
                if table == "CRHD":
                    routing_repository.replace_work_center_details(conn, sap_table_file.work_center_details(frame))
            routing_repository.log_import(conn, table, file_name, len(data), stamp)
        if table == "MAKT":
            self.nominal.update()
        return len(data)

    def import_log(self):
        return self.database.safe_read(routing_repository.import_log, {})

    def missing(self):
        log = self.import_log()
        return [t for t in sap_tables.REQUIRED_FOR_BOM if t not in log]

    def ready(self):
        return not self.missing()
