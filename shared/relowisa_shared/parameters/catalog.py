from types import MappingProxyType

from .kinds import CODE, INTEGER, NUMBER, NUMBERS, PAIRS, TEXT, WORD, WORDS, Parameter, Section

ELEMENT = r"[A-Za-z0-9.>&/_-]+"
POSITION = r"[A-Z0-9][A-Z0-9_./-]*"
FAMILY_CODE = r"[A-Z0-9_]{1,30}"
SIZE = r"\d{1,4}"


def integer(key, default, label, hint, low, high, unit=""):
    return Parameter(key=key, kind=INTEGER, default=default, label=label, hint=hint, unit=unit, low=low, high=high)


def number(key, default, label, hint, low, high, unit="", step=0.1):
    return Parameter(key=key, kind=NUMBER, default=float(default), label=label, hint=hint, unit=unit, low=low,
                     high=high, step=step)


def words(key, default, label, hint, pattern=WORD, upper=True, most=60, longest=40, lines=True):
    return Parameter(key=key, kind=WORDS, default=tuple(default), label=label, hint=hint, pattern=pattern,
                     upper=upper, most=most, longest=longest, lines=lines)


def sizes(key, default, label, hint, low, high, most=20):
    return Parameter(key=key, kind=NUMBERS, default=tuple(sorted(default)), label=label, hint=hint, low=low,
                     high=high, most=most)


def pairs(key, default, label, hint, pattern=CODE, upper=True, most=60, longest=40, key_pattern=""):
    return Parameter(key=key, kind=PAIRS, default=tuple(default), label=label, hint=hint, pattern=pattern,
                     upper=upper, most=most, longest=longest, key_pattern=key_pattern)


def text(key, default, label, hint, pattern=POSITION, longest=20):
    return Parameter(key=key, kind=TEXT, default=default, label=label, hint=hint, pattern=pattern, longest=longest)


def not_above(low_key, high_key, message):
    return lambda values: message if values[low_key] > values[high_key] else ""


def below(low_key, high_key, message):
    return lambda values: message if values[low_key] >= values[high_key] else ""


def member(item_key, list_key, message):
    return lambda values: message if values[item_key] not in values[list_key] else ""


KANBAN = Section("kanban", "Kanban calculation",
                 "Limits and proposed values of the kanban calculation, the parameters and the machine distribution.",
                 (("Calculations", "/calculations"), ("Parameters", "/parameters"), ("Machines", "/machines"),
                  ("Machine distribution", "/allocation")), (
    number("kanban.define_share", 1, "Share of the demand for the Define class",
           "With the share rule, a material with this share of the demand or more, and below the share of the Runner "
           "class, is Define.", 0, 100, "%"),
    integer("kanban.pareto_low", 70, "Lowest Pareto percentage accepted",
            "Smallest value accepted for the Pareto rule on Calculations.", 50, 99, "%"),
    integer("kanban.pareto_high", 90, "Highest Pareto percentage accepted",
            "Largest value accepted for the Pareto rule on Calculations.", 50, 99, "%"),
    integer("kanban.history_days", 10, "Days of OEE history to use the real losses",
            "With fewer days of OEE history, the safety stock uses the OEE without setup of the parameters.", 1, 365,
            "days"),
    number("kanban.max_deviation", 30, "Largest demand deviation taken from the history",
           "Used when the parameters have neither demand fluctuation nor flexible agreement.", 0, 100, "%"),
    integer("kanban.pot_days", 21, "Working days of the month without a calendar",
            "Multiplies the daily pot when neither the production calendar nor the parameters give the pot of the "
            "month.", 1, 31, "days"),
    integer("kanban.new_pot_days", 20, "Working days proposed for new parameters",
            "Used by a new set of parameters when the machine has no production calendar for the month.", 1, 31,
            "days"),
    integer("kanban.nominal_minutes", 1290, "Nominal capacity of a machine",
            "Proposed for a new machine and used when a machine has no nominal capacity.", 1, 1440, "min per day"),
    number("kanban.oee_percent", 85, "OEE of a machine without its own value",
           "Proposed for a new machine and used when neither the parameters nor the machine give an OEE.", 1, 100,
           "%"),
    number("kanban.new_rt1", 0, "RT1 proposed for new parameters",
           "Time until the empty kanban card reaches the production rail.", 0, 100000, "min", 1),
    number("kanban.new_rt2", 1290, "RT2 proposed for new parameters",
           "Time until the card is produced, influenced by the cards already on the rail.", 0, 100000, "min", 1),
    number("kanban.new_rt3", 0, "RT3 proposed for new parameters",
           "Time to prepare and supply the production line.", 0, 100000, "min", 1),
    number("kanban.new_rt4", 180, "RT4 proposed for new parameters",
           "Set-up time between lots of different nominal sizes.", 0, 100000, "min", 1),
    number("kanban.new_rt5", 2160, "RT5 proposed for new parameters",
           "Time to produce one complete kanban card.", 0, 100000, "min", 1),
    number("kanban.new_rt6", 240, "RT6 proposed for new parameters",
           "Time to deliver a manufactured kanban to the supermarket.", 0, 100000, "min", 1),
), (not_above("kanban.pareto_low", "kanban.pareto_high",
              "The lowest Pareto percentage cannot be above the highest one."),))

NEEDS = Section("needs", "Requirements indicator",
                "Estimate of minimum and maximum, MRP elements, storage locations and positions of the requirements "
                "indicator.", (("Requirements", "/indicators/requirements"),), (
    integer("needs.estimate_months", 3, "Months of demand in the estimate",
            "Materials without kanban cards get minimum and maximum from the demand of these months (backlog "
            "included).", 1, 12, "months"),
    integer("needs.estimate_days", 20, "Working days per month in the estimate",
            "Divides the average monthly demand to find the daily demand.", 1, 31, "days"),
    integer("needs.estimate_min_days", 4, "Days of demand in the estimated minimum",
            "Estimated minimum = daily demand × these days, rounded up to an even number.", 0, 90, "days"),
    integer("needs.estimate_max_days", 7, "Days of demand in the estimated maximum",
            "Estimated maximum = daily demand × these days, rounded up to an even number.", 0, 90, "days"),
    number("needs.estimate_share", 5, "Smallest share of the page for an estimate",
           "Materials with a smaller share of the demand of the page get no estimate.", 0, 100, "%"),
    words("needs.excluded_elements", ("----->", "EstDep", "Estoq.", "EstSeg", "OrdPla", "OrdPro"),
          "MRP elements that are not demand",
          "One per line, as in the MD04. These elements are left out of the demand.", pattern=ELEMENT, upper=False),
    words("needs.excluded_texts", ("MACH&", "PRE MACH", "PRE-MACH", "PRÉ-USINADO", "PRE-USINADO", "PRE USINADO",
                                   "PREUSIN", "UNFINISH", "TREATED", "TRATADO", "SUBGRUPO FICTICIO",
                                   "SWASH PLATE PRE", "DISCO BASCULANTE DISCO BASCULANTE"),
          "Descriptions left out of the indicator",
          "One per line. A requirement whose material description has one of these texts is left out.", longest=60),
    words("needs.locations", ("2090", "2091", "2092", "070"), "Storage locations shown as columns",
          "One per line, in the order of the columns.", pattern=CODE, most=12, longest=10),
    text("needs.raw_location", "2050", "Storage location of the raw material",
         "Stock of the raw material column.", pattern=CODE, longest=10),
    pairs("needs.paint_bins", (("Entrada (I1A)", "PSA_I1A"), ("Cabine (CPI)", "PSA_CPI"), ("Inspeção (IPI)", "PSA_IPI")),
          "Positions of the Painting page",
          "One per line: column title = supply area.", pattern=POSITION, upper=False, most=8),
    words("needs.valve_positions", ("PSA_VA10", "PSA_G6A"), "Supply areas of the valves",
          "A valve of the bill of materials counts when it has stock in one of these supply areas.", pattern=POSITION,
          most=12),
    integer("needs.valve_depth", 4, "Levels searched for valves",
            "Levels of the bill of materials searched below a material to find its valves.", 1, 10, "levels"),
    text("needs.a2f_controller", "L02", "MRP controller of the A2F motors page", "", pattern=CODE, longest=10),
    words("needs.a2f_exclude", ("SENSOR", "CARCACA", "CONJUNTO"), "Descriptions left out of the A2F motors page",
          "One per line."),
    words("needs.a2f_assembly", ("PSA_J1A",), "Assembly supply areas of the A2F motors page", "One per line.",
          pattern=POSITION, most=8),
    text("needs.a10_controller", "L01", "MRP controller of the A10 pumps page", "", pattern=CODE, longest=10),
    words("needs.a10_assembly", ("PSA_G6A",), "Assembly supply areas of the A10 pumps page", "One per line.",
          pattern=POSITION, most=8),
    integer("needs.top_pie", 12, "Slices of the pie chart", "Materials with the largest demand shown in the pie chart.",
            3, 30, "slices"),
    integer("needs.side_rows", 300, "Rows of the side list", "Largest number of rows in the list beside the charts.",
            10, 2000, "rows"),
), (not_above("needs.estimate_min_days", "needs.estimate_max_days",
              "The days of the estimated minimum cannot be more than the days of the estimated maximum."),))

SCHEDULE = Section("schedule", "Schedule, notes and boxes",
                   "Horizons, MRP elements of the lines, size of the notes and limits of the virtual boxes.",
                   (("Schedule", "/schedule"), ("Timeline", "/timeline"), ("Virtual boxes", "/schedule/boxes"),
                    ("Box receiving", "/schedule/receiving")), (
    sizes("schedule.horizons", (7, 15, 30, 60, 90), "Horizons offered on the Schedule",
          "Days ahead that the user can choose, separated by commas.", 1, 365, 8),
    integer("schedule.default_horizon", 15, "Horizon opened by default",
            "Must be one of the horizons offered.", 1, 365, "days"),
    words("schedule.assembly_elements", ("ResOrd", "NecDep", "SolCnt", "OrdCli", "SolOpl"),
          "MRP elements of the assembly lines", "One per line, as in the MD04. Type A on the Schedule.",
          pattern=ELEMENT, upper=False, most=20),
    words("schedule.export_elements", ("PrgRem",), "MRP elements of the export lines",
          "One per line, as in the MD04. Type E on the Schedule.", pattern=ELEMENT, upper=False, most=20),
    integer("schedule.note_length", 2000, "Longest note", "Characters accepted in a note of the Schedule or the "
            "Timeline.", 100, 4000, "characters"),
    integer("schedule.box_batch", 500, "Boxes created at once", "Largest number of virtual boxes in one creation.",
            1, 5000, "boxes"),
    integer("schedule.receiving_rows", 300, "Boxes listed on Box receiving", "", 10, 5000, "boxes"),
    integer("schedule.receive_at_once", 500, "Boxes received at once", "Largest number of boxes in one receipt.", 1,
            5000, "boxes"),
    integer("schedule.recent_boxes", 200, "Boxes listed on Virtual boxes", "", 10, 5000, "boxes"),
), (member("schedule.default_horizon", "schedule.horizons",
           "The horizon opened by default must be one of the horizons offered."),))

SEQUENCING = Section("sequencing", "Sequencing, ramps and stages",
                     "Deadlines of the sequencing, words of the material stages, ramps and levels of the bill of "
                     "materials.", (("Sequencing", "/sequencing"), ("Machine distribution", "/allocation"),
                                    ("Calculations", "/calculations")), (
    integer("sequencing.urgent_days", 3, "Days for urgent", "A card needed within these days is urgent.", 0, 60,
            "days"),
    integer("sequencing.attention_days", 7, "Days for attention", "A card needed within these days needs attention.",
            0, 90, "days"),
    words("sequencing.machined_words", ("MACH&", "UNFINISH", "PRÉ-USINAD", "PRE USINAD", "PREUSINAD", "PRE MACH",
                                        "PRE-MACH", "PREMACH"),
          "Words of pre-machined material",
          "One per line. A description with one of these words is pre-machined. Accents and case do not matter."),
    words("sequencing.treated_words", ("TREATED", "UNFINISH", "TRATAD"), "Words of treated material",
          "One per line. A description with one of these words is treated. Accents and case do not matter."),
    integer("sequencing.next_cards", 4, "Next cards shown on a machine", "", 1, 20, "cards"),
    integer("sequencing.down_levels", 4, "Levels of the bill of materials on a card", "", 1, 10, "levels"),
    integer("sequencing.down_items", 8, "Components listed on a card", "", 1, 50, "items"),
    integer("sequencing.ramp_size", 12, "Positions of a ramp", "", 1, 60, "positions"),
    integer("sequencing.ramp_per_box", 5, "Cards in one position of the ramp", "", 1, 20, "cards"),
    integer("sequencing.stock_levels", 3, "Levels below the finished part in the balance",
            "Levels of the bill of materials whose treated and pre-machined stock count in the balance of the cards.",
            1, 10, "levels"),
    integer("sequencing.leader_levels", 4, "Levels followed for the family leaders",
            "Levels of the bill of materials followed to show the components to the leader of a family.", 1, 10,
            "levels"),
), (not_above("sequencing.urgent_days", "sequencing.attention_days",
              "The days for urgent cannot be more than the days for attention."),))

SAP = Section("sap", "SAP data and sizes",
              "Kanban categories, supply areas, bill of materials of the kanbans and nominal sizes read from the "
              "descriptions.", (("Kanbans in SAP", "/sap-kanbans"), ("Materials", "/materials"),
                                ("Machine sizes", "/machine-sizes"), ("Bill of materials", "/bom")), (
    words("sap.kanban_categories", ("K", "I"), "Kanban categories (PKHD-RKSTA)",
          "One per line. Only control cycles of these categories are kanbans.", pattern=r"[A-Z0-9]{1,4}", most=10,
          longest=4),
    integer("sap.areas_shown", 2, "Supply areas shown per material", "", 1, 10, "areas"),
    integer("sap.down_depth", 15, "Levels of the bill of materials of a kanban", "", 1, 30, "levels"),
    integer("sap.down_items", 40, "Components listed below a kanban", "", 1, 500, "items"),
    sizes("sap.nominal_sizes", (45, 60, 85, 100, 28, 18, 71, 72), "Nominal sizes",
          "Numbers of the description read as nominal sizes, separated by commas.", 1, 9999, 40),
    pairs("sap.other_sizes", (("63", "60"),), "Other numbers that give a nominal size",
          "One per line: number of the description = nominal size.", pattern=SIZE, key_pattern=SIZE),
    pairs("sap.vno_sizes", (("100", "85"), ("63", "45"), ("60", "45"), ("85", "60"), ("45", "28"), ("72", "45"),
                            ("71", "45"), ("28", "18"), ("41", "28")),
          "Nominal sizes of the VNO parts", "One per line: number of the VNO description = nominal size.",
          pattern=SIZE, key_pattern=SIZE),
    words("sap.disc_words", ("DISCO", "SWASH", "BASCULANTE"), "Words of the discs",
          "One per line. A description with one of these words is a disc."),
    words("sap.swash_words", ("BASCULANTE", "SWASH", "DISCOBASC"), "Words of the swash plates",
          "One per line. Used to tell the series of the swash plates."),
))

FAMILIES = Section("families", "Family words",
                   "Words of the description that give the family of a material when the family is not filled in.",
                   (("Materials", "/materials"), ("Requirements", "/indicators/requirements"),
                    ("Departments and families", "/admin/departments")), (
    pairs("families.demand_words", (("CILINDR", "CYLINDERS"), ("CARCA", "HOUSINGS"), ("DISCO", "DISCS"),
                                    ("PLACA", "PLATES"), ("EIXO", "SHAFTS"), ("ENGRENAGEM", "GEARS"),
                                    ("VALVULA", "VALVES"), ("VÁLVULA", "VALVES")),
          "Words that give the family of a material",
          "One per line: word of the description = code of the family. Used by the demand, the cycle times and "
          "the family leaders.", pattern=FAMILY_CODE),
    pairs("families.needs_words", (("CARCA", "CARCAÇAS"), ("PLACA", "PLACAS"), ("CILINDRO", "CILINDROS"),
                                   ("EIXO", "EIXOS"), ("DISCO", "DISCOS"), ("VALVULA", "VALVULAS")),
          "Start of the description that gives the family of the requirements",
          "One per line: start of the description = family of the requirements indicator. VALVULAS marks the "
          "valves.", pattern=r"[A-ZÀ-Ý0-9 _-]{1,30}"),
))

OEE = Section("oee", "OEE and indicators",
              "Colors of the OEE, the OEE sheet, the statistics, the assembly areas and the charts per process.",
              (("OEE sheets", "/oee"), ("Production", "/indicators"), ("OEE settings", "/oee/settings"),
               ("Imports", "/imports")), (
    number("oee.good", 85, "OEE in green from", "OEE at or above this value is shown in green.", 1, 100, "%"),
    number("oee.fair", 60, "OEE in yellow from", "OEE at or above this value and below the green is yellow; below it, "
           "red.", 0, 100, "%"),
    integer("oee.max_items", 5, "Part numbers per hour of the OEE sheet", "", 1, 10, "part numbers"),
    integer("oee.retry_seconds", 5, "New try to save the OEE sheet after",
            "When the sheet cannot be saved (no connection), it tries again after these seconds.", 1, 60, "s"),
    integer("oee.stats_months", 3, "Months of the OEE statistics", "", 1, 24, "months"),
    words("oee.assembly_words", ("montagem", "bancada", "assembly", "test"), "Start of the assembly processes",
          "One per line. A process whose name starts with one of these words is assembly and test.", upper=False),
    integer("oee.process_limit", 6, "Processes with their own bar and goal",
            "With more processes in the selection, the chart adds up the pieces.", 2, 6, "processes"),
    integer("oee.history_mb", 200, "Largest OEE history file", "", 1, 2000, "MB"),
    integer("oee.history_rows", 2000000, "Most rows of an OEE history file", "", 1000, 20000000, "rows"),
), (below("oee.fair", "oee.good", "The OEE in yellow must start below the OEE in green."),))

TV = Section("tv", "TV panel and carousels",
             "How often the TV panel and the carousels look for new numbers, and the size of their charts.",
             (("TV panel", "/indicators/tv"), ("Indicator carousels", "/admin/carousels")), (
    integer("tv.poll_seconds", 10, "Look for new numbers every", "", 3, 300, "s"),
    integer("tv.renew_minutes", 5, "Read the whole panel again every", "Even without new numbers.", 1, 120, "min"),
    integer("tv.offline_seconds", 60, "Longest wait without connection", "", 10, 600, "s"),
    integer("tv.relogin_minutes", 10, "Shortest time between two sign-ins",
            "When the sign-in of the TV ends, the page is opened again at most once in this time.", 1, 120, "min"),
    integer("tv.idle_seconds", 6, "Hide the pointer and the buttons after", "", 2, 120, "s"),
    integer("tv.chart_height", 270, "Height of the chart of the TV panel", "", 160, 800, "px"),
    integer("tv.slide_seconds", 20, "Time of a new slide of a carousel", "", 5, 600, "s"),
    integer("tv.carousel_chart_height", 520, "Height of the charts of the carousels", "", 200, 900, "px"),
))

SHIFTS = Section("shifts", "Shift simulator",
                 "Months read by the shift simulator and the OEE up to which a shift absorbs the pieces of a removed "
                 "shift.", (("Shift simulator", "/indicators/shifts"), ("OEE sheets", "/oee"),
                            ("Piece goals", "/oee/goals")), (
    integer("shifts.months", 2, "Months of history of the simulator",
            "Complete months before the current one that the simulator reads when no month is chosen.", 1, 12,
            "months"),
    number("shifts.reference_oee", 85, "OEE up to which a shift absorbs pieces",
           "A shift takes pieces of a removed shift up to this OEE, or up to the OEE goal of its machine when the "
           "goal is higher.", 1, 100, "%"),
))

LISTS = Section("lists", "Lists and limits",
                "Rows shown in the lists and limits of the bill of materials, the SQL query, the tabs and the "
                "administration.", (("Materials", "/materials"), ("Requirements calendar", "/requirements-calendar"),
                                    ("Kanbans in SAP", "/sap-kanbans"), ("Bill of materials", "/bom"),
                                    ("SQL query", "/query")), (
    integer("lists.per_page", 100, "Rows per page of the master data", "Materials, machines and loops.", 10, 1000,
            "rows"),
    integer("lists.calendar_rows", 50, "Rows per page of the SAP lists", "Requirements calendar, stock and requirements.",
            10, 1000, "rows"),
    integer("lists.sap_kanban_rows", 1000, "Rows of Kanbans in SAP", "", 50, 10000, "rows"),
    integer("lists.preview_rows", 400, "Rows of the preview of a file", "", 10, 5000, "rows"),
    integer("lists.customers", 500, "Customers offered in the filters", "", 10, 5000, "customers"),
    integer("lists.bom_rows", 400, "Rows of each material in the bill of materials", "", 50, 5000, "rows"),
    integer("lists.bom_nodes", 5000, "Materials of the relations of the bill of materials", "", 500, 50000,
            "materials"),
    integer("lists.bom_depth", 15, "Levels of the bill of materials tree", "", 1, 30, "levels"),
    integer("lists.sql_rows", 2000, "Rows of the SQL query", "", 10, 20000, "rows"),
    integer("lists.top_tabs", 12, "Pages kept in the tabs of the top bar", "", 1, 30, "pages"),
    integer("lists.unknown_groups", 40, "Groups without a link kept from a sign-in", "", 5, 500, "groups"),
    integer("lists.link_rows", 500, "Rows of Plant links", "", 50, 5000, "rows"),
    integer("lists.confirmation_rows", 500, "Rows of the comparison with the SAP confirmations", "", 50, 5000,
            "rows"),
    integer("lists.unlinked_rows", 200, "Groups of the AD without a link listed", "", 10, 2000, "groups"),
))

SECTIONS = (KANBAN, NEEDS, SCHEDULE, SEQUENCING, SAP, FAMILIES, OEE, TV, SHIFTS, LISTS)
SECTION_BY_KEY = MappingProxyType({s.key: s for s in SECTIONS})
PARAMETERS = tuple(p for s in SECTIONS for p in s.parameters)
BY_KEY = MappingProxyType({p.key: p for p in PARAMETERS})
