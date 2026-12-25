"""The problem log (potty.log) and a watchdog that writes down what the app was doing if it freezes."""
import ctypes
import faulthandler
import logging
import sys
import threading
import time
from ctypes import wintypes
from logging.handlers import RotatingFileHandler

log = logging.getLogger("potty")
CHECK_EVERY, NO_ANSWER_MS, FROZEN_AFTER = 3, 5000, 20
_send = ctypes.WinDLL("user32").SendMessageTimeoutW
_send.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM, wintypes.UINT, wintypes.UINT,
                  ctypes.POINTER(ctypes.c_size_t)]


def start_log(folder):
    """Begin logging. If the last run froze, its freeze report is moved into the log first."""
    handler = RotatingFileHandler(folder / "potty.log", maxBytes=500_000, backupCount=2, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s [%(threadName)s] %(message)s"))
    for name in ("potty", "pywebview", "pystray"):
        logging.getLogger(name).addHandler(handler)
    log.setLevel(logging.INFO)
    sys.excepthook = lambda *error: log.critical("Unexpected error", exc_info=error)
    threading.excepthook = lambda e: log.critical("Unexpected error in %s", e.thread and e.thread.name,
                                                  exc_info=(e.exc_type, e.exc_value, e.exc_traceback))
    report = folder / "freeze.log"
    try:
        text = report.read_text("utf-8", "replace").strip()
        if text:
            log.error("Freeze report left by an earlier run, written %s:\n%s", time.ctime(report.stat().st_mtime), text)
    except OSError:
        pass
    return open(report, "w", encoding="utf-8")


def watch(handle, report, stopping):
    """Ask the window for a sign of life every few seconds.

    If Python itself is locked up this loop stops too, so faulthandler, which needs no Python,
    is set to write every thread's position to freeze.log unless it hears from us in time."""
    stuck_since, last = None, time.monotonic()
    while not stopping():
        faulthandler.dump_traceback_later(FROZEN_AFTER, file=report)
        now = time.monotonic()
        if now - last > FROZEN_AFTER:
            log.warning("Nothing ran for %d s (the computer slept, or the app was frozen)", now - last)
        last = now
        if _send(handle, 0, 0, 0, 0, NO_ANSWER_MS, ctypes.byref(ctypes.c_size_t())):
            if stuck_since:
                log.warning("The window answers again after %d s", now - stuck_since)
            stuck_since = None
        elif not stuck_since and not stopping():
            stuck_since = now
            log.error("The window is not responding; see freeze.log")
            faulthandler.dump_traceback(file=report)
        time.sleep(CHECK_EVERY)
    faulthandler.cancel_dump_traceback_later()
