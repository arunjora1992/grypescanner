import sqlite3, time, os
from werkzeug.security import generate_password_hash, check_password_hash

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
  id TEXT PRIMARY KEY,
  created_at INTEGER NOT NULL,
  created_by TEXT NOT NULL,
  prefix TEXT NOT NULL,
  targets_json TEXT NOT NULL,
  status TEXT NOT NULL,
  meta_json TEXT
);
CREATE TABLE IF NOT EXISTS task_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  task_id TEXT NOT NULL,
  ts INTEGER NOT NULL,
  level TEXT NOT NULL,
  message TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS users (
  username TEXT PRIMARY KEY,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'admin',
  created_at INTEGER NOT NULL
);
"""

def conn(db_path):
    c = sqlite3.connect(db_path)
    c.row_factory = sqlite3.Row
    return c

def init_db(db_path):
    c = conn(db_path)
    c.executescript(SCHEMA)
    c.commit(); c.close()

def ensure_admin(db_path, username, password):
    c = conn(db_path)
    row = c.execute("SELECT username FROM users WHERE username=?", (username,)).fetchone()
    if not row:
        ph = generate_password_hash(password)
        c.execute("INSERT INTO users (username,password_hash,role,created_at) VALUES (?,?,?,?)",
                  (username, ph, 'admin', int(time.time())))
        c.commit()
    c.close()

# -------- user ops --------
def get_user(db_path, username):
    c = conn(db_path)
    row = c.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    c.close()
    return row

def create_user(db_path, username, password, role='user'):
    ph = generate_password_hash(password)
    c = conn(db_path)
    c.execute("INSERT INTO users (username,password_hash,role,created_at) VALUES (?,?,?,?)",
              (username, ph, role, int(time.time())))
    c.commit(); c.close()

def delete_user(db_path, username):
    c = conn(db_path)
    c.execute("DELETE FROM users WHERE username=?", (username,))
    c.commit(); c.close()

def list_users(db_path):
    c = conn(db_path)
    rows = c.execute("SELECT username, role, created_at FROM users ORDER BY created_at DESC").fetchall()
    c.close()
    return rows

def verify_password(db_path, username, password):
    r = get_user(db_path, username)
    return bool(r and check_password_hash(r["password_hash"], password))

# -------- task ops --------
def insert_task(db_path, task):
    c = conn(db_path)
    c.execute(
        "INSERT INTO tasks (id, created_at, created_by, prefix, targets_json, status) VALUES (?,?,?,?,?,?)",
        (task["id"], task["created_at"], task["created_by"], task["prefix"], task["targets_json"], task["status"])
    )
    c.commit(); c.close()

def set_task_meta(db_path, task_id, status, meta):
    c = conn(db_path); import json
    c.execute("UPDATE tasks SET status=?, meta_json=? WHERE id=?", (status, json.dumps(meta), task_id))
    c.commit(); c.close()

def get_task(db_path, task_id):
    c = conn(db_path); row = c.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone(); c.close(); return row

def list_tasks(db_path, limit=100):
    c = conn(db_path)
    rows = c.execute("SELECT id, created_at, created_by, status, targets_json FROM tasks ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
    c.close(); return rows

def add_event(db_path, task_id, level, message):
    c = conn(db_path)
    c.execute("INSERT INTO task_events (task_id, ts, level, message) VALUES (?,?,?,?)", (task_id, int(time.time()), level, message))
    c.commit(); c.close()

def get_events(db_path, task_id, since_ts=None, limit=400):
    q = "SELECT ts, level, message FROM task_events WHERE task_id=?"
    params = [task_id]
    if since_ts: q += " AND ts>?"; params.append(since_ts)
    q += " ORDER BY ts ASC LIMIT ?"; params.append(limit)
    c = conn(db_path); rows = c.execute(q, tuple(params)).fetchall(); c.close(); return rows

def cleanup_old(db_path, work_dir, retention_days=30):
    import shutil
    cutoff = int(time.time() - retention_days*86400)
    c = conn(db_path)
    rows = c.execute("SELECT id FROM tasks WHERE created_at < ?", (cutoff,)).fetchall()
    for r in rows:
        d = os.path.join(work_dir, r["id"])
        if os.path.isdir(d): shutil.rmtree(d, ignore_errors=True)
    c.execute("DELETE FROM task_events WHERE task_id IN (SELECT id FROM tasks WHERE created_at < ?)", (cutoff,))
    c.execute("DELETE FROM tasks WHERE created_at < ?", (cutoff,))
    c.commit(); c.close()
