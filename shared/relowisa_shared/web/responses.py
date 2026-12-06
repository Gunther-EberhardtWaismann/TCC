import json
from urllib.parse import quote

from bottle import HTTPResponse, redirect, response


def go(url, notice=None):
    if notice:
        address, mark, fragment = url.partition("#")
        url = address + ("&" if "?" in address else "?") + f"notice={notice}" + mark + fragment
    redirect(url)


def fail(message):
    redirect(f"/error?message={quote(str(message) or 'Unknown error')}")


def json_text(data):
    return json.dumps(data, ensure_ascii=False, default=str)


def as_json(data, status=200):
    response.status = status
    response.content_type = "application/json; charset=utf-8"
    return json_text(data)


def stop_json(data, status):
    raise HTTPResponse(json_text(data), status=status, headers={"Content-Type": "application/json; charset=utf-8"})


def download(content, filename, content_type):
    response.content_type = content_type
    response.set_header("Content-Disposition", 'attachment; filename="%s"' % filename)
    return content


XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
