import os
import shutil
import tempfile
import threading
import traceback
import uuid

from relowisa_shared.spreadsheets import read_excel_fast
from relowisa_shared.timekeeping import clock

from ..domain import routing_build, sap_tables
from ..readers import sap_table_file
from ..repositories import import_jobs_repository

JOB_DIR = os.path.join(tempfile.gettempdir(), "relowisa_jobs")


def new_job(expect, names):
    return {"id": uuid.uuid4().hex, "state": "running", "message": "", "build": None, "expect": expect,
            "items": [{"name": name, "table": "", "state": "waiting", "rows": 0, "message": ""} for name in names]}


def finished_message(job, tables):
    done = {i["table"] for i in job["items"] if i["state"] == "done"}
    if "MAKT" in done:
        return "Material descriptions updated."
    if done & {"T001L", "PVBE"}:
        return "Supply areas and storage locations updated."
    return job["message"]


class SapImportJobs:

    def __init__(self, database, tables, builder, journal):
        self.database = database
        self.tables = tables
        self.builder = builder
        self.journal = journal

    def save(self, job, zone_name):
        try:
            with self.database.writing() as conn:
                import_jobs_repository.save(conn, job, clock.stamp(zone_name))
        except Exception:
            traceback.print_exc()

    def status(self, job_id):
        job_id = "".join(ch for ch in job_id if ch.isalnum())
        found = self.database.safe_read(lambda conn: import_jobs_repository.load(conn, job_id))
        return found or {"state": "error", "message": "Unknown import job.", "items": []}

    def start(self, expect, uploads, zone_name):
        os.makedirs(JOB_DIR, exist_ok=True)
        job = new_job(expect, [u.filename for u in uploads])
        files = []
        for upload in uploads:
            path = os.path.join(JOB_DIR, f"{job['id']}_{uuid.uuid4().hex}.xlsx")
            with open(path, "wb") as out:
                upload.file.seek(0)
                shutil.copyfileobj(upload.file, out, 1024 * 1024)
            files.append((upload.filename, path))
        self.save(job, zone_name)
        threading.Thread(target=self.run, args=(job, files, zone_name), daemon=True).start()
        return job["id"]

    def read_item(self, job, item, display_name, path, zone_name):
        item["state"] = "reading"
        self.save(job, zone_name)
        frame = read_excel_fast(path)
        table = sap_table_file.detect_table(frame.columns)
        if not table:
            raise ValueError(sap_table_file.unknown_table_message(frame.columns))
        item["table"] = table
        if job.get("expect") and table != job["expect"]:
            raise ValueError(f"This sheet is the table {table}, not {job['expect']}. Use the card of {table}.")
        item["state"] = "saving"
        self.save(job, zone_name)
        item["rows"] = self.tables.import_table(table, frame, display_name, clock.stamp(zone_name))
        item["state"] = "done"

    def store_items(self, job, files, zone_name):
        for item, (display_name, path) in zip(job["items"], files):
            try:
                self.read_item(job, item, display_name, path, zone_name)
            except Exception as exc:
                traceback.print_exc()
                item["state"] = "error"
                item["message"] = str(exc)[:300]
            finally:
                try:
                    os.remove(path)
                except OSError:
                    pass
            self.save(job, zone_name)

    def build_if_ready(self, job, zone_name):
        if not any(i["state"] == "done" and i["table"] in sap_tables.REBUILD_TRIGGERS for i in job["items"]):
            return
        missing = self.tables.missing()
        if missing:
            job["message"] = "Files stored. Still missing for the BoM: " + ", ".join(missing) + "."
            return
        job["state"] = "building"
        self.save(job, zone_name)
        today = clock.today(zone_name).strftime("%Y-%m-%d")
        job["build"] = self.builder.rebuild(today, clock.stamp(zone_name))
        job["message"] = routing_build.rebuilt_message(job["build"])

    def run(self, job, files, zone_name):
        try:
            self.store_items(job, files, zone_name)
            self.build_if_ready(job, zone_name)
            job["message"] = job["message"] or finished_message(job, self.tables)
            job["state"] = "done"
        except Exception as exc:
            traceback.print_exc()
            job["state"] = "error"
            job["message"] = str(exc)[:300]
        for item in job["items"]:
            kind = "sap_" + (job.get("expect") or item["table"] or "tables").lower()
            self.journal.record(kind, item["name"], item["rows"], "ok" if item["state"] == "done" else "error",
                                item["message"], clock.stamp(zone_name))
        self.save(job, zone_name)
