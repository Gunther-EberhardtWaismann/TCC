import os
import shutil
import tempfile

from bottle import request

CHUNK = 1024 * 1024


def single_upload(name="file"):
    found = [u for u in request.files.getall(name) if u and u.filename]
    if len(found) > 1:
        raise ValueError("Only one file at a time: choose the sheet of this card.")
    return found[0] if found else None


def saved_to_temp(upload, suffix, prefix):
    handle, path = tempfile.mkstemp(suffix=suffix, prefix=prefix)
    with os.fdopen(handle, "wb") as out:
        upload.file.seek(0)
        shutil.copyfileobj(upload.file, out, CHUNK)
    return path
