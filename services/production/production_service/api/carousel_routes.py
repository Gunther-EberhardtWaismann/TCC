from bottle import response

from relowisa_shared.parameters import for_request
from relowisa_shared.platform import ADMIN_TABS, INDICATOR_VIEWS
from relowisa_shared.security.screens import screen_of
from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import form, form_list
from relowisa_shared.web.responses import as_json, go

from ..domain import carousel_slides as rules
from ..presenters import carousel_view
from ..services.row_access import row_filter

ADMIN_PATH = carousel_view.ADMIN_PATH
VIEW_PATH = "/indicators/carousel"


def number(text):
    try:
        return int(text)
    except (TypeError, ValueError):
        return 0


def posted_slide():
    return rules.slide_values(form("kind"), form("title"), form("area"), form("period"), form("seconds"),
                              {field: form_list(field) for field in rules.FILTER_FIELDS})


class ViewerAccess:

    def __init__(self, actor):
        self.actor = actor

    def sees(self, path):
        user = self.actor.user
        if user.admin:
            return True
        return any(level != "none" for level in self.actor.policy.screen_levels(user, screen_of(path)))

    def rows(self, path):
        return row_filter(self.actor, path)


class CarouselRoutes:

    def __init__(self, admin, board, views):
        self.admin = admin
        self.board = board
        self.views = views

    def register(self, app):
        app.route(ADMIN_PATH, "GET", guarded("Administration error")(self.admin_list))
        app.route(ADMIN_PATH, "POST", guarded("Administration error")(self.create))
        app.route(ADMIN_PATH + "/<carousel_id:int>", "GET", guarded("Administration error")(self.admin_edit))
        app.route(ADMIN_PATH + "/<carousel_id:int>", "POST", guarded("Administration error")(self.change))
        app.route(carousel_view.CAROUSELS_PATH, "GET", guarded("Indicators error")(self.listing))
        app.route(VIEW_PATH + "/<carousel_id:int>", "GET", guarded("Indicators error")(self.show))
        app.route(VIEW_PATH + "/<carousel_id:int>/stamp", "GET", self.stamp)

    def admin_list(self):
        return self.views.render("admin_carousels", **carousel_view.admin_list_context(self.admin.list_page(),
                                                                                         ADMIN_TABS))

    def admin_edit(self, carousel_id):
        page = self.admin.edit_page(carousel_id)
        return self.views.render("admin_carousel", **carousel_view.admin_edit_context(page, ADMIN_TABS))

    def create(self):
        carousel_id = self.admin.create(form("name"), context.actor().zone_name)
        go(f"{ADMIN_PATH}/{carousel_id}", "carousel_created")

    def change(self, carousel_id):
        action, zone = form("action"), context.actor().zone_name
        here = f"{ADMIN_PATH}/{carousel_id}"
        slide_id = number(form("slide"))
        if action == "delete":
            self.admin.delete(carousel_id)
            go(ADMIN_PATH, "carousel_deleted")
        elif action == "slide_add":
            slide_id = self.admin.add_slide(carousel_id, posted_slide(), zone)
            go(f"{here}#slide-{slide_id}", "slide_saved")
        elif action == "slide_save":
            self.admin.save_slide(carousel_id, slide_id, posted_slide(), zone)
            go(f"{here}#slide-{slide_id}", "slide_saved")
        elif action == "slide_delete":
            self.admin.delete_slide(carousel_id, slide_id, zone)
            go(f"{here}#slides", "slide_deleted")
        elif action in ("slide_up", "slide_down"):
            self.admin.move_slide(carousel_id, slide_id, -1 if action == "slide_up" else 1, zone)
            go(f"{here}#slide-{slide_id}")
        else:
            self.admin.save(carousel_id, form("name"), form("seconds"), form("active") == "1", zone)
            go(here, "carousel_saved")

    def listing(self):
        actor = context.actor()
        return self.views.render("indicators_carousels", **carousel_view.list_context(self.board.active(),
                                                                                       INDICATOR_VIEWS, actor.user.admin))

    def show(self, carousel_id):
        actor = context.actor()
        today = actor.today()
        stamp = self.board.stamp(today)
        board = self.board.build(carousel_id, today, ViewerAccess(actor))
        live = {"stamp": stamp, "stamp_url": f"{VIEW_PATH}/{carousel_id}/stamp", "now": actor.now(),
                "zone": actor.zone_name}
        return self.views.render("indicators_carousel", **carousel_view.board_context(board, live, for_request(),
                                                                                       INDICATOR_VIEWS))

    def stamp(self, carousel_id):
        response.set_header("Cache-Control", "no-store")
        try:
            return as_json({"stamp": self.board.stamp(context.actor().today()), "carousel": carousel_id})
        except Exception:
            return as_json({"stamp": ""}, 503)
