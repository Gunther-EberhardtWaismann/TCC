from datetime import date, datetime
from types import SimpleNamespace

from bottle import request

from .. import families, platform
from ..i18n import TRANSLATOR, formats
from ..i18n.languages import LANGUAGES
from ..parameters import for_request
from ..security.screens import TABS
from ..timekeeping import clock, dates
from . import context, formatting
from .assets import ASSETS
from .notices import current_notice
from .shell import page_shell


def language():
    return context.language()


def date_key():
    ctx = context.current()
    return ctx.date_key if ctx is not None else dates.DEFAULT


def zone_name():
    ctx = context.current()
    return ctx.zone_name if ctx is not None else clock.DEFAULT_ZONE


class I18nView:
    LANGUAGES = LANGUAGES

    @staticmethod
    def current():
        return language()

    @staticmethod
    def html_lang():
        return language()

    @staticmethod
    def t(text, **values):
        return TRANSLATOR.text(text, language(), **values)

    @staticmethod
    def translate(text, code=None):
        return TRANSLATOR.translate(text, code or language())

    @staticmethod
    def js_dict():
        return TRANSLATOR.script_texts(language())

    @staticmethod
    def month_names():
        return formats.month_names(language())

    @staticmethod
    def month_name(month):
        return formats.month_name(language(), month)

    @staticmethod
    def month_year(day):
        return formats.month_year(language(), day)

    @staticmethod
    def weekday(day):
        return formats.weekday(language(), day)

    @staticmethod
    def weekday_abbr(day):
        return formats.weekday_abbr(language(), day)

    @staticmethod
    def fmt_num(value, decimals=0):
        return formats.number(language(), value, decimals)

    @staticmethod
    def fmt_date(day):
        return dates.date_text(day, date_key())


class DatesView:
    FORMATS = dates.FORMATS
    DEFAULT = dates.DEFAULT

    @staticmethod
    def pattern():
        return date_key()

    @staticmethod
    def placeholder(lang=None, month=False):
        return dates.placeholder(lang or language(), month, date_key())

    @staticmethod
    def date_text(value):
        return dates.date_text(value, date_key())

    @staticmethod
    def datetime_text(value, seconds=False):
        return dates.datetime_text(value, date_key(), seconds)

    @staticmethod
    def day_month(value):
        return dates.day_month(value, date_key())

    @staticmethod
    def month_text(value):
        return dates.month_text(value, date_key())

    @staticmethod
    def in_text(text):
        return dates.in_text(text, date_key())


class ClockView:

    @staticmethod
    def now():
        return clock.now(zone_name())

    @staticmethod
    def today():
        return clock.today(zone_name())

    @staticmethod
    def stamp(micro=False):
        return clock.stamp(zone_name(), micro)


PLATFORM_VIEW = SimpleNamespace(**{name: getattr(platform, name) for name in dir(platform) if name.isupper()})


def t(text, **values):
    return TRANSLATOR.text(text, language(), **values)


def fmt_date(value):
    return dates.date_text(value, date_key())


def fmt_number(value, decimals=0):
    return formatting.fmt_number(value, decimals, language())


def current_user():
    return context.user()


def can(method, path, **fields):
    ctx = context.current()
    if ctx is None:
        return False
    return ctx.runtime.can(ctx, method, path, fields)


def nav_target(url):
    if can("GET", url):
        return url
    return next((tab for tab in TABS.get(url, ()) if can("GET", tab)), "")


def can_edit_loop(loop_number):
    ctx = context.require()
    return ctx.user.can_family(ctx.scope.loop_family(formatting_int(loop_number)))


def can_edit_family(family):
    return context.require().user.can_family(families.normalize(family))


def family_choices():
    ctx = context.require()
    codes = ctx.policy.family_codes()
    return codes if ctx.user.admin else [code for code in codes if code in ctx.user.families]


def visible_families():
    ctx = context.current()
    if ctx is None:
        return []
    return ctx.departments.family_codes()


def family_label(code):
    ctx = context.current()
    if ctx is None or not code:
        return code or ""
    return ctx.policy.family_name(code)


def department_label(department_id):
    ctx = context.current()
    if ctx is None:
        return ""
    return ctx.policy.department_name(department_id)


def department_choices():
    ctx = context.current()
    if ctx is None:
        return []
    if ctx.user.admin:
        return ctx.policy.department_list()
    return [d for d in ctx.policy.department_list() if d["id"] in ctx.user.managed_departments]


def role_names():
    ctx = context.current()
    if ctx is None:
        return []
    return ctx.user.role_names(ctx.policy)


def auth_mode():
    ctx = context.current()
    return ctx.runtime.auth_mode() if ctx is not None else "off"


def formatting_int(value):
    try:
        return int(float(str(value).strip().replace(",", "."))) if str(value).strip() else 0
    except (TypeError, ValueError):
        return 0


def parameter(key):
    return for_request()[key]


def defaults():
    return {
        "request": request, "datetime": datetime, "date": date,
        "icon": formatting.icon, "fmt_date": fmt_date, "fmt_due": formatting.fmt_due, "fmt_number": fmt_number,
        "datefmt": DatesView, "clock": ClockView, "url_quote": formatting.url_quote,
        "query_string": formatting.query_string, "current_notice": current_notice, "config": PLATFORM_VIEW,
        "i18n": I18nView, "t": t, "json_dumps": formatting.json_dumps, "asset": ASSETS.url,
        "current_user": current_user, "auth_mode": auth_mode, "family_choices": family_choices, "can": can,
        "visible_families": visible_families, "family_label": family_label, "department_label": department_label,
        "department_choices": department_choices, "role_names": role_names,
        "nav_target": nav_target,
        "can_edit_loop": can_edit_loop, "can_edit_family": can_edit_family, "page_shell": page_shell,
        "parameter": parameter,
    }
