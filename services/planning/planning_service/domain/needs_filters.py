from dataclasses import dataclass, replace

MONTH_NUMBERS = tuple(str(n) for n in range(1, 13))


@dataclass(frozen=True)
class NeedsFilters:
    elements: tuple = ()
    customers: tuple = ()
    year: str = ""
    month: str = ""
    text: str = ""
    mp_text: str = ""
    tn: str = ""
    planner: str = ""

    def changed(self, **values):
        return replace(self, **values)


def valid_month(value):
    return value if value in MONTH_NUMBERS else ""
