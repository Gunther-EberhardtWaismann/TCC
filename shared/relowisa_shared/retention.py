import os
import threading


def months(policy, variable, default):
    chosen = policy.setting(variable.replace("RELOWISA_", "").lower(), "")
    if chosen:
        try:
            return max(1, int(chosen))
        except ValueError:
            pass
    try:
        return max(1, int(os.environ.get(variable, default)))
    except ValueError:
        return default


def audit_months(policy):
    return months(policy, "RELOWISA_AUDIT_MONTHS", 12)


def log_days(policy, default=90):
    try:
        return max(1, int(policy.setting("log_days", "") or default))
    except ValueError:
        return default


class DailyGate:

    def __init__(self):
        self._lock = threading.Lock()
        self._day = ""

    def open_for(self, day):
        with self._lock:
            if self._day == day:
                return False
            self._day = day
            return True
