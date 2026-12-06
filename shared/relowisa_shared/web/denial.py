import json
import re

from bottle import HTTPResponse, request

from ..i18n import TRANSLATOR, translate_html
from . import context

JSON_POST = re.compile(r"/(assistant(/.*)?|sequencing/board(/reset)?|schedule/done|materials/cycle-times"
                       r"|imports(/.*)?|bom/import|oee/\d+/[^/]+/(calc|autosave))")


def wants_json():
    accept = request.headers.get("Accept", "")
    return (request.method == "POST" and bool(JSON_POST.fullmatch(request.path))) or "application/json" in accept


def denied(views, message, status=403):
    ctx = context.current()
    language = ctx.language if ctx is not None else "en-GB"
    user = ctx.user if ctx is not None else None
    if wants_json():
        text = TRANSLATOR.text(message, language)
        body = json.dumps({"success": False, "ok": False, "error": text, "message": text})
        raise HTTPResponse(body, status=status, headers={"Content-Type": "application/json; charset=utf-8"})
    page = views.render("denied", message=message, user=user, reason=getattr(user, "reason", ""))
    date_key = ctx.date_key if ctx is not None else "dd.mm.yyyy"
    raise HTTPResponse(translate_html(page, TRANSLATOR, language, date_key), status=status,
                       headers={"Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store"})
