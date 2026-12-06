import os
from dataclasses import dataclass

from .. import db


@dataclass(frozen=True)
class ServiceSettings:
    name: str
    database_key: str
    debug: bool
    host: str
    port: int
    warmup: bool

    @classmethod
    def from_environment(cls, name):
        prefix = "RELOWISA_%s_" % name.upper()
        key = os.environ.get(prefix + "DB") or os.environ.get("RELOWISA_DB", "relowisa")
        return cls(name=name, database_key=key, debug=os.environ.get("RELOWISA_DEBUG", "0") == "1",
                   host=os.environ.get("RELOWISA_HOST", "0.0.0.0"),
                   port=int(os.environ.get("PORT", os.environ.get(prefix + "PORT", "8000"))),
                   warmup=os.environ.get("RELOWISA_WARMUP", "1") != "0")

    def database(self):
        return db.Database(self.database_key)

