import calendar
from datetime import datetime

from relowisa_shared.platform import MONTH_NAMES

SCOPED_FIELDS = (("storage_location", "storage_location"), ("mrp_controller", "mrp_controller"),
                 ("customer", "customer_name"), ("mrp_element", "mrp_element"))
STOCK_LABELS = (("warehouse_no", "Warehouse"), ("quant_no", "Quant"), ("material", "Material"), ("plant", "Plant"),
                ("storage_location", "Storage loc."), ("batch", "Batch"), ("stock_category", "Stock cat."),
                ("total_qty", "Total qty"), ("available_qty", "Available qty"), ("unit", "Unit"),
                ("storage_type", "Storage type"), ("storage_bin", "Storage bin"))
REQUIREMENT_LABELS = (("customer_name", "Customer"), ("material", "Material"), ("short_text", "Description"),
                      ("mrp_element_data", "MRP element data"), ("mrp_element", "MRP element"),
                      ("net_value", "Net value"), ("quantity", "Quantity"), ("stock", "Stock"),
                      ("mrp_date", "MRP date"), ("req_av_date", "Req. av. date"),
                      ("req_delivery_date", "Req. delivery date"), ("mrp_controller", "MRP controller"))


def scope_columns(columns):
    return {field: column for field, column in SCOPED_FIELDS if column in columns}


def end_exclusive(year_month):
    year, month = (int(part) for part in year_month.split("-"))
    end_year, end_month = (year + (month + 1) // 12, (month + 1) % 12 + 1)
    return f"{end_year:04d}-{end_month:02d}-01"


def running_balance(rows, stock):
    by_date, balance = {}, {}
    for mrp_date, material, short_text, customer_names, total in rows:
        demand = float(total or 0)
        before = balance.setdefault(material, stock.get(material, 0.0))
        after = before - demand
        balance[material] = after
        by_date.setdefault(mrp_date, []).append(
            (material, demand, before, after, short_text or "", customer_names or "Customer not informed"))
    return by_date


def period(year, month, today):
    return year or today.year, month if 1 <= month <= 12 else today.month


def finished_only(by_date, registered, rule):
    kept = {d: [line for line in lines if rule.is_finished(line[0], line[4], registered.get(line[0], ""))]
            for d, lines in by_date.items()}
    return {d: lines for d, lines in kept.items() if lines}


def timeline(by_date, year, month):
    year_month = f"{year}-{month:02d}"
    month_start = f"{year_month}-01"
    grid, details, overdue_dates = {}, {}, set()
    for iso_date, lines in by_date.items():
        try:
            day = datetime.strptime(iso_date, "%Y-%m-%d")
        except (ValueError, TypeError):
            continue
        for material, demand, before, after, text, customer_names in lines:
            entry = details.setdefault(material, {"description": text or "", "demands": []})
            entry["demands"].append({
                "date": iso_date, "month_name": MONTH_NAMES[day.month - 1], "year": day.year, "day": day.day,
                "customer": customer_names, "demand": int(demand), "stock": int(before), "balance": int(after),
                "in_selected_month": iso_date.startswith(year_month), "overdue": iso_date < month_start})
            row = grid.setdefault(material, ({}, text or ""))[0]
            if iso_date < month_start:
                overdue_dates.add(iso_date)
                row[iso_date] = (demand, before, after)
            elif iso_date.startswith(year_month):
                row[day.day] = (demand, before, after)
    for entry in details.values():
        entry["demands"].sort(key=lambda item: item["date"])
    days = list(range(1, calendar.monthrange(year, month)[1] + 1))
    return {"days": days, "overdue_dates": sorted(overdue_dates), "grid": dict(sorted(grid.items())),
            "details": details}


def weeks_of(year, month):
    return calendar.Calendar(firstweekday=6).monthdayscalendar(year, month)


def page_numbers(total, page, size):
    pages = (total + size - 1) // size
    return (min(page, pages) if pages else 1), pages


def scope_words(scope):
    if scope == "departments":
        return "your departments", "other departments"
    if scope == "product families":
        return "your product families", "other product families"
    return "your departments and product families", "other departments and product families"


def stock_message(count, left_out, scope=None):
    if scope is None:
        return f"Import completed. The previous stock was replaced by {count:,} rows."
    mine, others = scope_words(scope)
    return (f"Import completed. The stock of {mine} was replaced by {count:,} rows"
            + (f"; {left_out:,} rows of {others} were left out." if left_out else "."))


def requirements_message(count, left_out, extra, scope=None):
    if scope is None:
        return f"Import completed. The previous requirements were replaced by {count:,} rows." + extra
    mine, others = scope_words(scope)
    scope_note = f" {left_out:,} rows of {others} were left out." if left_out else ""
    return f"Import completed. The requirements of {mine} were replaced by {count:,} rows." + scope_note + extra


def demand_note(synced):
    return (f" Demand of {synced['year']} refreshed: {synced['with_demand']:,} materials with demand, "
            f"{synced['created']:,} new in Materials.")
