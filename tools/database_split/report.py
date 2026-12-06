from types import MappingProxyType

MODES = MappingProxyType({"split": "one database per service", "shared": "all services in the source database"})
DRY_RUN = "Nothing was changed. Run again with --apply to do it."


def copy_line(copy, rows):
    origin = "" if copy.origin.table == copy.table else " <- %s" % copy.origin.table
    note = " (%s)" % copy.origin.note if copy.origin.note else ""
    return "    %-42s %8d %s%s" % (copy.table + origin, rows, "row" if rows == 1 else "rows", note)


def plan_lines(chosen, host):
    lines = ["Server: %s" % host, "Source: %s" % chosen.source, "Mode: %s" % MODES[chosen.mode], ""]
    for service, database in chosen.targets:
        state = " (exists)" if database in chosen.existing else ""
        lines.append("%s -> %s%s" % (service, database, state))
        lines += [copy_line(c, c.rows) for c in chosen.copies if c.service == service]
        empty = [table for owner, table in chosen.created_empty if owner == service]
        if empty:
            lines.append("    created empty: %s" % ", ".join(empty))
    if chosen.left_out:
        lines += ["", "Not copied (no service uses them): %s" % ", ".join(chosen.left_out)]
    return lines


def result_lines(done):
    lines = ["", "Copied:"]
    lines += [copy_line(copy, rows) for copy, rows in done]
    return lines


def settings_lines(chosen):
    lines = ["", "MYSQL_DATABASE of each service:"]
    lines += ["    %-11s %s" % (service, database) for service, database in chosen.targets]
    return lines
