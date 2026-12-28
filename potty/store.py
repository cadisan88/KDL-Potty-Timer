"""Settings (JSON) and potty log (SQLite), kept only on this computer."""
import json
import os
import sqlite3
import threading
import time
import uuid
from pathlib import Path

from . import character

KINDS = ("pee", "poop", "both", "nothing", "accident")
DEFAULTS = {"minutes": 30, "volume": 80, "sound": "default", "fileName": "", "port": 8765,
            "remote": True, "awake": True, "nestOn": False, "nestId": "", "nestName": "",
            "character": character.DEFAULT}


def data_dir():
    # The folder keeps the first name of the app, so nobody loses their settings and log.
    base = os.environ.get("POTTY_DATA") or Path(os.environ["LOCALAPPDATA"]) / "PottyTimer"
    path = Path(base)
    path.mkdir(parents=True, exist_ok=True)
    return path


def _valid(key, value):
    if key in ("remote", "awake", "nestOn"):
        return isinstance(value, bool)
    if key == "sound":
        return value in ("default", "voice", "file")
    if key == "character":
        return character.valid(value)
    if key in ("fileName", "nestName"):
        return isinstance(value, str)
    if key == "nestId":
        try:
            return value == "" or str(uuid.UUID(value)) == value
        except (ValueError, AttributeError, TypeError):
            return False
    low, high = {"minutes": (1, 180), "volume": (0, 100), "port": (1024, 65535)}[key]
    return isinstance(value, int) and not isinstance(value, bool) and low <= value <= high


class Settings:
    def __init__(self, folder):
        self._path = Path(folder) / "settings.json"
        self._lock = threading.Lock()
        self._data = dict(DEFAULTS, character=dict(character.DEFAULT))  # never share the default itself
        try:
            saved = json.loads(self._path.read_text("utf-8"))
            self._data.update({k: v for k, v in saved.items() if k in DEFAULTS and _valid(k, v)})
        except (OSError, ValueError, AttributeError):
            pass  # first run, or a damaged file: use the defaults

    def __getitem__(self, key):
        return self._data[key]

    def set(self, key, value):
        if key not in DEFAULTS or not _valid(key, value):
            raise ValueError(f"invalid value for {key}")
        with self._lock:
            self._data[key] = dict(value) if key == "character" else value
            temp = self._path.with_suffix(".tmp")
            temp.write_text(json.dumps(self._data, indent=2), "utf-8")
            os.replace(temp, self._path)


class Log:
    def __init__(self, folder):
        self._lock = threading.Lock()
        self._db = sqlite3.connect(Path(folder) / "log.db", check_same_thread=False)
        self._db.execute("CREATE TABLE IF NOT EXISTS log (id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, kind TEXT)")
        self._db.commit()

    def _run(self, sql, args=()):
        with self._lock, self._db:
            cursor = self._db.execute(sql, args)
            return cursor.fetchall(), cursor.lastrowid

    def add(self, kind):
        if kind not in KINDS:
            raise ValueError("unknown kind")
        return self._run("INSERT INTO log (ts, kind) VALUES (?, ?)", (time.time(), kind))[1]

    def delete(self, entry_id):
        self._run("DELETE FROM log WHERE id = ?", (entry_id,))

    def clear(self):
        self._run("DELETE FROM log")

    def recent(self, days=8):
        rows, _ = self._run("SELECT id, ts, kind FROM log WHERE ts >= ? ORDER BY ts DESC", (time.time() - days * 86400,))
        return [{"id": i, "ts": ts, "kind": kind} for i, ts, kind in rows]

    def csv(self):
        rows, _ = self._run("SELECT ts, kind FROM log ORDER BY ts")
        lines = ["date,time,what"]
        lines += [time.strftime("%Y-%m-%d,%H:%M", time.localtime(ts)) + "," + kind for ts, kind in rows]
        return "\r\n".join(lines) + "\r\n"

    def close(self):
        self._db.close()
