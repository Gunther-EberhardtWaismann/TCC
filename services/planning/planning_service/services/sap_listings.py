from relowisa_shared.parameters import FIXED

from ..domain import requirement_calendar
from ..repositories import requirements_repository, stock_repository


class SapListings:

    def __init__(self, database, parameters=FIXED):
        self.database = database
        self.parameters = parameters

    def page(self, counter, reader, columns, request):
        page, filters, order_by, order_dir, scope = request
        order_by = order_by if order_by in columns else "material"
        scoped = dict(filters, __scope__=scope)
        size = int(self.parameters.current()["lists.calendar_rows"])
        with self.database.reading() as conn:
            total = counter(conn, scoped)
            page, pages = requirement_calendar.page_numbers(total, page, size)
            rows = reader(conn, size, (page - 1) * size, scoped, order_by, order_dir)
        return {"rows": rows, "page": page, "pages": pages, "total": total, "filters": filters, "order_by": order_by,
                "order_dir": order_dir}

    def stock(self, request):
        return self.page(stock_repository.count_filtered, stock_repository.page, stock_repository.STOCK_COLUMNS,
                         request)

    def requirements(self, request):
        return self.page(requirements_repository.count, requirements_repository.page,
                         requirements_repository.REQUIREMENT_COLUMNS, request)
