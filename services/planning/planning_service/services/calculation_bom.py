from ..domain import bom_balance
from ..repositories import stock_repository


class CalculationBom:

    def __init__(self, database, kanbans):
        self.database = database
        self.kanbans = kanbans

    def of(self, results):
        roots = sorted({r["material"] for r in results or [] if r.get("material")})
        if not roots:
            return {}
        tree = self.kanbans.bom_down(roots)
        codes = bom_balance.codes_of(tree)
        stock = self.database.safe_read(lambda conn: stock_repository.free_stock(conn, codes), {}) if codes else {}
        return bom_balance.annotate(results, tree, stock)
