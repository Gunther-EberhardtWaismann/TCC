import traceback

from relowisa_shared.parameters import DEFAULTS

from ..domain import calendar_rules, demand_netting, schedule_lines
from ..repositories import requirements_repository


class NetDemand:

    def __init__(self, reader, positions, month, today, values=DEFAULTS):
        self.values = values
        self.reader = reader
        self.stock = positions
        self.month = month
        self.today = today
        self.field = calendar_rules.month_field(month)
        start = demand_netting.month_start(reader.setting("demand_year", today.year), month)
        self.start = start
        self.cutoff = demand_netting.backlog_cutoff(today, start)
        self.window = demand_netting.window_of(self.cutoff, start)
        self.demands = {}
        self.positions = {}
        self.net_lines = {}

    def load(self, materials, levels=None):
        codes = [m["material"] for m in materials if m.get("material")]
        try:
            elements = schedule_lines.demand_elements(self.values)
            self.demands = requirements_repository.dated_demands(self.reader.conn, codes, elements) if codes else {}
        except Exception:
            traceback.print_exc()
            self.demands = {}
        try:
            if levels is None:
                per_loop = self.stock.loop_levels()
                deepest = int(self.values["sequencing.stock_levels"])
                levels = {m["material"]: per_loop.get(m.get("loop_num"), deepest) for m in materials if m.get("material")}
            self.positions = self.stock.positions(levels)
        except Exception:
            traceback.print_exc()
            self.positions = {}

    def add_backlog(self, materials):
        demand_netting.add_backlog(materials, self.field, self.demands, self.window[0])

    def net(self, materials):
        self.net_lines = demand_netting.net_against_balance(materials, self.field, self.demands, self.positions,
                                                            self.window)

    def stock_split(self, material):
        return demand_netting.stock_split(material, self.positions)

    def lines_of(self, material):
        return self.net_lines.get(material, self.demands.get(material, []))

    def backlog_cutoff(self):
        return self.cutoff

    def needs(self, materials, levels):
        if not materials:
            return {}
        rows = [dict(m) for m in materials]
        self.load(rows, levels)
        self.add_backlog(rows)
        gross = {r["material"]: float(r.get(self.field) or 0) for r in rows}
        self.net(rows)
        return {r["material"]: {"month": float(r.get("month_demand") or 0), "backlog": float(r.get("backlog") or 0),
                                "gross": gross[r["material"]], "balance": float(r.get("balance") or 0),
                                "net": float(r.get("net_demand") or 0)} for r in rows}
