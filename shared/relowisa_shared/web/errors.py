import functools
import traceback

from bottle import HTTPError, HTTPResponse

from ..errors import UserFacingError
from .responses import fail


def guarded(prefix):
    def decorate(page):
        @functools.wraps(page)
        def wrapper(*args, **kwargs):
            try:
                return page(*args, **kwargs)
            except (HTTPResponse, HTTPError):
                raise
            except UserFacingError as exc:
                fail(str(exc))
            except Exception as exc:
                traceback.print_exc()
                fail(f"{prefix}: {exc}")
        return wrapper
    return decorate


def user_errors(page):
    @functools.wraps(page)
    def wrapper(*args, **kwargs):
        try:
            return page(*args, **kwargs)
        except UserFacingError as exc:
            fail(str(exc))
    return wrapper
