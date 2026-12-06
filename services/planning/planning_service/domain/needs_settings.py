from dataclasses import dataclass

from relowisa_shared.parameters import DEFAULTS

from .needs_limits import estimate_of

STAMP_KEYS = ("needs.", "families.needs_words")
MRP_PAGES = ("a2f", "a10")


@dataclass(frozen=True)
class MrpPage:
    controller: str
    exclude: tuple
    assembly: tuple


@dataclass(frozen=True)
class NeedsSettings:
    locations: tuple
    raw_location: str
    paint_bins: tuple
    valve_positions: tuple
    valve_depth: int
    mrp_pages: tuple
    estimate: object
    excluded_elements: tuple
    excluded_texts: tuple
    family_words: tuple
    top_pie: int
    side_rows: int

    @property
    def paint_positions(self):
        return tuple(position for _header, position in self.paint_bins)

    def mrp_page(self, key):
        return dict(self.mrp_pages)[key]


def settings_of(values=DEFAULTS):
    return NeedsSettings(
        locations=tuple(values["needs.locations"]), raw_location=str(values["needs.raw_location"]),
        paint_bins=tuple(values["needs.paint_bins"]), valve_positions=tuple(values["needs.valve_positions"]),
        valve_depth=int(values["needs.valve_depth"]),
        mrp_pages=(("a2f", MrpPage(str(values["needs.a2f_controller"]), tuple(values["needs.a2f_exclude"]),
                                   tuple(values["needs.a2f_assembly"]))),
                   ("a10", MrpPage(str(values["needs.a10_controller"]), (), tuple(values["needs.a10_assembly"])))),
        estimate=estimate_of(values), excluded_elements=tuple(values["needs.excluded_elements"]),
        excluded_texts=tuple(values["needs.excluded_texts"]), family_words=tuple(values["families.needs_words"]),
        top_pie=int(values["needs.top_pie"]), side_rows=int(values["needs.side_rows"]))


DEFAULT = settings_of()
