from types import MappingProxyType

from relowisa_shared.security.imports_catalog import GROUPS, KINDS

BY_KEY = MappingProxyType({k: (k, t, x, u, m) for k, t, x, u, m in KINDS})
PLANNING_COUNTS = ("stock_limits", "pkhd", "pkps")
PRODUCTION_COUNTS = ("oee_history", "process_goals", "confirmations")


def merged_logs(own, remote):
    last, last_ok = dict(own[0]), dict(own[1])
    for kind, row in (remote.get("last") or {}).items():
        if kind not in last or str(row.get("created_at") or "") > str(last[kind].get("created_at") or ""):
            last[kind] = row
    for kind, row in (remote.get("last_ok") or {}).items():
        if kind not in last_ok or str(row.get("created_at") or "") > str(last_ok[kind].get("created_at") or ""):
            last_ok[kind] = row
    return last, last_ok


def merged_recent(own, remote, limit=30):
    rows = list(own) + list(remote or [])
    rows.sort(key=lambda r: str(r.get("created_at") or ""), reverse=True)
    return rows[:limit]


def card_groups(allowed):
    groups = [(title, [BY_KEY[k] for k in keys if k in allowed]) for title, keys in GROUPS]
    return [(title, kinds) for title, kinds in groups if kinds]
