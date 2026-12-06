from datetime import date, timedelta


def month_start(year, evaluation_month):
    try:
        return date(int(year), int(str(evaluation_month).split("/")[0]), 1)
    except (TypeError, ValueError):
        return None


def next_month(start):
    return date(start.year + (start.month == 12), start.month % 12 + 1, 1)


def backlog_cutoff(today, start):
    monday = today - timedelta(days=today.weekday())
    return monday if start is None else min(start, monday)


def backlog_of(lines, cutoff_text):
    return float(sum(qty for day, qty, _c in lines if day and day[:10] < cutoff_text))


def add_backlog(materials, field, demands, cutoff_text):
    for m in materials:
        base = float(m.get(field) or 0)
        backlog = backlog_of(demands.get(m.get("material", ""), []), cutoff_text)
        m["month_demand"], m["backlog"] = base, backlog
        if backlog:
            m[field] = base + backlog


def stock_split(material, positions):
    position = positions.get(material.get("material", ""))
    if position and position["total"] > 0:
        return position["own"], position["wip"], position["chain"]
    return float((material.get("machined_stock") or 0) + (material.get("treated_stock") or 0)), 0.0, []


def walk_lines(lines, rest, window):
    cutoff, start, end = window
    net_backlog, month_used, month_lines, month_seen = 0.0, 0.0, [], False
    for day, qty, customers in lines:
        text = (day or "")[:10]
        if not text or text >= end:
            continue
        take = min(rest, qty)
        rest -= take
        if text < cutoff:
            net_backlog += qty - take
        elif text >= start:
            month_seen = True
            month_used += take
            if qty - take > 0:
                month_lines.append((day, qty - take, customers))
    return net_backlog, month_used, month_lines, month_seen, rest


def net_material(lines, balance, month, backlog, window):
    if window[1] is None:
        return max(0.0, backlog - balance), max(0.0, month - max(0.0, balance - backlog)), None
    net_backlog, month_used, month_lines, month_seen, rest = walk_lines(lines, balance, window)
    if not month_seen:
        month_used = min(rest, month)
    return net_backlog, max(0.0, month - month_used), (month_lines if month_seen else None)


def window_of(cutoff, start):
    if start is None:
        return cutoff.isoformat(), None, None
    return cutoff.isoformat(), start.isoformat(), next_month(start).isoformat()


def net_against_balance(materials, field, demands, positions, window):
    net_lines = {}
    for m in materials:
        code = m.get("material", "")
        month, backlog = float(m.get("month_demand") or 0), float(m.get("backlog") or 0)
        own, wip, _chain = stock_split(m, positions)
        m["balance"] = own + wip
        if month + backlog <= 0:
            m["net_demand"] = 0.0
            continue
        net_backlog, net_month, lines = net_material(demands.get(code, []), own + wip, month, backlog, window)
        if lines is not None:
            net_lines[code] = lines
        m["net_demand"] = m[field] = net_backlog + net_month
    return net_lines
