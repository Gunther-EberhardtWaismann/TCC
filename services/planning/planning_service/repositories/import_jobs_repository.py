import json


def save(conn, job, stamp):
    conn.execute("INSERT OR REPLACE INTO import_jobs (id, state, payload, updated_at) VALUES (?, ?, ?, ?)",
                 (job["id"], job["state"], json.dumps(job, ensure_ascii=False, default=str), stamp))


def load(conn, job_id):
    row = conn.execute("SELECT payload FROM import_jobs WHERE id = ?", (job_id,)).fetchone()
    return json.loads(row[0]) if row and row[0] else None


def purge(conn, before):
    conn.execute("DELETE FROM import_jobs WHERE updated_at < ?", (before,))
