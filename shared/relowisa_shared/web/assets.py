import hashlib
import os

from ..caching import Once

STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")


def static_digest(folder):
    digest = hashlib.sha256()
    for root, dirs, files in os.walk(folder):
        dirs.sort()
        for name in sorted(files):
            full = os.path.join(root, name)
            digest.update(os.path.relpath(full, folder).replace(os.sep, "/").encode() + b"\0")
            with open(full, "rb") as fh:
                digest.update(fh.read())
    return digest.hexdigest()[:10]


class AssetCatalog:

    def __init__(self, folder=STATIC_DIR):
        self.folder = folder
        self._version = Once(lambda: static_digest(self.folder))

    def version(self):
        return self._version.get()

    def url(self, path):
        return "/static/%s?v=%s" % (path, self.version())


ASSETS = AssetCatalog()
