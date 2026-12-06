import re
from dataclasses import dataclass

from . import checks as c


@dataclass(frozen=True)
class Rule:
    methods: tuple
    pattern: re.Pattern
    check: object


TABLE = (
    (("GET", "POST"), r"/(static/.*|favicon\.ico|health)", None),
    (("GET", "POST"), r"/admin(/.*)?", c.admin),
    (("GET", "POST"), r"/plant", c.anyone),
    (("GET",), r"/departments", c.anyone),
    (("POST",), r"/departments/families", c.department_manager),
    (("GET", "POST"), r"/(query|database(/.*)?|bom/rebuild)", c.admin),
    (("GET", "POST"), r"/audit(/.*)?", c.admin),
    (("GET",), r"/imports/template/.*", c.anyone),
    (("GET",), r"/imports", c.imports_page),
    (("POST",), r"/imports/(pkhd|pkps|process-goals|confirmations|cycle-times|stock-limits|oee-history)", c.import_rule),
    (("POST",), r"/(stock|requirements)/import", c.import_rule),
    (("POST",), r"/bom/import", c.import_rule),
    (("GET",), r"/sap-kanbans(/export\.xlsx)?", c.anyone),
    (("GET", "POST"), r"/imports(/.*)?", c.admin),
    (("GET", "POST"), r"/(assistant(/.*)?|language)", c.anyone),
    (("POST",), r"/materials/sync-demand", c.admin),
    (("POST",), r"/materials/(cycle-times|import|import/preview)", c.import_rule),
    (("POST",), r"/materials/assign", c.manager),
    (("GET", "POST"), r"/materials/new", c.family_new),
    (("GET", "POST"), r"/materials/(?P<id>\d+)/edit", c.material_edit),
    (("POST",), r"/materials/(?P<id>\d+)/delete", c.material_delete),
    (("GET", "POST"), r"/machines/new", c.machine_new),
    (("GET", "POST"), r"/machines/(?P<id>\d+)/edit", c.machine_edit),
    (("POST",), r"/machines/(?P<id>\d+)/delete", c.machine_own),
    (("POST",), r"/machine-sizes", c.manager),
    (("POST",), r"/npk-rules", c.family_new),
    (("POST",), r"/devices", c.family_new),
    (("POST",), r"/machine-sizes/(?P<id>\d+)/setup", c.machine_own),
    (("GET",), r"/machine-sizes/(?P<id>\d+)/setup", c.machine_visible),
    (("GET",), r"/pot-calendar/(?P<id>\d+)/\d+/[^/]+", c.machine_visible),
    (("GET",), r"/oee/(export/)?(?P<id>\d+)/[^/]+", c.machine_visible),
    (("GET",), r"/(api/)?loops/(?P<id>\d+)/(materials|machines|parameters)", c.loop_visible),
    (("GET", "POST"), r"/loops/new", c.family_new),
    (("GET", "POST"), r"/loops/(?P<id>\d+)/edit", c.loop_edit),
    (("POST",), r"/loops/(?P<id>\d+)/delete", c.loop_own),
    (("GET", "POST"), r"/parameters/new", c.parameter_new),
    (("GET", "POST"), r"/parameters/(?P<id>\d+)/edit", c.parameter_edit),
    (("POST",), r"/parameters/(?P<id>\d+)/delete", c.parameter_own),
    (("POST",), r"/pot-calendar/save", c.parameter_new),
    (("POST",), r"/calculations", c.calculation),
    (("POST",), r"/allocation", c.manager),
    (("POST",), r"/calculations/rule", c.admin),
    (("POST",), r"/sequencing/board(/reset)?", c.family_board),
    (("POST",), r"/schedule/done", c.anyone),
    (("POST",), r"/schedule/notes(/\d+(/delete)?)?", c.anyone),
    (("POST",), r"/schedule/(boxes|receiving)(/.*)?", c.anyone),
    (("POST",), r"/areas", c.areas_write),
    (("POST",), r"/oee/(?P<id>\d+)/[^/]+(/(calc|autosave|delete))?", c.oee_sheet),
    (("POST",), r"/oee/settings", c.admin),
    (("POST",), r"/oee/goals/import", c.import_rule),
    (("POST",), r"/oee/goals", c.manager),
)

RULES = tuple(Rule(methods, re.compile(pattern), check) for methods, pattern, check in TABLE)
