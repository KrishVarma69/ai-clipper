"""SQLite persistence: topics, videos (the Kanban cards) and a stage log."""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS topics (
  id INTEGER PRIMARY KEY,
  channel TEXT NOT NULL,
  title TEXT NOT NULL,
  source_links TEXT NOT NULL DEFAULT '[]',
  origin TEXT NOT NULL,              -- manual | seed | scan
  status TEXT NOT NULL,              -- queued | rejected_off_lane | used
  note TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  UNIQUE (channel, title)
);
CREATE TABLE IF NOT EXISTS videos (
  id INTEGER PRIMARY KEY,
  channel TEXT NOT NULL,
  topic_id INTEGER,
  title TEXT NOT NULL,
  status TEXT NOT NULL,              -- see STATUSES
  step TEXT NOT NULL DEFAULT '',
  error TEXT NOT NULL DEFAULT '',
  qa TEXT NOT NULL DEFAULT '[]',
  render TEXT NOT NULL DEFAULT '{}',
  scheduled_at TEXT,
  posted_at TEXT,
  stayed_pct REAL,
  apv_pct REAL,
  reject_reason TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS stage_log (
  id INTEGER PRIMARY KEY,
  stage TEXT NOT NULL,
  channel TEXT NOT NULL,
  video_id INTEGER,
  status TEXT NOT NULL,              -- ok | error | info
  message TEXT NOT NULL,
  brain_hash TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL
);
"""

STATUSES = ("scripted", "needs_script", "producing", "qa_failed", "failed",
            "needs_you", "scheduled", "posted", "rejected")
JSON_COLUMNS = ("qa", "render", "source_links")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@contextmanager
def connect():
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(config.DATA_DIR / "autopilot.db", timeout=30)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.executescript(SCHEMA)
        yield conn
        conn.commit()
    finally:
        conn.close()


def _decode(row):
    item = dict(row)
    for key in JSON_COLUMNS:
        if key in item:
            item[key] = json.loads(item[key])
    return item


def _encode(fields):
    return {k: json.dumps(v) if k in JSON_COLUMNS else v for k, v in fields.items()}


def insert(table, **fields):
    fields.setdefault("created_at", now())
    if table == "videos":
        fields.setdefault("updated_at", fields["created_at"])
    fields = _encode(fields)
    cols = ",".join(fields)
    marks = ",".join("?" * len(fields))
    with connect() as conn:
        cur = conn.execute(f"INSERT INTO {table} ({cols}) VALUES ({marks})", list(fields.values()))
        return cur.lastrowid


def update(table, row_id, **fields):
    if table == "videos":
        fields["updated_at"] = now()
    fields = _encode(fields)
    sets = ",".join(f"{k}=?" for k in fields)
    with connect() as conn:
        conn.execute(f"UPDATE {table} SET {sets} WHERE id=?", [*fields.values(), row_id])


def query(sql, args=()):
    with connect() as conn:
        return [_decode(r) for r in conn.execute(sql, args).fetchall()]


def get_video(video_id, channel=None):
    rows = query("SELECT * FROM videos WHERE id=?", (video_id,))
    if not rows:
        raise ValueError(f"no video with id {video_id}")
    if channel and rows[0]["channel"] != channel:
        raise ValueError(f"video {video_id} belongs to {rows[0]['channel']}, not {channel}")
    return rows[0]


def videos(channel=None, statuses=None):
    sql, args, where = "SELECT * FROM videos", [], []
    if channel:
        where.append("channel=?")
        args.append(channel)
    if statuses:
        where.append(f"status IN ({','.join('?' * len(statuses))})")
        args.extend(statuses)
    if where:
        sql += " WHERE " + " AND ".join(where)
    return query(sql + " ORDER BY id", args)


def log(stage, channel, message, status="info", video_id=None, brain_hash=""):
    insert("stage_log", stage=stage, channel=channel, video_id=video_id,
           status=status, message=message, brain_hash=brain_hash)
