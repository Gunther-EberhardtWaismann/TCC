from urllib.parse import quote

from bottle import redirect


def back_to_imports(message):
    redirect("/imports?error=" + quote(str(message)))
