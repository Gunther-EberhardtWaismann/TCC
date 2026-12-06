from dataclasses import dataclass, field

from ..domain import goal_names
from ..domain.errors import ProductionError
from ..repositories import areas_repository, goals_repository
from .leader_scope import ProcessScope


@dataclass(frozen=True)
class GoalImportResult:
    saved: object
    left_out: int = 0
    matched: dict = field(default_factory=dict)
    unknown: list = field(default_factory=list)

    @property
    def rows(self):
        return len(self.saved)

    def describe(self):
        count = self.saved["process"].nunique() if len(self.saved) else 0
        parts = [f"{count} process{'' if count == 1 else 'es'}, {self.saved['day'].min()} to {self.saved['day'].max()}"
                 if len(self.saved) else "no goal saved"]
        if self.left_out:
            parts.append(f"{self.left_out} rows of processes of other departments or families were left out")
        if self.matched:
            parts.append("names matched to the areas: "
                         + ", ".join(f"{written} → {area}" for written, area in sorted(self.matched.items())))
        if self.unknown:
            parts.append("not an area or a process of the indicators (saved as written): " + ", ".join(self.unknown))
        return "; ".join(parts)


class PieceGoals:

    def __init__(self, database, catalog):
        self.database = database
        self.catalog = catalog

    def names(self, conn):
        return goal_names.known_names(areas_repository.names(conn), [n for n, _p in self.catalog.processes(conn)])

    def real_names(self, conn):
        listed = self.catalog.processes(conn, with_goals=False)
        return goal_names.known_names(areas_repository.names(conn), [n for n, _p in listed])

    def scope(self, conn, view):
        return ProcessScope.of(conn, view, self.catalog)

    def page(self, view, today, process, year, month, can_change):
        with self.database.reading() as conn:
            scope = self.scope(conn, view)
            listed = [(name, pdcl) for name, pdcl in self.catalog.processes(conn) if scope.visible(name)]
            known = self.names(conn)
            may_change = scope.editable
            process = known.get(goal_names.key(process), "") if process else ""
            if process not in {name for name, _pdcl in listed}:
                mine = [name for name, _pdcl in listed if can_change and may_change(name)]
                process = (mine or [name for name, _pdcl in listed] or [""])[0]
            year = year if year in goal_names.YEARS else today.year
            month = month if 1 <= month <= 12 else today.month
            values = self.month_values(conn, process, year, month) if process else {}
            editable = bool(process) and can_change and may_change(process)
            years = goal_names.year_choices(goals_repository.stored_years(conn), year, today.year)
        groups = []
        for name, pdcl in listed:
            if not groups or groups[-1][0] != pdcl:
                groups.append((pdcl, []))
            groups[-1][1].append(name)
        return {"groups": groups, "process": process, "year": year, "month": month, "values": values,
                "editable": editable, "years": years}

    @staticmethod
    def month_values(conn, process, year, month):
        days = goal_names.month_days(year, month)
        rows = goals_repository.between(conn, days[0].isoformat(), days[-1].isoformat())
        return goal_names.month_values(rows, process)

    def save(self, view, process_text, year, month, posted):
        with self.database.writing() as conn:
            process = self.names(conn).get(goal_names.key(process_text))
            if not process:
                raise ProductionError("Unknown area: choose one of the list.")
            if year not in goal_names.YEARS or not 1 <= month <= 12:
                raise ProductionError("Invalid year or month.")
            scope = self.scope(conn, view)
            if not scope.visible(process) or not scope.editable(process):
                raise ProductionError("You cannot change goals of other departments or product families.")
            values = {}
            for day in goal_names.month_days(year, month):
                text = posted(f"d_{day.day}")
                if text is None:
                    continue
                pieces = None if text == "" else goal_names.number(text)
                if text != "" and (pieces is None or pieces < 0):
                    raise ProductionError(f"Day {day.day}: the goal must be a number of pieces, 0 or more.")
                values[day.day] = pieces
            self.save_month(conn, process, year, month, values)
        return process

    @staticmethod
    def save_month(conn, process, year, month, values):
        chosen = goal_names.chosen_days(year, month, values)
        if not chosen:
            return 0
        names = goal_names.spellings(goals_repository.stored_names(conn), process)
        goals_repository.delete_days(conn, names, sorted(chosen))
        kept = [(process, day, pieces) for day, pieces in sorted(chosen.items()) if pieces is not None]
        goals_repository.insert(conn, kept)
        return len(kept)

    def import_frame(self, frame, view):
        with self.database.writing() as conn:
            frame, matched, unknown = goal_names.match_names(frame, self.names(conn), self.real_names(conn))
            scope = self.scope(conn, view)
            keep = frame if view.user.admin else frame[frame["process"].map(scope.editable)]
            rows = list(keep[["process", "day", "pieces"]].itertuples(index=False, name=None))
            stored = goals_repository.stored_names(conn)
            goals_repository.delete_pairs(conn, goal_names.doomed_spellings(stored, rows, matched))
            goals_repository.upsert(conn, rows)
        return GoalImportResult(saved=keep, left_out=len(frame) - len(keep), matched=matched, unknown=unknown)
