import argparse
import os

from relowisa_shared.db import close_pools, config

from . import report
from .database_server import DatabaseServer
from .migration import Migration, MigrationRefused

DESCRIPTION = "Moves the tables of a RELOWISA database into the databases of the services, or prepares one shared database."


def arguments(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tools.database_split", description=DESCRIPTION)
    parser.add_argument("--source", default=os.environ.get("MYSQL_DATABASE", ""),
                        help="the source database (default: MYSQL_DATABASE)")
    parser.add_argument("--mode", choices=sorted(report.MODES), default="split",
                        help="split: one new database per service; shared: keep every service in the source")
    parser.add_argument("--prefix", default="", help="the new databases are <prefix>_<service> (default: the source)")
    parser.add_argument("--apply", action="store_true", help="do it; without it only the plan is shown")
    parser.add_argument("--replace", action="store_true", help="copy over new databases that already exist")
    return parser.parse_args(argv)


def problem(args, server):
    if not config.enabled():
        return config.MISSING
    if not args.source.strip():
        return "Name the source database with --source or MYSQL_DATABASE."
    if not server.exists(args.source.strip()):
        return "The database %s does not exist on %s." % (args.source.strip(), server.host())
    return ""


def main(argv=None, server=None):
    args = arguments(argv)
    server = server or DatabaseServer()
    found = problem(args, server)
    if found:
        print(found)
        return 2
    migration = Migration(server)
    chosen = migration.plan(args.mode, args.source.strip(), args.prefix.strip())
    print("\n".join(report.plan_lines(chosen, server.host())))
    if not args.apply:
        print("\n" + report.DRY_RUN)
        return 0
    try:
        done = migration.apply(chosen, args.replace)
    except MigrationRefused as exc:
        print("\n" + str(exc))
        return 1
    finally:
        close_pools()
    print("\n".join(report.result_lines(done) + report.settings_lines(chosen)))
    return 0
