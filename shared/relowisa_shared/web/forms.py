from bottle import request


def fix_text(text):
    if not isinstance(text, str):
        return text
    try:
        return text.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return text


def form(name, default=""):
    value = request.forms.get(name)
    return fix_text(value).strip() if value is not None else default


def form_list(name):
    return [fix_text(v).strip() for v in request.forms.getall(name) if v and v.strip()]


def form_items():
    return [(fix_text(k), fix_text(v)) for k, v in request.forms.allitems()]


def query(name, default=""):
    value = request.query.get(name)
    return fix_text(value).strip() if value is not None else default


def query_list(name):
    return [fix_text(v).strip() for v in request.query.getall(name) if v and v.strip()]


def query_items():
    return [(fix_text(k), fix_text(v)) for k, v in request.query.allitems()]


def json_body():
    try:
        data = request.json
    except ValueError:
        return None
    return data


def upload(name):
    return request.files.get(name)


def uploads(name):
    return request.files.getall(name)


def cookie(name, default=None):
    value = request.get_cookie(name)
    return default if value is None else value


def header(name, default=""):
    return request.headers.get(name, default)


def to_float(value, default=0.0):
    try:
        text = str(value).strip().replace(",", ".")
        return float(text) if text else default
    except (TypeError, ValueError):
        return default


def to_int(value, default=0):
    try:
        text = str(value).strip()
        return int(float(text.replace(",", "."))) if text else default
    except (TypeError, ValueError):
        return default


def posted_value(name):
    if request.content_type and request.content_type.startswith("application/json"):
        data = json_body()
        value = data.get(name) if isinstance(data, dict) else None
        return None if value is None else str(value)
    value = request.forms.get(name)
    if value is None:
        return None
    return fix_text(value).strip()


def posted_data():
    if (request.content_type or "").startswith("application/json"):
        data = json_body()
        if isinstance(data, dict):
            return data
    return {key: fix_text(request.forms.get(key)) for key in request.forms.keys()}
