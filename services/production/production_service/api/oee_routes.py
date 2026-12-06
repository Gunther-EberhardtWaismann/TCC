import traceback
from datetime import date, timedelta

from relowisa_shared.parameters import for_request
from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import form, query, to_int
from relowisa_shared.web.responses import XLSX, as_json, download, go
from relowisa_shared.web.template_kit import I18nView

from ..domain import oee_sheet
from ..presenters import oee_format


class OeeRoutes:

    def __init__(self, sheets, export, views):
        self.sheets = sheets
        self.export = export
        self.views = views

    def register(self, app):
        app.route("/oee", "GET", guarded("OEE error")(self.month))
        app.route("/oee/<machine_id:int>/<day_text>", "GET", guarded("OEE sheet error")(self.sheet))
        app.route("/oee/<machine_id:int>/<day_text>", "POST", guarded("OEE save error")(self.save))
        app.route("/oee/<machine_id:int>/<day_text>/calc", "POST", self.calc)
        app.route("/oee/<machine_id:int>/<day_text>/autosave", "POST", self.autosave)
        app.route("/oee/<machine_id:int>/<day_text>/delete", "POST", guarded("OEE error")(self.delete))
        app.route("/oee/export/<machine_id:int>/<month>", "GET", guarded("OEE export error")(self.export_month))

    def month(self):
        data = self.sheets.month_page(context.actor(), to_int(query("machine")), query("month"))
        first = data["first"]
        for day in data["days"]:
            day["weekday"] = I18nView.weekday_abbr(date.fromisoformat(day["date"]))
        return self.views.render(
            "oee_month", machines=data["machines"], machine=data["machine"], days=data["days"], totals=data["totals"],
            month=first.strftime("%Y-%m"), month_title=I18nView.month_year(first),
            prev_month=(first - timedelta(days=1)).strftime("%Y-%m"),
            next_month=(first + timedelta(days=32)).strftime("%Y-%m"), today=data["today"].isoformat(),
            pct=oee_format.pct, num=oee_format.num, tone=oee_format.toner(for_request()),
            colours=oee_format.colour_values(for_request()), shift_order=oee_sheet.SHIFT_ORDER)

    def sheet(self, machine_id, day_text):
        data = self.sheets.sheet_page(machine_id, day_text, query("refresh") == "1")
        day = data["day"]
        values = for_request()
        settings = oee_format.sheet_settings(values)
        return self.views.render(
            "oee_sheet", machine=data["machine"], day=day.isoformat(), weekday=I18nView.weekday(day), meta=data["meta"],
            shifts=data["shifts"], totals=data["totals"], day_total=data["day_total"], reasons=data["reasons"],
            pns=data["pns"], area=data["area"], categories=oee_sheet.CATEGORIES,
            max_items=data["items"], sheet_settings=settings, staff_roles=oee_sheet.STAFF_ROLES,
            prev_day=(day - timedelta(days=1)).isoformat(), next_day=(day + timedelta(days=1)).isoformat(),
            today=context.actor().today().isoformat(), pct=oee_format.pct, num=oee_format.num,
            tone=oee_format.toner(values), perf=oee_format.perf, reason_select=oee_format.reason_select(data["reasons"]),
            shift_names=oee_sheet.SHIFT_NAMES, disc_label=oee_format.disc_labels(data["pns"]),
            cycle_times=data["cycle_times"])

    def save(self, machine_id, day_text):
        work_date = self.sheets.save(machine_id, day_text, form, context.actor().zone_name)
        go(f"/oee/{machine_id}/{work_date}", "oee_saved")

    @staticmethod
    def answer(work):
        try:
            return as_json(work())
        except Exception as exc:
            traceback.print_exc()
            return as_json({"error": str(exc)}, 500)

    def calc(self, machine_id, day_text):
        return self.answer(lambda: self.sheets.calc(machine_id, day_text, form))

    def autosave(self, machine_id, day_text):
        zone = context.actor().zone_name
        return self.answer(lambda: self.sheets.autosave(machine_id, day_text, form, zone))

    def delete(self, machine_id, day_text):
        work_date = self.sheets.delete(machine_id, day_text)
        go(f"/oee?machine={machine_id}&month={work_date[:7]}", "oee_deleted")

    def export_month(self, machine_id, month):
        machine, content = self.export.workbook(machine_id, month, context.actor().t)
        return download(content, f"OEE_{machine['code']}_{month}.xlsx", XLSX)
