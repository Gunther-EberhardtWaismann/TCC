from contextlib import contextmanager

from relowisa_shared.parameters import FIXED
from relowisa_shared.platform import CLASS_DEFINE, CLASS_EXOTIC, CLASS_NO_DEMAND, CLASS_RUNNER

from ..domain import kanban_math
from ..repositories import settings_repository
from .kanban_calculation import KanbanCalculation
from .planning_reader import PlanningReader


def machine_summary(results, loop, month):
    with_demand = [r for r in results if r["classification"] != CLASS_NO_DEMAND]

    def count(label):
        return sum(1 for r in results if r["classification"] == label)

    return {"scope": "machine", "loop": loop, "evaluation_month": month, "total_materials": len(results),
            "runners": count(CLASS_RUNNER), "exotics": count(CLASS_EXOTIC), "defines": count(CLASS_DEFINE),
            "no_demand": count(CLASS_NO_DEMAND), "total_kanbans": sum(r["kanbans"] for r in with_demand),
            "total_pieces": sum(r["total_kanban_pieces"] for r in with_demand)}


class KanbanCalculator:

    def __init__(self, database, oee, positions, distribution, parameters=FIXED):
        self.database = database
        self.oee = oee
        self.positions = positions
        self.distribution = distribution
        self.parameters = parameters

    @contextmanager
    def calculation(self, month, today):
        with self.database.reading() as conn:
            yield KanbanCalculation(PlanningReader(conn, self.oee), self.positions, self.distribution, self.oee,
                                    month, today, self.parameters.current())

    def runner_rule(self):
        with self.database.reading() as conn:
            return kanban_math.runner_rule(
                settings_repository.get(conn, "runner_rule", "pareto"),
                settings_repository.get(conn, "runner_pareto_percent", kanban_math.DEFAULT_PARETO_PERCENT),
                settings_repository.get(conn, "runner_share_percent", kanban_math.RUNNER_SHARE_PERCENT),
                kanban_math.pareto_limits(self.parameters.current()))

    def save_rule(self, rule, pareto, share):
        with self.database.writing() as conn:
            settings_repository.put(conn, "runner_rule", rule if rule in kanban_math.RULES else "pareto")
            low, high = kanban_math.pareto_limits(self.parameters.current())
            settings_repository.put(conn, "runner_pareto_percent", min(high, max(low, pareto)))
            settings_repository.put(conn, "runner_share_percent", max(0, share))

    def calculate(self, month, loop, machine_id, now):
        self.distribution.ensure(month, now)
        with self.calculation(month, now.date()) as calc:
            if machine_id == 0:
                results = calc.calculate_loop(loop)
                report = calc.loop_report(loop)
                return results, dict(report, applied_oee_percent=report.get("applied_oee", 0) * 100, scope="loop")
            results = calc.calculate_machine(machine_id, loop)
            return results, machine_summary(results, loop, month)

    def calculate_loops(self, month, today, loops):
        results, warnings = {}, []
        with self.calculation(month, today) as calc:
            for number in loops:
                try:
                    results[number] = calc.calculate_loop(number)
                except Exception as exc:
                    warnings.append(f"Loop {number} was not calculated: {exc}")
        return results, warnings
