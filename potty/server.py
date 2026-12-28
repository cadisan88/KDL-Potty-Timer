"""HTTP interface. Every device on the home network may use the timer and the log;
settings and sounds can only be changed from this computer."""
import ipaddress
import json
import socket
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlsplit

from . import character
from .trace import log

WEB = Path(__file__).parent / "web"
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png"}
FILES = {f"/{p.name}": p for p in WEB.iterdir() if p.suffix in TYPES}
FILES["/"], FILES["/kid"], FILES["/nest"] = WEB / "index.html", WEB / "kid.html", WEB / "nest.html"
MAX_JSON, MAX_SOUND = 4096, 12 * 1024 * 1024
TIMER_COMMANDS = {"/api/start": "start", "/api/stop": "stop", "/api/restart": "restart",
                  "/api/snooze": "snooze", "/api/done": "done"}


def lan_address():
    """This computer's address on the home network. Nothing is sent: UDP connect only picks a route."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


def host_allowed(host):
    """Accept only IP addresses and this computer's own name, so an outside website
    cannot point its own domain name at the timer."""
    try:
        name = urlsplit(f"//{host}").hostname or ""
    except ValueError:
        return False
    own = socket.gethostname().lower()
    if name in ("localhost", own, f"{own}.local"):
        return True
    try:
        ipaddress.ip_address(name)
        return True
    except ValueError:
        return False


class HttpError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


class Handler(BaseHTTPRequestHandler):
    server_version, sys_version = "PottyTimer", ""
    timeout = 30

    def log_message(self, *args):
        pass

    @property
    def core(self):
        return self.server.core

    @property
    def local(self):
        return ipaddress.ip_address(self.client_address[0]).is_loopback

    @property
    def is_hub(self):
        """Google's cast devices name themselves; the same page may also be open in an ordinary browser."""
        return "CrKey" in self.headers.get("User-Agent", "")

    # -- replies ------------------------------------------------------------
    def reply(self, body=b"", kind="application/json", status=200, **headers):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        for name, value in headers.items():
            self.send_header(name.replace("_", "-"), value)
        self.end_headers()
        self.wfile.write(body)

    def handle_request(self, action):
        try:
            self.check()
            path, start = urlsplit(self.path).path, time.monotonic()
            if self.command != "GET":
                log.info("%s %s from %s", self.command, path, "this computer" if self.local else "another device")
            action(path)
            took = time.monotonic() - start
            if took > 2 and path not in ("/api/events", "/api/nest/find"):
                log.warning("%s took %.1f s", path, took)
        except HttpError as error:
            self.close_connection = True
            self.reply({"error": str(error)}, status=error.status)
        except ValueError as error:
            self.reply({"error": str(error)}, status=400)
        except (ConnectionError, TimeoutError):
            self.close_connection = True

    def check(self):
        address = ipaddress.ip_address(self.client_address[0])
        if not address.is_loopback and not (self.core.settings["remote"] and address.is_private):
            raise HttpError(403, "remote control is off")
        host = self.headers.get("Host", "")
        if not host_allowed(host):
            raise HttpError(403, "unknown host")
        origin = self.headers.get("Origin")
        if self.command != "GET" and origin and origin != f"http://{host}":
            raise HttpError(403, "commands from other websites are not allowed")

    def only_local(self):
        if not self.local:
            raise HttpError(403, "only available on the computer")

    def body(self, limit):
        try:
            size = int(self.headers.get("Content-Length", 0))
        except ValueError:
            raise HttpError(400, "bad length") from None
        if not 0 <= size <= limit:
            raise HttpError(413, "too large")
        return self.rfile.read(size)

    def json(self):
        data = self.body(MAX_JSON)
        # Browsers cannot send this type across sites without permission, which we never give.
        if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            raise HttpError(415, "send JSON")
        value = json.loads(data or b"{}")
        if not isinstance(value, dict):
            raise ValueError("send a JSON object")
        return value

    # -- routes -------------------------------------------------------------
    def do_GET(self):
        self.handle_request(self.get)

    def do_POST(self):
        self.handle_request(self.post)

    def do_DELETE(self):
        self.handle_request(self.delete)

    def get(self, path):
        core = self.core
        if path in FILES:
            self.reply(FILES[path].read_bytes(), TYPES[FILES[path].suffix])
        elif path.startswith("/character/") and path.endswith(".svg"):
            self.picture(path[len("/character/"):-len(".svg")])
        elif path == "/api/state":
            self.reply({**core.state(), "local": self.local})
        elif path == "/api/events":
            self.events()
        elif path == "/api/sound":
            self.reply(core.sounds.path("alarm").read_bytes(), "audio/wav")
        elif path == "/api/log":
            self.reply(core.log.recent())
        elif path == "/api/log.csv":
            self.only_local()
            self.reply(core.log.csv().encode("utf-8-sig"), "text/csv; charset=utf-8",
                       Content_Disposition='attachment; filename="potty-log.csv"')
        elif path == "/api/settings":
            self.only_local()
            self.reply(self.server.desktop.settings())
        elif path == "/api/qr.svg":  # only holds the address this device is already using
            self.reply(self.server.desktop.qr(), "image/svg+xml")
        elif path == "/api/record":
            self.only_local()
            self.reply(core.sounds.recorder.status())
        else:
            raise HttpError(404, "not found")

    def picture(self, pose):
        """The character in one pose: the saved look, or the complete look named in the query."""
        if pose not in character.POSES:
            raise HttpError(404, "not found")
        query = urlsplit(self.path).query
        look = dict(parse_qsl(query)) if query else self.core.settings["character"]
        if not character.valid(look):
            raise HttpError(400, "bad look")
        self.reply(character.draw(pose, look).encode(), "image/svg+xml")

    def post(self, path):
        core = self.core
        if path == "/api/sound/file":
            self.only_local()
            data = self.body(MAX_SOUND)
            if self.headers.get("Content-Type") != "audio/wav":
                raise HttpError(415, "send audio/wav")
            core.sounds.import_file(data, unquote(self.headers.get("X-File-Name", "sound")))
            core.notify()
            return self.reply({"ok": True})

        data = self.json()
        if path in TIMER_COMMANDS:
            core.command(TIMER_COMMANDS[path])
            return self.reply({**core.state(), "local": self.local})
        if path == "/api/time":
            core.command("set_minutes", data.get("minutes"))
            return self.reply({**core.state(), "local": self.local})
        if path == "/api/nest/sound":
            if self.is_hub:
                core.nest_sound(data.get("playing") is True)
            return self.reply({"ok": True})
        if path == "/api/nest/show":
            self.server.desktop.nest.ask(data.get("replace") is True)
            return self.reply({"ok": True})
        if path == "/api/log":
            return self.reply({"id": core.add_log(data.get("kind"))})

        self.only_local()
        sounds = core.sounds
        if path == "/api/settings":
            self.server.desktop.change(data)
        elif path == "/api/sound/test":
            sounds.play_once()
        elif path == "/api/record/start":
            if core.timer.status == "ringing":
                raise HttpError(409, "answer the alarm first")
            try:
                sounds.recorder.start()
            except Exception as error:  # PortAudio reports every microphone problem its own way
                raise HttpError(503, "microphone not available") from error
        elif path == "/api/record/stop":
            return self.reply({"heard": sounds.finish_recording()})
        elif path == "/api/record/play":
            sounds.play_once("preview")
        elif path == "/api/record/save":
            sounds.save_recording()
        elif path == "/api/log/clear":
            core.log.clear()
            core.log_changed()
        elif path == "/api/kid":
            self.server.desktop.kid_screen(bool(data.get("open")))
        elif path == "/api/show":
            self.server.desktop.show()
        elif path == "/api/nest/find":
            return self.reply({"found": self.server.desktop.nest.find()})
        elif path == "/api/hide":
            self.server.desktop.hide()
        elif path == "/api/quit":
            self.server.desktop.quit_soon()
        elif path == "/api/open-log":
            self.server.desktop.open_log()
        else:
            raise HttpError(404, "not found")
        core.notify()
        self.reply({"ok": True})

    def delete(self, path):
        entry = path.removeprefix("/api/log/")
        if entry == path or not entry.isdecimal() or len(entry) > 15:
            raise HttpError(404, "not found")
        self.core.log.delete(int(entry))
        self.core.log_changed()
        self.reply({"ok": True})

    def events(self):
        """Live updates (server-sent events). Also re-sent every 10 seconds so screens cannot drift."""
        core, address = self.core, self.client_address[0]
        on_nest = urlsplit(self.path).query == "nest" and self.is_hub
        self.close_connection = True
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if not self.local:
            core.device(address, 1)
        if on_nest:
            core.nest_page(1)
        try:
            while not core.closing:
                seen = core.version
                if not self.local and not core.settings["remote"]:
                    return
                self.wfile.write(f"data: {json.dumps({**core.state(), 'local': self.local})}\n\n".encode())
                self.wfile.flush()
                with core.changed:
                    core.changed.wait_for(lambda: core.version != seen or core.closing, timeout=10)
        finally:
            if on_nest:
                core.nest_page(-1)
            if not self.local:
                core.device(address, -1)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    # On Windows "reuse" would let two copies of the app share one port.
    allow_reuse_address = False

    def __init__(self, core, desktop, port, host="0.0.0.0"):
        self.core, self.desktop = core, desktop
        super().__init__((host, port), Handler)

    def handle_error(self, request, client_address):
        error = sys.exc_info()[1]
        if not isinstance(error, (ConnectionError, TimeoutError)):  # phones drop connections all the time
            log.exception("A request failed")
