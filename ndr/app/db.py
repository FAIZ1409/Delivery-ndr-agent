import json
import sqlite3
import threading
import time

from . import config

_lock = threading.RLock()
_conn = sqlite3.connect(config.DB_PATH, check_same_thread=False)
_conn.row_factory = sqlite3.Row
_conn.executescript("""
CREATE TABLE IF NOT EXISTS conversations(
  id TEXT PRIMARY KEY, awb TEXT, brand TEXT, reason TEXT, lang TEXT, state TEXT,
  status TEXT, outcome TEXT, data TEXT, api_key TEXT, created REAL, updated REAL,
  resolved_at REAL, replied INTEGER DEFAULT 0, reminded INTEGER DEFAULT 0, llm_calls INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS messages(
  id INTEGER PRIMARY KEY, conversation_id TEXT, sender TEXT, text TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS timeline(
  id INTEGER PRIMARY KEY, awb TEXT, event TEXT, detail TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS outbox(
  key TEXT PRIMARY KEY, awb TEXT, action TEXT, payload TEXT, status TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS optout(phone_hash TEXT PRIMARY KEY, ts REAL);
""")


def run(sql, *args):
    with _lock:
        rows = _conn.execute(sql, args).fetchall()
        _conn.commit()
        return [dict(r) for r in rows]


def one(sql, *args):
    rows = run(sql, *args)
    return rows[0] if rows else None


def event(awb, name, **detail):
    run("INSERT INTO timeline(awb,event,detail,ts) VALUES(?,?,?,?)",
        awb, name, json.dumps(detail, ensure_ascii=False), time.time())


def message(cid, sender, text):
    run("INSERT INTO messages(conversation_id,sender,text,ts) VALUES(?,?,?,?)", cid, sender, text, time.time())


def get_conversation(cid):
    row = one("SELECT * FROM conversations WHERE id=?", cid)
    if row:
        row["data"] = json.loads(row["data"] or "{}")
    return row


def save(conv):
    run("UPDATE conversations SET lang=?,state=?,status=?,outcome=?,data=?,updated=?,resolved_at=?,"
        "replied=?,reminded=?,llm_calls=? WHERE id=?",
        conv["lang"], conv["state"], conv["status"], conv["outcome"],
        json.dumps(conv["data"], ensure_ascii=False), time.time(), conv["resolved_at"],
        conv["replied"], conv["reminded"], conv["llm_calls"], conv["id"])
