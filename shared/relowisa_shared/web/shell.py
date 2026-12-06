from dataclasses import dataclass, field

from ..platform import FOOTER_LINKS, FOOTER_TEXT
from ..timekeeping import clock
from . import context


@dataclass(frozen=True)
class PageShell:
    user: object
    plant_options: tuple = ()
    allowed_plants: object = None
    chosen_plant: object = None
    announcement: str = ""
    footer_text: str = ""
    footer_links: tuple = field(default_factory=tuple)


def footer_links(policy):
    text = policy.setting("footer_links", "")
    if not text:
        return tuple(FOOTER_LINKS)
    out = []
    for line in text.splitlines():
        label, _, url = line.partition("|")
        if label.strip() and url.strip().startswith(("http://", "https://", "/")):
            out.append((label.strip(), url.strip()))
    return tuple(out)


def build_shell(ctx):
    user, policy = ctx.user, ctx.policy
    allowed = policy.user_plants(user) if user.any else set()
    options = tuple(p for p in policy.plant_list() if allowed is None or p["id"] in allowed)
    chosen = policy.chosen_plant(user, ctx.plant_cookie) if user.any else None
    year = str(clock.today(ctx.zone_name).year)
    return PageShell(user=user, plant_options=options, allowed_plants=allowed, chosen_plant=chosen,
                     announcement=policy.setting("announcement", ""),
                     footer_text=policy.setting("footer_text", FOOTER_TEXT).replace("{year}", year),
                     footer_links=footer_links(policy))


def page_shell():
    ctx = context.require()
    if "shell" not in ctx.cache:
        ctx.cache["shell"] = build_shell(ctx)
    return ctx.cache["shell"]
