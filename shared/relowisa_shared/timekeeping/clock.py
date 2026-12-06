import os
import time
from datetime import datetime, timezone
from functools import lru_cache
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError, available_timezones

from .session_zone import SESSION_ZONE

DEFAULT_ZONE = "America/Sao_Paulo"


@lru_cache(maxsize=128)
def zone(name):
    try:
        return ZoneInfo(str(name or DEFAULT_ZONE))
    except (ZoneInfoNotFoundError, ValueError):
        return ZoneInfo(DEFAULT_ZONE)


@lru_cache(maxsize=1)
def zones():
    return tuple(sorted(z for z in available_timezones() if "/" in z and not z.startswith(("Etc/", "SystemV/")))
                 + ["UTC"])


@lru_cache(maxsize=1)
def zone_set():
    return frozenset(zones())


def valid_zone(name):
    return str(name or "") in zone_set()


def now(zone_name=None):
    return datetime.now(timezone.utc).astimezone(zone(zone_name)).replace(tzinfo=None)


def today(zone_name=None):
    return now(zone_name).date()


def stamp(zone_name=None, micro=False):
    return now(zone_name).strftime("%Y-%m-%d %H:%M:%S.%f" if micro else "%Y-%m-%d %H:%M:%S")


def share_with_database(zone_name):
    if SESSION_ZONE.name() != zone_name:
        SESSION_ZONE.set(zone_name)


def apply_process_zone(zone_name):
    name = zone_name or DEFAULT_ZONE
    if hasattr(time, "tzset") and os.environ.get("TZ") != name:
        os.environ["TZ"] = name
        time.tzset()
    SESSION_ZONE.set(name)
    return name
