"""Desktop window, tray icon and start-up."""
import ctypes
import io
import json
import os
import sys
import threading
import urllib.request
import winreg
from ctypes import wintypes
from pathlib import Path

import segno
import webview

from .core import Core
from .nest import Nest
from .server import WEB, Server, lan_address
from .store import data_dir
from .trace import log, start_log, watch

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_NAME = "PottyTimer"  # stays the same when the app is renamed
APP_NAME = "KDL Potty Timer"
_set_window_pos = ctypes.WinDLL("user32").SetWindowPos
_set_window_pos.argtypes = [wintypes.HWND, wintypes.HWND] + [ctypes.c_int] * 4 + [wintypes.UINT]


def start_command():
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}" --hidden'
    python = Path(sys.executable).with_name("pythonw.exe")
    return f'"{python}" "{Path(__file__).parent.parent / "run.pyw"}" --hidden'


def autostart(enable=None):
    """Read, or change, whether the app starts with Windows."""
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
        if enable is True:
            winreg.SetValueEx(key, RUN_NAME, 0, winreg.REG_SZ, start_command())
        elif enable is False:
            try:
                winreg.DeleteValue(key, RUN_NAME)
            except FileNotFoundError:
                pass
        try:
            winreg.QueryValueEx(key, RUN_NAME)
            return True
        except FileNotFoundError:
            return False


def close_loading_screen():
    """The packaged program shows splash.png from the first moment (see build.bat)."""
    try:
        import pyi_splash  # exists only inside the packaged program
        if pyi_splash.is_alive():
            pyi_splash.close()
    except (ImportError, RuntimeError, OSError):
        pass


class Desktop:
    def __init__(self, core):
        self.core = core
        self.port = 0
        self.window = self.kid = self.tray = None
        self.quitting = False
        self._kid_lock = threading.Lock()
        self.nest = Nest(core, self.url)
        core.on_ring, core.on_quiet = self.ring, self.quiet

    # -- used by the settings screen ----------------------------------------
    def url(self):
        return f"http://{lan_address()}:{self.port}"

    def settings(self):
        s, sounds = self.core.settings, self.core.sounds
        return {"volume": s["volume"], "sound": s["sound"], "fileName": s["fileName"],
                "hasVoice": sounds.has("voice"), "hasFile": sounds.has("file"), "remote": s["remote"],
                "awake": s["awake"], "autostart": autostart(), "port": s["port"], "activePort": self.port,
                "url": self.url(), "nestOn": s["nestOn"], "nestId": s["nestId"], "nestName": s["nestName"],
                "character": s["character"]}

    def change(self, data):
        for key, value in data.items():
            if key == "sound":
                self.core.sounds.choose(value)
            elif key == "volume":
                self.core.sounds.set_volume(value)
            elif key == "autostart":
                autostart(value is True)
            elif key in ("nestOn", "nestId", "nestName"):
                self.core.settings.set(key, value)
                if key != "nestName":
                    self.nest.show_now()
            elif key in ("remote", "awake", "port", "character"):
                self.core.settings.set(key, value)
            else:
                raise ValueError(f"unknown setting {key}")

    def qr(self):
        out = io.BytesIO()
        segno.make(self.url(), error="m").save(out, kind="svg", border=2, scale=6, dark="#4a2f20", light="#ffffff")
        return out.getvalue()

    def open_log(self):
        os.startfile(data_dir())

    # -- windows ------------------------------------------------------------
    def show(self):
        if self.window:
            self.window.show()
            self.window.restore()

    def ring(self):
        if self.window:
            self.show()
            self._on_top(True)

    def quiet(self):
        if self.window:
            self._on_top(False)

    def _on_top(self, yes):
        """Do not use pywebview's window.on_top here: it waits for the window's thread while holding
        Python's global lock, and freezes the app if that thread needs Python at the same moment."""
        topmost, not_topmost = -1, -2
        no_size_move_activate_wait = 0x0001 | 0x0002 | 0x0010 | 0x4000
        _set_window_pos(self.window.native.Handle.ToInt64(), topmost if yes else not_topmost, 0, 0, 0, 0,
                        no_size_move_activate_wait)

    def kid_screen(self, visible):
        with self._kid_lock:  # a double click must not open two
            if visible and not self.kid:
                kid = webview.create_window("Kid Screen", f"http://127.0.0.1:{self.port}/kid", fullscreen=True,
                                            background_color="#FFF0C2")
                self._set_kid(kid)
                kid.events.closed += lambda: self._kid_closed(kid)
            elif not visible and self.kid:
                kid = self.kid
                self._set_kid(None)
                kid.destroy()

    def _set_kid(self, kid):
        self.kid, self.core.kid_open = kid, bool(kid)
        self.core.notify()

    def _kid_closed(self, kid):
        with self._kid_lock:
            if self.kid is kid:
                self._set_kid(None)

    def _closing(self):
        """The X button hides the window; the timer keeps going in the tray."""
        if self.quitting or not self.tray:
            return True
        # Hiding from inside the closing event would block the window's own thread.
        threading.Thread(target=self.hide, daemon=True).start()
        return False

    def hide(self):
        self.window.hide()

    def quit_soon(self):
        """For the Close button: gives the page time to get its answer first."""
        threading.Timer(0.3, self.quit).start()

    def _start_watchdog(self):
        handle = self.window.native.Handle.ToInt64()
        threading.Thread(target=watch, args=(handle, self.report, lambda: self.quitting), name="watchdog",
                         daemon=True).start()

    def quit(self, *_):
        self.quitting = True
        log.info("Closing the app")
        # Nothing may stay behind in the background, even if a window refuses to close.
        last_resort = threading.Timer(8, os._exit, (0,))
        last_resort.daemon = True
        last_resort.start()
        if self.tray:
            self.tray.stop()
        for window in (self.kid, self.window):
            if window:
                window.destroy()

    def start_tray(self):
        import pystray
        from PIL import Image
        item = pystray.MenuItem
        do = lambda name: lambda: self.core.command(name)
        self.tray = pystray.Icon("PottyTimer", Image.open(WEB / "icon.png"), APP_NAME, pystray.Menu(
            item("Open / Abrir", lambda: self.show(), default=True), pystray.Menu.SEPARATOR,
            item("Start / Iniciar", do("start")), item("Stop / Parar", do("stop")),
            item("Restart / Reiniciar", do("restart")), pystray.Menu.SEPARATOR,
            item("Exit / Salir", self.quit)))
        self.tray.run_detached()

    def run(self, hidden):
        self.window = webview.create_window(APP_NAME, f"http://127.0.0.1:{self.port}/", width=480, height=820,
                                            min_size=(360, 560), hidden=hidden, background_color="#FFF8E8")
        self.window.events.closing += self._closing
        self.window.events.before_show += self._start_watchdog
        self.window.events.loaded += close_loading_screen
        if hidden:
            close_loading_screen()
        self.start_tray()
        webview.settings["ALLOW_DOWNLOADS"] = True
        webview.start(private_mode=False, storage_path=str(data_dir() / "browser"))


def running_copy(port):
    """If the app is already open on this port, bring it to the front."""
    request = urllib.request.Request(f"http://127.0.0.1:{port}/api/show", b"{}", {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=2) as reply:
            return reply.headers.get("Server", "").startswith("PottyTimer") and json.load(reply).get("ok")
    except (OSError, ValueError):
        return False


def open_server(core, desktop):
    """Use the chosen port, or the next free one if another program has it. None if we are already running."""
    host = os.environ.get("POTTY_HOST", "0.0.0.0")
    first = core.settings["port"]
    for port in range(first, min(first + 10, 65536)):
        try:
            return Server(core, desktop, port, host)
        except OSError:
            if running_copy(port):
                return None
    raise SystemExit("No free port found")


def main():
    core = Core(data_dir())
    desktop = Desktop(core)
    server = open_server(core, desktop)
    if server is None:
        return
    desktop.port = server.server_port
    desktop.report = start_log(data_dir())
    log.info("Started on port %d", desktop.port)
    if getattr(sys, "frozen", False) and autostart():
        autostart(True)  # the program may have been moved or renamed since this was turned on
    threading.Thread(target=server.serve_forever, name="server", daemon=True).start()
    threading.Thread(target=core.run_ticker, name="ticker", daemon=True).start()
    desktop.nest.start()
    try:
        desktop.run(hidden="--hidden" in sys.argv)
    finally:
        core.close()
        desktop.nest.stop()
        server.shutdown()
        log.info("Closed")
