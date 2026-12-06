from functools import lru_cache
from types import MappingProxyType

from ..platform import NAVIGATION

EXTRA_SCREENS = (
    ("Home", (("Home", "/", "home"),)),
    ("Schedule tabs", (
        ("Notes of the schedule and the timeline", "/schedule/notes", "chat"),
        ("Virtual boxes", "/schedule/boxes", "box"),
        ("Box receiving", "/schedule/receiving", "check"),
    )),
    ("Other pages", (
        ("Material details", "/material", "box"),
        ("Production calendar", "/pot-calendar", "calendar"),
        ("Missing descriptions", "/materials/missing-descriptions", "list"),
        ("Rex, help chatbot", "/assistant", "help"),
    )),
)

TABS = MappingProxyType({"/schedule": ("/schedule/boxes", "/schedule/receiving")})


@lru_cache(maxsize=1)
def screens():
    return tuple((group, tuple((label, url) for label, url, _ in items))
                 for group, items in EXTRA_SCREENS[:1] + NAVIGATION + EXTRA_SCREENS[1:])


@lru_cache(maxsize=1)
def screen_keys():
    return tuple(url for _, items in screens() for _, url in items)


def screen_label(key):
    for _, items in screens():
        for label, url in items:
            if url == key:
                return label
    return key


def screen_of(path):
    path = path or "/"
    if path == "/":
        return "/"
    best = None
    for key in screen_keys():
        if key == "/":
            continue
        if path == key or path.startswith(key + "/") or path.startswith(key + "."):
            if best is None or len(key) > len(best):
                best = key
    return best
