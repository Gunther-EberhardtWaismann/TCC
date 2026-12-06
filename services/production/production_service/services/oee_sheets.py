from datetime import date, datetime, timedelta
from types import MappingProxyType

from relowisa_shared.parameters import FIXED
from relowisa_shared.timekeeping import clock

from ..domain import oee_sheet
from ..domain.errors import ProductionError
from ..repositories import machines_repository, materials_repository, oee_settings_repository, sheets_repository
from . import area_directory

MACHINE_SCOPE = MappingProxyType({"plant": "plant_id", "machine": "code", "loop": "loop_num", "machine_id": "id"})


def month_first(text, today):
    try:
        return datetime.strptime((text or "") + "-01", "%Y-%m-%d").date()
    except ValueError:
        return today.replace(day=1)


def month_last(first):
    return date(first.year + (first.month == 12), first.month % 12 + 1, 1) - timedelta(days=1)


def blank_sheet(machine_id, work_date):
    return {"id": None, "machine_id": machine_id, "work_date": work_date, "process": "", "notes": "", "staffing": {},
            "updated_at": None}


def required_day(text):
    day = oee_sheet.parse_day(text)
    if not day:
        raise ProductionError("Invalid date, use YYYY-MM-DD")
    return day


class OeeSheets:

    def __init__(self, database, replica, parameters=FIXED):
        self.database = database
        self.replica = replica
        self.parameters = parameters

    def most_items(self):
        return int(self.parameters.current()["oee.max_items"])

    def find_machine(self, machine_id):
        with self.database.reading() as conn:
            found = machines_repository.find(conn, machine_id)
        if found is None and self.replica.refresh(force=True):
            with self.database.reading() as conn:
                found = machines_repository.find(conn, machine_id)
        if found is None:
            raise ProductionError("Machine not found")
        return found

    @staticmethod
    def load(conn, machine_id, work_date):
        meta = blank_sheet(machine_id, work_date)
        rows = []
        sheet = sheets_repository.find(conn, machine_id, work_date)
        if sheet:
            meta.update(sheet)
            rows = sheets_repository.rows_of(conn, sheet["id"])
        if not rows:
            return meta, oee_sheet.rows_from_layout(oee_settings_repository.layout(conn, machine_id))
        return meta, oee_sheet.ordered(rows)

    @staticmethod
    def cycle_times(conn, rows, machine_id):
        return materials_repository.cycle_times(conn, oee_sheet.item_materials(rows), machine_id)

    @staticmethod
    def reasons(conn):
        result = {category: [] for category, _label in oee_sheet.CATEGORIES}
        for category, name in oee_settings_repository.active_reasons(conn):
            result.setdefault(category, []).append(name)
        return result

    def month_days(self, conn, machine_id, first):
        last = month_last(first)
        sheets = sheets_repository.month_ids(conn, machine_id, first.isoformat(), last.isoformat())
        saved = sheets_repository.saved_rows(conn, sheets.values()) if sheets else {}
        tcs = materials_repository.cycle_times(conn, [m for rows in saved.values()
                                                      for m in oee_sheet.item_materials(rows)], machine_id)
        layout = None
        days = []
        for n in range(last.day):
            day = first + timedelta(days=n)
            iso = day.isoformat()
            entry = {"date": iso, "day": day.day, "saved": iso in sheets, "oee": {}, "day_oee": None, "good": 0,
                     "scrap": 0, "loss": 0, "target": 0}
            if entry["saved"]:
                rows = saved.get(sheets[iso])
                if not rows:
                    layout = layout if layout is not None else oee_settings_repository.layout(conn, machine_id)
                    rows = oee_sheet.rows_from_layout(layout)
                totals, total = oee_sheet.calculate(oee_sheet.ordered(rows), tcs)
                entry["oee"] = {s: t["oee"] for s, t in totals.items()}
                entry.update(day_oee=total["oee"], good=total["good"], scrap=total["scrap"], loss=total["loss"],
                             target=total["target"])
            days.append(entry)
        return days

    def month_page(self, actor, machine_id, month_text):
        today = actor.today()
        first = month_first(month_text, today)
        scope, args = actor.scope_sql(MACHINE_SCOPE)
        with self.database.reading() as conn:
            machines = machines_repository.active_in_scope(conn, scope, args)
            machine_id = machine_id or (machines[0]["id"] if machines else 0)
            machine = next((m for m in machines if m["id"] == machine_id), None)
            days = self.month_days(conn, machine_id, first) if machine else []
        return {"machines": machines, "machine": machine, "days": days,
                "totals": oee_sheet.month_totals(days) if machine else None, "first": first, "today": today}

    def sheet_page(self, machine_id, day_text, refresh):
        day = required_day(day_text)
        machine = self.find_machine(machine_id)
        with self.database.reading() as conn:
            meta, rows = self.load(conn, machine_id, day.isoformat())
            defaults = area_directory.header_defaults(conn, machine)
            oee_sheet.with_header_defaults(meta, defaults, refresh)
            tcs = self.cycle_times(conn, rows, machine_id)
            totals, day_total = oee_sheet.calculate(rows, tcs)
            reasons = self.reasons(conn)
            pns = materials_repository.part_numbers(conn, machine_id)
        known = {p["material"]: float(p["cycle_time"] or 0) for p in pns}
        known.update(tcs)
        shifts = [(s, oee_sheet.SHIFT_NAMES[s], [r for r in rows if r["shift"] == s]) for s in oee_sheet.SHIFT_ORDER
                  if any(r["shift"] == s for r in rows)]
        return {"machine": machine, "day": day, "meta": meta, "shifts": shifts, "totals": totals,
                "day_total": day_total, "reasons": reasons, "pns": pns, "area": defaults["area"],
                "cycle_times": known, "items": oee_sheet.item_count(rows, self.most_items())}

    def posted_rows(self, conn, machine_id, work_date, get):
        _meta, skeleton = self.load(conn, machine_id, work_date)
        return oee_sheet.parse_form(get, skeleton, self.most_items())

    def save(self, machine_id, day_text, get, zone_name):
        work_date = required_day(day_text).isoformat()
        self.find_machine(machine_id)
        with self.database.writing() as conn:
            rows = self.posted_rows(conn, machine_id, work_date, get)
            sheets_repository.save(conn, machine_id, work_date, oee_sheet.parse_meta(get), rows,
                                   clock.stamp(zone_name))
        return work_date

    def calc(self, machine_id, day_text, get):
        work_date = required_day(day_text).isoformat()
        with self.database.reading() as conn:
            rows = self.posted_rows(conn, machine_id, work_date, get)
            tcs = self.cycle_times(conn, rows, machine_id)
        totals, day_total = oee_sheet.calculate(rows, tcs)
        return oee_sheet.calculation_payload(totals, day_total, rows, tcs)

    def autosave(self, machine_id, day_text, get, zone_name):
        work_date = required_day(day_text).isoformat()
        self.find_machine(machine_id)
        with self.database.writing() as conn:
            rows = self.posted_rows(conn, machine_id, work_date, get)
            sheets_repository.save(conn, machine_id, work_date, oee_sheet.parse_meta(get), rows,
                                   clock.stamp(zone_name))
            tcs = self.cycle_times(conn, rows, machine_id)
        totals, day_total = oee_sheet.calculate(rows, tcs)
        payload = oee_sheet.calculation_payload(totals, day_total, rows, tcs)
        payload["saved_at"] = clock.now(zone_name).strftime("%H:%M:%S")
        return payload

    def delete(self, machine_id, day_text):
        work_date = required_day(day_text).isoformat()
        with self.database.writing() as conn:
            sheets_repository.delete(conn, machine_id, work_date)
        return work_date

    def month_sheets(self, machine_id, month):
        with self.database.reading() as conn:
            out = []
            for work_date in sheets_repository.dates_of_month(conn, machine_id, month):
                _meta, rows = self.load(conn, machine_id, work_date)
                tcs = materials_repository.cycle_times(conn, oee_sheet.item_materials(rows), machine_id)
                oee_sheet.calculate(rows, tcs)
                out.append((work_date, rows, tcs))
        return out
