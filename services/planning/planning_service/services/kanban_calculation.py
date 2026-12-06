import math
import traceback

from relowisa_shared.parameters import DEFAULTS
from relowisa_shared.platform import CLASS_EXOTIC, CLASS_NO_DEMAND

from ..domain import calendar_rules, demand_netting, kanban_math
from ..domain.errors import PlanningError
from .net_demand import NetDemand

CALCULATION_ERRORS = (TypeError, ValueError, ZeroDivisionError, KeyError)


class KanbanCalculation:

    def __init__(self, reader, positions, distribution, oee, month, today, values=DEFAULTS):
        self.values = values
        self.reader = reader
        self.distribution = distribution
        self.oee = oee
        self.month = str(month)
        self.today = today
        self.field = calendar_rules.month_field(month)
        self.netting = NetDemand(reader, positions, month, today, values)
        self.loops_data = {}
        self.factor = 1.0
        self.pot_cache, self.loss_cache, self.machine_pots = {}, {}, {}

    def runner_rule(self):
        return kanban_math.runner_rule(self.reader.setting("runner_rule", "pareto"),
                                       self.reader.setting("runner_pareto_percent", kanban_math.DEFAULT_PARETO_PERCENT),
                                       self.reader.setting("runner_share_percent", kanban_math.RUNNER_SHARE_PERCENT),
                                       kanban_math.pareto_limits(self.values))

    def materials_of(self, loop_num=None, machine_id=None):
        try:
            rows = self.distribution.materials_of(self.reader, self.month, loop_num=loop_num, machine_id=machine_id)
        except Exception:
            traceback.print_exc()
            rows = (self.reader.materials_by_machine(machine_id) if machine_id is not None
                    else self.reader.materials_by_loop(loop_num))
        rule = self.reader.finished_rule()
        cycles = self.reader.machine_cycle_times()
        return [kanban_math.on_machine(m, cycles) for m in rows or []
                if rule.is_finished(m.get("material"), m.get("description"))]

    def prepare(self, materials):
        self.pot_cache, self.loss_cache, self.machine_pots = {}, {}, {}
        self.netting.load(materials)
        self.netting.add_backlog(materials)
        self.netting.net(materials)
        kanban_math.split_demand(materials, self.field)
        kanban_math.machine_shares(materials)
        return sum(float(m.get(self.field) or 0) for m in materials)

    def calculate_loop(self, loop_num):
        machines = self.reader.machines(loop_num)
        if not machines:
            raise PlanningError(f"No machine found for loop {loop_num}")
        materials = self.materials_of(loop_num=loop_num)
        if not materials:
            raise PlanningError(f"No material found for loop {loop_num}")
        total_demand = self.prepare(materials)
        kanban_math.classify(materials, self.field, self.runner_rule())
        capacity = self.reader.loop_capacity(loop_num, self.month)
        average_tc = kanban_math.weighted_average_tc(materials)
        machine_params = {}
        for machine in machines:
            params = self.reader.parameters(machine["id"], loop_num, self.month)
            if params:
                machine_params[machine["id"]] = params
        usage = kanban_math.capacity_usage(materials, self.field, capacity, list(machine_params.values()))
        self.factor = usage["factor"]
        results = [self.calculate_material(m, machine_params, capacity, average_tc, loop_num) for m in materials]
        self.loops_data[loop_num] = {"results": results, "capacity": capacity, "average_tc": average_tc,
                                     "usage": usage, "total_demand": total_demand, "machines": machines,
                                     "machine_count": len(machines)}
        return results

    def calculate_machine(self, machine_id, loop_num):
        machine = self.reader.machine(machine_id)
        if not machine:
            raise PlanningError(f"Machine {machine_id} not found")
        materials = self.materials_of(machine_id=machine_id)
        if not materials:
            raise PlanningError(f"No material found for machine {machine_id}")
        machine_demand = self.prepare(materials)
        kanban_math.classify(materials, self.field, self.runner_rule(), with_define=True,
                             define_share=self.values["kanban.define_share"])
        params = self.reader.parameters(machine_id, loop_num, self.month)
        if not params:
            raise PlanningError(f"Parameters not configured for machine {machine_id}, loop {loop_num}, "
                                f"month {self.month}")
        capacity = self.reader.machine_capacity(machine_id, loop_num, self.month, params)
        average_tc = kanban_math.weighted_average_tc(materials)
        usage = kanban_math.capacity_usage(materials, self.field, capacity, [params])
        self.factor = usage["factor"]
        results = [self.calculate_material(m, {machine_id: params}, capacity, average_tc, loop_num) for m in materials]
        self.loops_data.setdefault(loop_num, {})[machine_id] = {
            "results": results, "capacity": capacity, "average_tc": average_tc, "usage": usage,
            "total_demand": machine_demand, "machine_code": machine["code"]}
        return results

    def pot_dates(self, machine_id, loop_num):
        key = (machine_id, loop_num)
        if key not in self.pot_cache:
            days = self.reader.pot_days(machine_id, loop_num, self.month) or []
            self.pot_cache[key] = sorted({int(d["date"][8:10]) for d in days if d.get("produce")})
        return self.pot_cache[key]

    def machine_pot(self, machine_id, loop_num, params):
        key = (machine_id, loop_num)
        if key not in self.machine_pots:
            try:
                average = float(self.reader.monthly_pot(machine_id, loop_num, self.month).get("pot_average") or 0)
            except CALCULATION_ERRORS:
                average = 0.0
            self.machine_pots[key] = kanban_math.machine_pot(average, params)
        return self.machine_pots[key]

    def withdrawal_amount(self, material, machine_id, loop_num, rt_loop, daily_pot):
        year = str(self.reader.setting("demand_year", self.today.year))
        prefix = f"{year}-{self.month.zfill(2)}"
        return kanban_math.best_window(self.pot_dates(machine_id, loop_num), self.netting.lines_of(material), prefix,
                                       rt_loop, daily_pot)

    def oee_losses(self, machine_code, daily_pot):
        if not machine_code or daily_pot <= 0:
            return None
        key = (machine_code, round(daily_pot))
        if key not in self.loss_cache:
            history = self.oee.daily_history([machine_code], self.today.isoformat(), 60)
            try:
                self.loss_cache[key] = kanban_math.losses_of(history.get(str(machine_code)) or [], daily_pot,
                                                             self.values["kanban.history_days"])
            except CALCULATION_ERRORS:
                self.loss_cache[key] = None
        return self.loss_cache[key]

    def pull_amount(self, material, params, rt_loop, loop_num, demand):
        peak = float(params.get("max_pull_total") or 0)
        share = float(material.get("machine_share") or 0)
        if peak <= 0 or share <= 0 or rt_loop <= 0 or demand <= 0:
            return 0.0
        pot = self.machine_pot(material.get("machine_id", 0), loop_num, params)
        return kanban_math.pull_amount(peak, share, rt_loop, pot, demand, self.factor)

    def withdrawal(self, material, params, rt, loop_num, daily_pot, demand):
        wa = self.withdrawal_amount(material.get("material", ""), material.get("machine_id", 0), loop_num, rt, daily_pot)
        wa *= self.factor * min(1.0, float(material.get("split_share", 1.0) or 0))
        basis = "plan"
        pull = self.pull_amount(material, params, rt, loop_num, demand)
        if pull > wa:
            wa, basis = pull, "pull"
        if wa <= 0 and "max_pull_total" not in params and (params.get("max_pull") or 0) > 0:
            wa, basis = float(params["max_pull"]), "parameter"
        return wa, basis

    def base_of(self, material, loop_num):
        return {"machine_id": material.get("machine_id", 0), "machine_code": material.get("machine_code", ""),
                "loop_num": loop_num, "material": material.get("material", ""),
                "description": material.get("description", ""), "classification": material.get("kanban_class", ""),
                "below_npk": bool(material.get("below_npk")),
                "split_share": round(float(material.get("split_share", 1.0) or 0) * 100, 1)}

    def calculate_material(self, material, machine_params, capacity, average_tc, loop_num):
        demand = float(material.get(self.field) or 0) * self.factor
        classification = material.get("kanban_class", "")
        base = self.base_of(material, loop_num)
        if demand == 0 or classification == CLASS_NO_DEMAND:
            return kanban_math.no_demand_result(base, material,
                                                kanban_math.stock_fields(self.netting.stock_split(material), 0))
        params = machine_params.get(material.get("machine_id", 0)) or kanban_math.proposed_params(self.values)
        pot_days = capacity.get("pot_days", 0)
        pieces_per_day = demand / pot_days if pot_days > 0 else 0
        npk = material.get("pieces_per_cart") or 1
        daily_pot = capacity.get("avg_daily_pot", 0)
        takt_time = daily_pot / pieces_per_day if pieces_per_day > 0 and daily_pot > 0 else 0
        lot_size = int(material.get("lot_size") or 0)
        exotic = classification == CLASS_EXOTIC
        if exotic:
            npk, lot_size = kanban_math.exotic_card(npk, lot_size, demand)
        rt = kanban_math.rt_loop(material, params, npk)
        re = rt / (takt_time * npk) if takt_time > 0 and npk > 0 else 0
        lo = kanban_math.lot_coverage(lot_size, npk)
        wa, wa_basis = self.withdrawal(material, params, rt, loop_num, daily_pot, demand)
        wi = kanban_math.withdrawal_coverage(re, lo, wa, npk)
        deviation = kanban_math.demand_deviations(material, self.month)[0]
        losses = self.oee_losses(material.get("machine_code", ""), daily_pot) if takt_time > 0 and npk > 0 else None
        sa1, sa2, sa3, sa_info = kanban_math.safety((rt, takt_time, npk, re, wa, daily_pot, deviation), params, losses,
                                                    self.values["kanban.max_deviation"])
        sa_total = sa1 + sa2 + sa3
        if exotic:
            kanbans = math.ceil(demand / npk) if npk > 0 else 1
            total_pieces, market_min, market_max = demand, 0, 0
        else:
            kanbans, total_pieces = kanban_math.final_kanbans(re, lo, wi, sa_total, npk)
            market_min, market_max = kanban_math.market_limits(sa_total, npk, total_pieces)
        stock = kanban_math.stock_fields(self.netting.stock_split(material), pieces_per_day)
        return {
            **base, "share_percent": round(material.get("share_percent", 0), 2),
            "pot_share_percent": round(material.get("pot_share_percent", 0), 2), "monthly_demand": demand,
            "month_demand": material.get("month_demand", 0), "backlog": material.get("backlog", 0),
            "material_tc": material.get("cycle_time", 0), "weighted_tc": round(material.get("weighted_tc", 0), 4),
            "npk": npk, "pieces_per_day": round(pieces_per_day, 2), "takt_time": round(takt_time, 2),
            "rt_loop": round(rt, 2), "re": round(re, 2), "lo": round(lo, 2), "wi": round(wi, 2), "wa": round(wa, 1),
            "wa_basis": wa_basis, "sa1": round(sa1, 2), "sa2": round(sa2, 2), "sa3": round(sa3, 2),
            "sa_total": round(sa_total, 2), "sa_basis": sa_info, "kanbans": kanbans,
            "total_kanban_pieces": total_pieces, "stock_days": round(stock["stock_days"], 1),
            **{k: v for k, v in stock.items() if k != "stock_days"}, "market_min": market_min,
            "market_max": market_max,
            "chute_max": kanban_math.chute_max(float(params.get("rt2") or 0), takt_time, npk, sa1, sa2),
        }

    def loop_report(self, loop_num):
        if loop_num not in self.loops_data:
            raise PlanningError(f"No calculation found for loop {loop_num}")
        data = self.loops_data[loop_num]
        oee_values = []
        for machine in data["machines"]:
            params = self.reader.parameters(machine["id"], loop_num, self.month)
            if params and params.get("oee_without_setup"):
                oee_values.append(params["oee_without_setup"])
        return kanban_math.loop_report(loop_num, self.month, data, oee_values)

    def backlog_cutoff(self):
        return self.netting.backlog_cutoff()

    def backlog_of(self, material):
        return demand_netting.backlog_of(self.netting.demands.get(material, []), self.netting.window[0])
